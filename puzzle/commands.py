"""Puzzle Slash-Commands: /puzzle, /kurs, /train, /next, /endless, /ignore_kapitel."""

import asyncio
import logging
import re
from collections import defaultdict

import discord

from core import i18n, stats
from core.discord_text import EMBED_FIELD_VALUE_MAX, MESSAGE_MAX, clip_wrapped
from core.permissions import is_privileged, require_privileged

# Funktionen werden ueber das puzzle-Paket referenziert (nicht direkt importiert),
# damit Test-Monkeypatches auf puzzle.X auch hier wirken.
# Die zirkulaere Abhaengigkeit ist sicher, weil alle Re-Exports in __init__.py
# vor dem 'from .commands import ...' definiert sind.
import puzzle as _pkg

log = logging.getLogger('schach-bot')

# /endless, /reminder und /ignore_kapitel arbeiten auf den LOKALEN PGN-Büchern: `buch` ist dort
# der 1-basierte Index in _list_pgn_files() — NICHT die RookHub-Buch-ID, die /kurs anzeigt und
# /puzzle nimmt. Beschreibung, Autocomplete (Buchnamen) und Fehlertexte machen das sichtbar.
LOCAL_BOOK_DESCRIBE = 'Lokales Buch – aus der Vorschlagsliste wählen, nicht die /kurs-ID'


# Sprache der /puzzle-Antworten: /puzzle ist als einziger Befehl global registriert, also auch
# in Zusatz-Guilds, deren Daily-Channel z. B. auf en steht (DAILY_EXTRA_CHANNEL_IDS=ID:en).
# setup() bekommt die Channel-Sprachen und die Heim-Guild aus bot.py.
_channel_langs: dict[int, str] = {}
_home_guild_id = 0


def reply_lang(interaction) -> str:
    """Sprache der /puzzle-Antworten.

    Heim-Guild → Deutsch (wie der Rest des Bots). Ein Daily-Channel → dessen Sprache. DM oder
    ohne GUILD_ID → Deutsch (wie bisher). Zusatz-Guild → Sprache ihres Daily-Channels, sonst
    die Discord-Sprache des Aufrufers (de → Deutsch, alles andere → Englisch)."""
    gid = getattr(interaction, 'guild_id', None)
    if _home_guild_id and gid == _home_guild_id:
        return i18n.DEFAULT_LANG
    cid = getattr(interaction, 'channel_id', None)
    if isinstance(cid, int) and cid in _channel_langs:
        return _channel_langs[cid]
    if not _home_guild_id or not isinstance(gid, int):
        return i18n.DEFAULT_LANG
    client = getattr(interaction, 'client', None)
    for ch_id, lang in _channel_langs.items():
        ch = client.get_channel(ch_id) if client else None
        if getattr(getattr(ch, 'guild', None), 'id', None) == gid:
            return lang
    locale = str(getattr(interaction, 'locale', '') or '').lower()
    return 'de' if locale.startswith('de') else 'en'


def local_book_choices(current: str = '') -> list:
    """Autocomplete für `buch` der lokalen Befehle: ``Choice(name='2 · Buchname', value=2)``,
    gefiltert nach Buchname oder Nummer, höchstens 25 (Discord-Limit)."""
    cur = str(current or '').strip().lower()
    out = []
    for i, fn in enumerate(_pkg._list_pgn_files(), 1):
        name = _pkg._clean_book_name(fn)
        if cur and cur not in name.lower() and not str(i).startswith(cur):
            continue
        out.append(discord.app_commands.Choice(name=f'{i} · {name}'[:100], value=i))
        if len(out) == 25:
            break
    return out


def local_book_label(buch: int) -> str:
    """Anzeige einer lokalen Buchnummer: Buchname statt nackter Nummer (0 = alle Bücher)."""
    if not buch:
        return 'alle Bücher'
    books = _pkg._list_pgn_files()
    if 1 <= buch <= len(books):
        return f'Buch {buch} (**{_pkg._clean_book_name(books[buch - 1])}**)'
    return f'Buch {buch} (nicht mehr vorhanden)'


async def _cmd_puzzle(interaction: discord.Interaction, anzahl: int = 1, buch: int = 0,
                      id: str = '', user: discord.Member | None = None,
                      option: discord.app_commands.Choice[str] | None = None):
    lang = reply_lang(interaction)
    # Option: show_board / hide_board Praeferenz setzen
    if option is not None:
        uid = interaction.user.id
        if option.value == 'showBoard':
            _pkg._set_user_show_board(uid, True)
            await interaction.response.send_message(
                i18n.t('puzzle.board_on', lang), ephemeral=True)
            return
        elif option.value == 'hideBoard':
            _pkg._set_user_show_board(uid, False)
            await interaction.response.send_message(
                i18n.t('puzzle.board_off', lang), ephemeral=True)
            return

    # Admin-Check: nur Admins duerfen Puzzles an andere User senden
    if user is not None and user.id != interaction.user.id:
        if not is_privileged(interaction):
            await interaction.response.send_message(
                i18n.t('puzzle.admin_only_other', lang), ephemeral=True)
            return
    if anzahl < 1 or anzahl > 20:
        await interaction.response.send_message(
            i18n.t('puzzle.anzahl_range', lang), ephemeral=True)
        return
    target_user = user or interaction.user
    log.info('/puzzle von %s: anzahl=%d buch=%d id=%s user=%s',
             interaction.user, anzahl, buch, id, target_user)
    await interaction.response.defer(ephemeral=True)
    try:
        dm = await target_user.create_dm()
        target_uid = target_user.id

        if id:
            # Blind-Referenz: "lid:blind:N" → wird unten inline als Blind-Puzzle gepostet
            _blind_moves = 0
            _lookup_id = id
            _blind_match = re.search(r':blind:(\d+)$', id, re.IGNORECASE)
            if _blind_match:
                _blind_moves = int(_blind_match.group(1))
                if _blind_moves > 50:
                    await interaction.followup.send(
                        i18n.t('puzzle.blind_max', lang), ephemeral=True)
                    return
                _lookup_id = id[:_blind_match.start()]

            # Erstaufruf nach Restart parst ggf. alle PGNs → nicht auf dem Event-Loop
            result = await asyncio.to_thread(_pkg.find_line_by_id, _lookup_id)
            if not result:
                await interaction.followup.send(i18n.t('puzzle.not_found', lang, id=id), ephemeral=True)
                return

            if not _pkg._has_training_comment(result[1]):
                await interaction.followup.send(
                    i18n.t('puzzle.no_training', lang, id=id), ephemeral=True)
                return

            if _blind_moves:
                line_id = result[0]
                orig = result[1]
                split = _pkg._split_for_blind(orig, _blind_moves)
                if split is None:
                    await interaction.followup.send(
                        i18n.t('puzzle.blind_too_short', lang, id=line_id, n=_blind_moves),
                        ephemeral=True)
                    return
                # Ankuendigung erst NACH erfolgreicher Validierung — sonst
                # bekommt der Empfaenger eine DM ohne folgendes Puzzle.
                if user:
                    await dm.send(i18n.t('puzzle.sends_you_blind', lang,
                                         name=interaction.user.display_name))
                blind_board, blind_san, puzzle_game = split
                fname = line_id.split(':')[0]
                meta  = _pkg._load_books_config().get(fname, {})
                try:
                    img = await asyncio.to_thread(_pkg._render_board, blind_board)
                except Exception:
                    img = None
                embed = _pkg.build_puzzle_embed(
                    puzzle_game, turn=blind_board.turn,
                    difficulty=meta.get('difficulty',''), rating=meta.get('rating', 0),
                    line_id=line_id, blind_moves=_blind_moves)
                embed.title = f'🙈 Blind-Puzzle ({_blind_moves} Züge)'
                blind_pgn = _pkg._format_blind_moves(blind_board, blind_san)
                embed.add_field(name='🙈 Spiele in Gedanken',
                                value=f'`{blind_pgn}`\n_Visualisiere die Stellung danach und löse das Puzzle._',
                                inline=False)
                if img:
                    file = discord.File(img, filename='board.png')
                    embed.set_image(url='attachment://board.png')
                    msg = await _pkg._resilient_send(dm, file=file, embed=embed)
                else:
                    msg = await _pkg._resilient_send(dm, embed=embed)
                _pkg._register_puzzle_msg(msg.id, line_id, mode='blind')
                _pkg.save_puzzle_context(target_uid,
                    _pkg._build_puzzle_context(puzzle_game, blind_board.turn,
                                               meta.get('difficulty', ''), line_id, include_solution=False))
                try:
                    from puzzle.buttons import fresh_view as _fresh_button_view
                    await msg.edit(view=_fresh_button_view())
                except Exception:
                    pass
                pgn_moves = _pkg._solution_pgn(puzzle_game)
                if pgn_moves:
                    await _pkg._send_optional(
                        dm, clip_wrapped('Lösung des Puzzles: ||`', pgn_moves, '`||', MESSAGE_MAX),
                        label=f'Blind-Lösung {line_id}')
                stats.inc(target_uid, 'blind_puzzles')
                dest = _dest(lang, target_user if user else None)
                await interaction.followup.send(
                    i18n.t('puzzle.sent_blind', lang, ref=f'{line_id}:blind:{_blind_moves}', dest=dest),
                    ephemeral=True)
                return

            line_id, original_game = result
            game = _pkg._trim_to_training_position(original_game)
            context = original_game if game is not original_game else None

            books_config = _pkg._load_books_config()
            fname = line_id.split(':')[0]
            book_meta = books_config.get(fname, {})
            diff = book_meta.get('difficulty', '')
            rating = book_meta.get('rating', 0)

            # show_board-Praeferenz des Ziel-Users
            show_board = _pkg._get_user_show_board(target_uid)

            if show_board:
                turn, img = await _pkg.safe_render_board(game)
            else:
                turn = _pkg._final_turn(game)
                img = None

            if user:
                await dm.send(i18n.t('puzzle.sends_you', lang, name=interaction.user.display_name))

            if not show_board:
                # hideBoard: nur den klickbaren RookHub-Link (kein Embed/Bild/Buttons)
                await _pkg._send_puzzle_link_only(dm, game, line_id, user_id=target_uid, diff=diff, turn=turn)
                stats.inc(target_uid, 'puzzles')
                dest = _dest(lang, target_user if user else None)
                await interaction.followup.send(
                    i18n.t('puzzle.sent_id', lang, id=line_id, dest=dest), ephemeral=True)
                return

            embed = _pkg.build_puzzle_embed(game, turn=turn, difficulty=diff, rating=rating, line_id=line_id)
            if img:
                file = discord.File(img, filename='board.png')
                embed.set_image(url='attachment://board.png')
                msg = await dm.send(file=file, embed=embed)
            else:
                msg = await dm.send(embed=embed)
            _pkg._register_puzzle_msg(msg.id, line_id)
            _pkg.save_puzzle_context(target_uid, _pkg._build_puzzle_context(game, turn, diff, line_id))
            from puzzle.buttons import fresh_view as _fresh_button_view
            await msg.edit(view=_fresh_button_view())

            await _pkg._send_puzzle_followups(dm, game, context, line_id, show_board=show_board)

            stats.inc(target_uid, 'puzzles')

            dest = _dest(lang, target_user if user else None)
            await interaction.followup.send(
                i18n.t('puzzle.sent_id', lang, id=line_id, dest=dest), ephemeral=True)
            return

        if user:
            await dm.send(i18n.t('puzzle.sends_you', lang, name=interaction.user.display_name))
        # Auswahl kommt von RookHub (Pool "random", optional aus Buch `buch`); der Bot postet
        # nur den Link (gelöst wird auf RookHub). exclude verhindert Wiederholungen.
        book_id = buch or None
        seen: list[int] = []
        for _ in range(anzahl):
            pid = await _pkg.post_rookhub_puzzle(
                dm, 'random', user_id=target_uid, exclude=seen or None, book_id=book_id,
                lang=lang)
            if pid is None:
                break
            seen.append(pid)
        sent = len(seen)
        note = '' if not buch else (i18n.t('puzzle.note_book', lang, buch=buch) if sent else
                                    i18n.t('puzzle.note_book_unknown', lang, buch=buch))
        dest = _dest(lang, target_user if user else None)
        if sent == anzahl:
            msg = i18n.t('puzzle.sent_n', lang, n=sent, dest=dest, note=note)
        elif sent > 0:
            msg = i18n.t('puzzle.sent_partial', lang, n=sent, total=anzahl, dest=dest, note=note)
        else:
            msg = i18n.t('puzzle.sent_none', lang)
        await interaction.followup.send(msg, ephemeral=True)
    except Exception as e:
        log.exception('/puzzle fehlgeschlagen: %s', e)
        await interaction.followup.send(i18n.t('puzzle.error', lang), ephemeral=True)


def _dest(lang: str, target_user=None) -> str:
    """„dir“ bzw. „an @X“ in der Antwortsprache."""
    if target_user is None:
        return i18n.t('puzzle.dest_you', lang)
    return i18n.t('puzzle.dest_user', lang, mention=target_user.mention)


async def _cmd_buecher(interaction: discord.Interaction, buch: int = 0):
    await interaction.response.defer(ephemeral=True)
    try:
        books = await asyncio.to_thread(_pkg.rookhub.get_books)
        books = [b for b in (books or []) if b.get('bookId')]
        books.sort(key=lambda b: b.get('bookFileName', ''))
        # Strikt WEB_URL — kein Fallback auf API_URL, sonst landen interne Docker-Adressen
        # (z. B. http://10.24.13.6:8087) in User-Posts.
        web = _pkg.rookhub.ROOKHUB_WEB_URL

        if not books:
            await interaction.followup.send(
                '⚠️ Keine Bücher in RookHub verfügbar.', ephemeral=True)
            return

        def _stars(rat):
            return ('★' * rat + '☆' * (10 - rat)) if rat else ''

        # --- Detailansicht für ein einzelnes Buch (buch = RookHub-Buch-ID) ---
        if buch > 0:
            b = next((x for x in books if x.get('bookId') == buch), None)
            if b is None:
                await interaction.followup.send(
                    f'⚠️ Buch {buch} nicht gefunden. `/kurs` zeigt die IDs.', ephemeral=True)
                return
            name = _pkg._clean_book_name(b.get('bookFileName', ''))
            diff = b.get('difficulty') or ''
            stars = _stars(b.get('bookRating') or 0)
            parts = [f'**{b.get("puzzleCount", 0)}** Puzzles']
            if diff:
                parts.append(f'{diff}  {stars}' if stars else diff)
            parts.append(f'Zufallspuzzle holen: `/puzzle buch:{buch}`')
            if web:
                parts.append(f'[Auf RookHub durcharbeiten]({web}/courses)')
            embed = discord.Embed(title=f'📖 {name}', description='\n'.join(parts), color=0x7fa650)
            await interaction.followup.send(embed=embed, ephemeral=True)
            return

        # --- Übersichtsliste aller Bücher (ID für /puzzle buch:<ID>) ---
        embed = discord.Embed(
            title='📚 Puzzle-Bücher (RookHub)',
            description='Zufallspuzzle aus einem Buch: `/puzzle buch:<ID>`',
            color=0x7fa650)
        for b in books[:25]:
            name = _pkg._clean_book_name(b.get('bookFileName', ''))
            diff = b.get('difficulty') or ''
            stars = _stars(b.get('bookRating') or 0)
            info = f'{b.get("puzzleCount", 0)} Puzzles'
            if diff:
                info += f'\n{diff}  {stars}' if stars else f'\n{diff}'
            embed.add_field(name=f'ID {b.get("bookId")}: {name}', value=info, inline=False)
        footer = f'{len(books)} Bücher'
        if len(books) > 25:
            footer += f' — {len(books) - 25} weitere nicht angezeigt'
        embed.set_footer(text=footer)
        if web:
            embed.add_field(name='​',
                            value=f'[Alle Bücher auf RookHub durcharbeiten]({web}/courses)',
                            inline=False)
        await interaction.followup.send(embed=embed, ephemeral=True)
    except Exception as e:
        log.exception('/kurs fehlgeschlagen: %s', e)
        await interaction.followup.send('❌ Ein Fehler ist aufgetreten.', ephemeral=True)


async def _cmd_train(interaction: discord.Interaction):
    # Abgelöster Hinweis-Stub (parameterlos, nicht in /help).
    # Sequentielles Training läuft jetzt auf RookHub (Kurse, mit gespeichertem Fortschritt
    # je Konto). Der Bot verlinkt nur noch dorthin.
    # Strikt WEB_URL — kein Fallback auf API_URL, sonst landen interne Docker-Adressen
    # (z. B. http://10.24.13.6:8087) in User-Posts.
    web = _pkg.rookhub.ROOKHUB_WEB_URL
    msg = ('🎓 **Training läuft jetzt auf RookHub.** Dort wählst du ein Buch und arbeitest es '
           'mit gespeichertem Fortschritt durch (am besten mit verknüpftem Konto → `/link`).')
    if web:
        msg += f'\n👉 {web}/courses'
    msg += ('\nEinzelne Zufallspuzzles weiterhin im Discord: `/puzzle` · aus einem Buch: '
            '`/puzzle buch:<ID>` (IDs via `/kurs`).')
    await interaction.response.send_message(msg, ephemeral=True)


async def send_next_training(channel, user_id: int, count: int = 1) -> dict:
    """Sendet naechste Training-Puzzles. Gibt Status-Dict zurueck.

    Returns: {'sent': int, 'new_position': int, 'total': int,
              'book': str, 'finished': bool}
    """
    count = max(1, min(count, 20))

    training = _pkg._get_user_training(user_id)
    if not training:
        return {'sent': 0, 'new_position': 0, 'total': 0, 'book': '', 'finished': False,
                'error': 'Kein Trainingsbuch gewaehlt.'}

    book_filename = training['book']
    position = training.get('position', 0)

    results = await asyncio.to_thread(_pkg.pick_sequential_lines, book_filename, position, count)
    # Gleiche (ignore-gefilterte) Basis wie pick_sequential_lines — Position und
    # Total muessen zusammenpassen, sonst zeigt der Footer z.B. "5/100" bei 80
    # trainierbaren Linien.
    total_in_book = len(await asyncio.to_thread(_pkg.book_training_lines, book_filename))

    if not results:
        name = _pkg._clean_book_name(book_filename)
        _pkg._set_user_training(user_id, book_filename, 0)
        return {'sent': 0, 'new_position': 0, 'total': total_in_book,
                'book': name, 'finished': True}

    # Position updaten
    new_position = position + len(results)
    _pkg._set_user_training(user_id, book_filename, new_position)

    # Puzzles aufbereiten (wie in post_puzzle)
    books_config = _pkg._load_books_config()
    meta = books_config.get(book_filename, {})
    diff = meta.get('difficulty', '')
    rating = meta.get('rating', 0)

    puzzles = []
    for line_id, original_game in results:
        game = _pkg._trim_to_training_position(original_game)
        context = original_game if game is not original_game else None
        puzzles.append((game, context, diff, rating, line_id))

    base_count, base_total = _pkg._get_user_puzzle_count(user_id)

    # DM senden
    from puzzle.buttons import fresh_view as _fresh_button_view

    puzzle_count = 0
    for i, (game, context, d, r, lid) in enumerate(puzzles):
        is_chapter = context is None  # kein [%tqu] → Kapitel

        if is_chapter:
            h = dict(game.headers)
            chapter_name = h.get('White', h.get('Event', 'Kapitel'))
            embed = discord.Embed(
                title=f'📖 Kapitel: {chapter_name}',
                color=0x7fa650)
            embed.set_footer(
                text=f'📖 Training: {position + i + 1}/{total_in_book} · ID: {lid}')
            pgn_moves = _pkg._solution_pgn(game)
            if pgn_moves:
                embed.add_field(
                    name='Züge', inline=False,
                    value=clip_wrapped('`', pgn_moves, '`', EMBED_FIELD_VALUE_MAX))
            msg = await channel.send(embed=embed)
        else:
            puzzle_count += 1
            puzzle_num = base_count + puzzle_count
            puzzle_total = base_total + puzzle_count
            turn, img = await _pkg.safe_render_board(game)

            embed = _pkg.build_puzzle_embed(game, turn=turn,
                                       puzzle_num=puzzle_num,
                                       puzzle_total=puzzle_total,
                                       difficulty=d, rating=r,
                                       line_id=lid)
            embed.set_footer(
                text=f'📖 Training: {position + i + 1}/{total_in_book} · ID: {lid}')

            if img:
                file = discord.File(img, filename='board.png')
                embed.set_image(url='attachment://board.png')
                msg = await channel.send(file=file, embed=embed)
            else:
                msg = await channel.send(embed=embed)
            _pkg._register_puzzle_msg(msg.id, lid)
            _pkg.save_puzzle_context(user_id, _pkg._build_puzzle_context(game, turn, d, lid))
            await msg.edit(view=_fresh_button_view())

            # PGN-Loesung, Prelude, RookHub-Link
            await _pkg._send_puzzle_followups(channel, game, context, lid)

    if puzzle_count:
        stats.inc(user_id, 'puzzles', puzzle_count)
    name = _pkg._clean_book_name(book_filename)

    return {'sent': len(results), 'new_position': new_position,
            'total': total_in_book, 'book': name, 'finished': False}


async def _cmd_next(interaction: discord.Interaction):
    # Abgelöster Hinweis-Stub (parameterlos, nicht in /help).
    # Sequentielles Training läuft jetzt auf RookHub (Kurse mit gespeichertem Fortschritt).
    # Strikt WEB_URL — kein Fallback auf API_URL, sonst landen interne Docker-Adressen
    # (z. B. http://10.24.13.6:8087) in User-Posts.
    web = _pkg.rookhub.ROOKHUB_WEB_URL
    msg = '🎓 **Training läuft jetzt auf RookHub** (Kurse mit gespeichertem Fortschritt).'
    if web:
        msg += f'\n👉 {web}/courses'
    msg += '\nEinzelnes Puzzle im Discord: `/puzzle` (optional `/puzzle buch:<ID>`).'
    await interaction.response.send_message(msg, ephemeral=True)


async def _cmd_endless(bot, interaction: discord.Interaction, buch: int = 0):
    user_id = interaction.user.id
    log.info('/endless von %s: buch=%d', interaction.user, buch)

    # Toggle: wenn bereits aktiv → stoppen
    if _pkg.is_endless(user_id):
        count = _pkg.stop_endless(user_id)
        await interaction.response.send_message(
            f'⏹️ Endless-Modus beendet! **{count}** Puzzle(s) gelöst.',
            ephemeral=True)
        return

    # Buch validieren
    book_filename = None
    if buch > 0:
        books = _pkg._list_pgn_files()
        if books:
            if 1 <= buch <= len(books):
                book_filename = books[buch - 1]
            else:
                await interaction.response.send_message(
                    _pkg.local_book_not_found(buch, len(books)), ephemeral=True)
                return

    await interaction.response.defer(ephemeral=True)
    _pkg.start_endless(user_id, book_filename)

    try:
        await _pkg.post_next_endless(bot, user_id)
        book_info = ''
        if book_filename:
            name = _pkg._clean_book_name(book_filename)
            book_info = f' (Buch: **{name}**)'
        await interaction.followup.send(
            f'♾️ Endless-Modus gestartet{book_info}! '
            f'Erstes Puzzle per DM gesendet.\n'
            f'Nach jeder ✅/❌ kommt sofort das nächste. '
            f'Nochmal `/endless` zum Stoppen.',
            ephemeral=True)
    except Exception as e:
        log.exception('/endless fehlgeschlagen (user=%s): %s', user_id, e)
        _pkg.stop_endless(user_id)
        await interaction.followup.send('❌ Ein Fehler ist aufgetreten.', ephemeral=True)


async def _cmd_ignore_kapitel(
    interaction: discord.Interaction,
    buch: int = 0,
    kapitel: int = 0,
    aktion: discord.app_commands.Choice[str] = None,
):
    if not await require_privileged(interaction):
        return
    await interaction.response.defer(ephemeral=True)

    # Ohne Parameter → Liste aller ignorierten Kapitel
    if buch == 0 and kapitel == 0:
        ignored = sorted(_pkg._load_chapter_ignore_list())
        if not ignored:
            await interaction.followup.send(
                'Keine Kapitel ignoriert.', ephemeral=True)
            return
        lines = ['**Ignorierte Kapitel:**']
        for entry in ignored:
            fname, _, prefix = entry.partition(':')
            name = _pkg._clean_book_name(fname)
            lines.append(f'• `{name}` — Kapitel {prefix}')
        await interaction.followup.send('\n'.join(lines), ephemeral=True)
        return

    if buch == 0 or kapitel == 0:
        await interaction.followup.send(
            '⚠️ Bitte sowohl `buch` als auch `kapitel` angeben.', ephemeral=True)
        return

    # Buch auflösen
    books = _pkg._list_pgn_files()
    if not books:
        await interaction.followup.send(
            '⚠️ Books-Verzeichnis nicht gefunden.', ephemeral=True)
        return
    if not 1 <= buch <= len(books):
        await interaction.followup.send(
            _pkg.local_book_not_found(buch, len(books)), ephemeral=True)
        return
    book_filename = books[buch - 1]
    book_name = _pkg._clean_book_name(book_filename)

    # Chapter-Präfix im tatsächlichen Format finden
    prefix = await asyncio.to_thread(
        _pkg._find_chapter_prefix, book_filename, kapitel)
    if prefix is None:
        chapters = await asyncio.to_thread(
            _pkg._list_chapters, book_filename)
        sample = ', '.join(sorted(chapters)[:10])
        more = f' (von {len(chapters)})' if len(chapters) > 10 else ''
        await interaction.followup.send(
            f'⚠️ Kapitel {kapitel} in **{book_name}** nicht gefunden.\n'
            f'Verfügbare Kapitel{more}: `{sample}`',
            ephemeral=True)
        return

    action_value = aktion.value if aktion else 'ignore'
    chapters_map = await asyncio.to_thread(
        _pkg._list_chapters, book_filename)
    chapter_count = chapters_map.get(prefix, 0)

    if action_value == 'unignore':
        _pkg.unignore_chapter(book_filename, prefix)
        log.info('Kapitel reaktiviert: %s:%s', book_filename, prefix)
        await interaction.followup.send(
            f'♻️ Kapitel **{prefix}** in **{book_name}** wieder aktiviert '
            f'({chapter_count} Linien).',
            ephemeral=True)
    else:
        _pkg.ignore_chapter(book_filename, prefix)
        log.info('Kapitel ignoriert: %s:%s', book_filename, prefix)
        await interaction.followup.send(
            f'🚮 Kapitel **{prefix}** in **{book_name}** ignoriert '
            f'({chapter_count} Linien werden nicht mehr gepostet).',
            ephemeral=True)


async def _cmd_randompuzzle(interaction: discord.Interaction):
    """Postet ein zufälliges RookHub-Puzzle (aus den als 'random' markierten Büchern)."""
    log.info('/randompuzzle von %s', interaction.user)
    await interaction.response.defer(ephemeral=True)
    ok = await _pkg.post_rookhub_puzzle(interaction.channel, 'random', user_id=interaction.user.id)
    if ok:
        await interaction.followup.send('🧩 Zufallspuzzle gepostet.', ephemeral=True)
    else:
        await interaction.followup.send(
            '⚠️ Kein Zufallspuzzle verfügbar. Ist RookHub erreichbar und mindestens '
            'ein Buch als „random" markiert?', ephemeral=True)


async def _cmd_blindpuzzle(interaction: discord.Interaction):
    """Postet ein zufälliges RookHub-Blindpuzzle (aus den als 'blind' markierten Büchern)."""
    log.info('/blindpuzzle von %s', interaction.user)
    await interaction.response.defer(ephemeral=True)
    ok = await _pkg.post_rookhub_puzzle(interaction.channel, 'blind', user_id=interaction.user.id)
    if ok:
        await interaction.followup.send('🙈 Blindpuzzle gepostet.', ephemeral=True)
    else:
        await interaction.followup.send(
            '⚠️ Kein Blindpuzzle verfügbar. Ist RookHub erreichbar und mindestens '
            'ein Buch als „blind" markiert?', ephemeral=True)


def setup(bot: discord.ext.commands.Bot, channel_langs: dict[int, str] | None = None,
          home_guild_id: int = 0):
    """Registriert alle Puzzle-Commands auf dem Bot.

    ``channel_langs`` (Daily-Channel → Sprache) und ``home_guild_id`` bestimmen die Sprache
    der /puzzle-Antworten (siehe ``reply_lang``)."""
    global _home_guild_id
    _channel_langs.clear()
    _channel_langs.update(channel_langs or {})
    _home_guild_id = home_guild_id
    tree = bot.tree

    @tree.command(name='puzzle', description='Puzzle(s) aus den Büchern posten',
                  extras={'help': 'puzzle'})
    @discord.app_commands.describe(
        anzahl='Anzahl Puzzles (1–20, Standard: 1)',
        buch='Buchnummer aus /kurs (Standard: alle Bücher)',
        id='Puzzle-ID (z.B. datei.pgn:123) – zeigt genau dieses Puzzle',
        user='Puzzle an diesen User schicken (Standard: an dich selbst)',
        option='Board-Anzeige ein-/ausschalten (showBoard/hideBoard)',
    )
    @discord.app_commands.choices(option=[
        discord.app_commands.Choice(name='showBoard – Brettbild + Lösung anzeigen', value='showBoard'),
        discord.app_commands.Choice(name='hideBoard – nur Link, kein Bild/Lösung', value='hideBoard'),
    ])
    @discord.app_commands.checks.cooldown(1, 10.0)
    async def cmd_puzzle(interaction: discord.Interaction, anzahl: int = 1, buch: int = 0,
                         id: str = '', user: discord.Member | None = None,
                         option: discord.app_commands.Choice[str] | None = None):
        await _cmd_puzzle(interaction, anzahl, buch, id, user, option)

    @tree.command(name='kurs', description='Puzzle-Bücher anzeigen; optional Details zu einem Buch',
                  extras={'help': 'puzzle'})
    @discord.app_commands.describe(
        buch='Buchnummer aus /kurs für Detailansicht mit allen Kapiteln',
    )
    async def cmd_buecher(interaction: discord.Interaction, buch: int = 0):
        await _cmd_buecher(interaction, buch)

    # /train und /next: abgelöst (Training läuft auf RookHub) – parameterlose Hinweis-Stubs für
    # eine Version, weder in der Begrüßung noch in /help.
    @tree.command(name='train', description='Abgelöst: Training läuft jetzt auf RookHub (Kurse).',
                  extras={'help': None})
    async def cmd_train(interaction: discord.Interaction):
        await _cmd_train(interaction)

    @tree.command(name='next', description='Abgelöst: Training läuft jetzt auf RookHub (Kurse).',
                  extras={'help': None})
    async def cmd_next(interaction: discord.Interaction):
        await _cmd_next(interaction)

    @tree.command(name='endless', description='Endlos-Puzzle-Modus starten/stoppen',
                  extras={'help': 'puzzle'})
    @discord.app_commands.describe(
        buch=f'{LOCAL_BOOK_DESCRIBE} (Standard: alle)',
    )
    @discord.app_commands.checks.cooldown(1, 10.0)
    async def cmd_endless(interaction: discord.Interaction, buch: int = 0):
        await _cmd_endless(bot, interaction, buch)

    @cmd_endless.autocomplete('buch')
    async def endless_buch_autocomplete(interaction: discord.Interaction, current: str):
        return local_book_choices(current)

    @tree.command(name='randompuzzle', description='Zufälliges Puzzle von RookHub posten',
                  extras={'help': 'puzzle'})
    @discord.app_commands.checks.cooldown(1, 10.0)
    async def cmd_randompuzzle(interaction: discord.Interaction):
        await _cmd_randompuzzle(interaction)

    @tree.command(name='blindpuzzle', description='Zufälliges Blind-Puzzle von RookHub posten',
                  extras={'help': 'puzzle'})
    @discord.app_commands.checks.cooldown(1, 10.0)
    async def cmd_blindpuzzle(interaction: discord.Interaction):
        await _cmd_blindpuzzle(interaction)

    @tree.command(name='ignore_kapitel',
                  description='Ein ganzes Kapitel ignorieren oder Liste anzeigen (Admin)',
                  extras={'help': 'admin'})
    @discord.app_commands.describe(
        buch=LOCAL_BOOK_DESCRIBE,
        kapitel='Kapitel-Nummer (z.B. 3)',
        aktion='ignore = ignorieren · unignore = wieder aktivieren · list = ohne Parameter zeigen',
    )
    @discord.app_commands.choices(aktion=[
        discord.app_commands.Choice(name='ignore', value='ignore'),
        discord.app_commands.Choice(name='unignore', value='unignore'),
    ])
    @discord.app_commands.default_permissions(administrator=True)
    async def cmd_ignore_kapitel(
        interaction: discord.Interaction,
        buch: int = 0,
        kapitel: int = 0,
        aktion: discord.app_commands.Choice[str] = None,
    ):
        await _cmd_ignore_kapitel(interaction, buch, kapitel, aktion)

    @cmd_ignore_kapitel.autocomplete('buch')
    async def ignore_kapitel_buch_autocomplete(interaction: discord.Interaction, current: str):
        return local_book_choices(current)
