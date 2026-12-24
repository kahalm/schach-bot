"""Tests fuer den Wochenpost-Pull-Announcer (commands/weeklypost.py)."""

import asyncio
from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock

from test_helpers import (
    check, run_async, setup_temp_config, teardown_temp_config,
    FakeChannel, atomic_read,
)
import commands.weeklypost as wp


def _iso(dt):
    return dt.isoformat()


def test_weekly_announcer():
    """Pull-Loop: First-Run-Seed (kein Backlog-Spam), faellige Posts ankuendigen, kein Doppelposten,
    Zukunft/zu-alt ueberspringen."""
    print('[weekly announcer]')
    tmpdir = setup_temp_config()
    ch = FakeChannel(channel_id=88888)
    fake_bot = MagicMock()
    fake_bot.get_channel = lambda cid: ch if cid == 88888 else None
    old_bot, old_cid = wp._bot, wp._channel_id
    orig_get = wp.rookhub.get_weekly_posts
    wp._bot, wp._channel_id = fake_bot, 88888
    try:
        now = datetime.now(timezone.utc)
        due = {'id': 1, 'title': 'Woche 1', 'scheduledAt': _iso(now - timedelta(hours=1))}
        future = {'id': 2, 'title': 'Zukunft', 'scheduledAt': _iso(now + timedelta(days=2))}
        old = {'id': 3, 'title': 'Uralt', 'scheduledAt': _iso(now - timedelta(days=30))}

        # 1) Erster Lauf: bestehende Posts werden geseedet, NICHTS gepostet (kein Backlog-Spam).
        wp.rookhub.get_weekly_posts = lambda timeout=15: [due, future, old]
        run_async(wp.run_weekly_announcements())
        check('first run: kein Post (seed)', len(ch.threads) == 0)
        state = atomic_read(wp.WEEKLY_STATE_FILE, default=dict)
        check('first run: seeded-Flag gesetzt', state.get('seeded') is True)
        check('first run: alle IDs als posted geseedet', set(state.get('posted_ids', [])) == {1, 2, 3})

        # 2) Neuer, faelliger Post nach dem Seed → wird angekuendigt.
        new_due = {'id': 4, 'title': 'Neu faellig', 'scheduledAt': _iso(now - timedelta(minutes=5))}
        wp.rookhub.get_weekly_posts = lambda timeout=15: [due, future, old, new_due]
        run_async(wp.run_weekly_announcements())
        check('neuer faelliger Post → 1 Thread', len(ch.threads) == 1)
        check('Thread-Name enthält Datum + Titel', ch.threads[0].name.endswith('· Neu faellig') and ch.threads[0].name[:2].isdigit())

        # 3) Kein Doppelposten beim naechsten Poll.
        run_async(wp.run_weekly_announcements())
        check('kein Doppelposten', len(ch.threads) == 1)

        # 4) Neuer Zukunfts-Post wird NICHT gepostet.
        fut_new = {'id': 5, 'title': 'Zukunft neu', 'scheduledAt': _iso(now + timedelta(days=1))}
        wp.rookhub.get_weekly_posts = lambda timeout=15: [new_due, fut_new]
        run_async(wp.run_weekly_announcements())
        check('Zukunfts-Post nicht gepostet', len(ch.threads) == 1)

        # 5) Neuer, aber zu alter Post (ausserhalb Catch-up-Fenster) wird NICHT gepostet.
        too_old = {'id': 6, 'title': 'Zu alt', 'scheduledAt': _iso(now - timedelta(days=30))}
        wp.rookhub.get_weekly_posts = lambda timeout=15: [new_due, too_old]
        run_async(wp.run_weekly_announcements())
        check('zu alter Post nicht gepostet', len(ch.threads) == 1)

    finally:
        wp.rookhub.get_weekly_posts = orig_get
        wp._bot, wp._channel_id = old_bot, old_cid
        teardown_temp_config(tmpdir)
    print()


def test_weekly_announcement_prefills_progress():
    """Beim Ankündigen wird das Fortschritts-Feld sofort aus den RookHub-Results befüllt — auch wenn
    die Versuche schon VOR der Ankündigung aufgezeichnet wurden (Admin-Vorschau / Bot-Downtime), wo
    der Webhook ins Leere ging (noch kein Thread)."""
    print('[weekly announcement prefills progress]')
    tmpdir = setup_temp_config()
    ch = FakeChannel(channel_id=88888)
    orig_results = wp.rookhub.get_weekly_results
    try:
        wp.rookhub.get_weekly_results = lambda wid, timeout=15: {
            'total': 3, 'completedCount': 1,
            'players': [
                {'name': 'kahalm', 'discordId': '728', 'discordUsername': 'kahalm',
                 'solvedCount': 3, 'playedCount': 3, 'totalSeconds': 90, 'completed': True},
            ],
        }
        post = {'id': 5, 'title': 'Mate P2', 'scheduledAt': '2026-06-19T18:00:00'}
        run_async(wp._post_announcement(ch, post))

        check('Thread erstellt', len(ch.threads) == 1)
        msg = ch.threads[0].sent[0]
        embed = msg.kwargs.get('embed')
        field = next((f for f in embed.fields if f.get('name') == wp._WEEKLY_FIELD), None)
        check('Fortschritts-Feld vorhanden', field is not None)
        check('Löser im Feld', field is not None and '<@728>' in field['value'])
        # Thread/Message gemerkt → spätere Webhook-Updates greifen.
        check('Thread gemerkt', wp._thread_for(5) is not None)

        # Ohne Results-Daten (noch niemand) → kein Feld, aber Ankündigung trotzdem.
        ch2 = FakeChannel(channel_id=88888)
        wp.rookhub.get_weekly_results = lambda wid, timeout=15: {'total': 3, 'completedCount': 0, 'players': []}
        run_async(wp._post_announcement(ch2, {'id': 6, 'title': 'Leer', 'scheduledAt': '2026-06-19T18:00:00'}))
        embed2 = ch2.threads[0].sent[0].kwargs.get('embed')
        has_field = any(f.get('name') == wp._WEEKLY_FIELD for f in embed2.fields)
        check('kein Feld ohne Löser', not has_field)
    finally:
        wp.rookhub.get_weekly_results = orig_results
        teardown_temp_config(tmpdir)
    print()


def test_weekly_announcement_includes_description():
    """Die optionale RookHub-Beschreibung wird in die Embed-Beschreibung uebernommen; ohne Beschreibung
    bleibt die Standardzeile."""
    print('[weekly announcement includes description]')
    tmpdir = setup_temp_config()
    orig_results = wp.rookhub.get_weekly_results
    try:
        wp.rookhub.get_weekly_results = lambda wid, timeout=15: {'total': 2, 'completedCount': 0, 'players': []}

        ch = FakeChannel(channel_id=88888)
        post = {'id': 7, 'title': 'Mate in 2', 'description': 'Diese Woche: Damenopfer!',
                'scheduledAt': '2026-06-19T18:00:00'}
        run_async(wp._post_announcement(ch, post))
        embed = ch.threads[0].sent[0].kwargs.get('embed')
        check('Beschreibung im Embed', 'Damenopfer' in (embed.description or ''))
        check('Standardzeile bleibt daneben', 'Wochenpost' in (embed.description or ''))

        # Ohne Beschreibung → nur die Standardzeile.
        ch2 = FakeChannel(channel_id=88888)
        run_async(wp._post_announcement(ch2, {'id': 8, 'title': 'Ohne', 'scheduledAt': '2026-06-19T18:00:00'}))
        embed2 = ch2.threads[0].sent[0].kwargs.get('embed')
        check('Standardzeile ohne Beschreibung', 'Wochenpost' in (embed2.description or ''))
    finally:
        wp.rookhub.get_weekly_results = orig_results
        teardown_temp_config(tmpdir)
    print()


def test_weekly_results_format():
    """format_weekly_results: wer erledigt + gelöst/total + Gesamtzeit je User (rein)."""
    print('[weekly results format]')
    empty = wp.format_weekly_results({'players': [], 'total': 5, 'completedCount': 0})
    check('leer → Hinweis', 'niemand' in empty.lower())

    res = {
        'total': 5, 'completedCount': 1,
        'players': [
            {'name': 'Alice', 'discordId': 'd1', 'solvedCount': 4, 'playedCount': 5, 'totalSeconds': 90, 'completed': True, 'hintsUsed': 2},
            {'name': 'Bob', 'discordId': None, 'solvedCount': 2, 'playedCount': 3, 'totalSeconds': 605, 'completed': False, 'hintsUsed': 0},
        ],
    }
    out = wp.format_weekly_results(res)
    check('discord-mention', '<@d1>' in out)
    check('name-fallback ohne discord', 'Bob' in out)
    check('x/y angezeigt', '4/5' in out and '2/5' in out)
    check('gesamtzeit formatiert (m:ss)', '1:30' in out and '10:05' in out)
    check('erledigt-marker ✅', '✅' in out)
    check('completed-count im Header', '1 erledigt' in out)
    # 💡 nur bei Spielern, die mit Tipps gelöst haben (hintsUsed > 0).
    alice_line = [l for l in out.splitlines() if '<@d1>' in l][0]
    bob_line = [l for l in out.splitlines() if 'Bob' in l][0]
    check('💡 bei Alice (mit Tipps)', '💡' in alice_line)
    check('kein 💡 bei Bob (ohne Tipps)', '💡' not in bob_line)
    check('normale Namen byte-gleich', bob_line == 'Bob — 2/5 · 10:05')

    # S4-003: frei waehlbare RookHub-Namen duerfen im Embed kein Markdown/keinen Masked Link bilden.
    evil = wp.format_weekly_results({'total': 1, 'completedCount': 0, 'players': [
        {'name': '[Gratis Nitro](https://evil.example/n)', 'solvedCount': 1, 'totalSeconds': 5},
        {'name': '# Header\n> Zitat', 'solvedCount': 1, 'totalSeconds': 5},
    ]})
    check('Masked Link im Namen zerlegt', '[Gratis Nitro](' not in evil and '\\[Gratis Nitro\\]' in evil)
    check('Header/Zitat im Namen escaped, kein Zeilenumbruch',
          '\\# Header \\> Zitat' in evil and len(evil.splitlines()) == 3)
    print()


def test_weekly_results_modes():
    """Modus-Anzeige: 'einfach' (Figuren ziehbar) wird ausgewiesen, reines Training bleibt unmarkiert;
    fehlende Felder (aeltere RookHub-Version) aendern die Ausgabe nicht."""
    print('[weekly results modes]')
    res = {
        'total': 5, 'completedCount': 0,
        'players': [
            # nur Training → keine Modus-Markierung (Standardfall, haelt die Liste ruhig)
            {'name': 'Trainer', 'solvedCount': 5, 'playedCount': 5, 'totalSeconds': 60,
             'trainingCount': 5, 'easyCount': 0},
            # gemischt → Anzahl der einfachen Puzzles
            {'name': 'Mixi', 'solvedCount': 4, 'playedCount': 5, 'totalSeconds': 60,
             'trainingCount': 3, 'easyCount': 2},
            # nur einfach
            {'name': 'Easy', 'solvedCount': 3, 'playedCount': 3, 'totalSeconds': 60,
             'trainingCount': 0, 'easyCount': 3},
        ],
    }
    out = wp.format_weekly_results(res)
    trainer = [l for l in out.splitlines() if 'Trainer' in l][0]
    mixi = [l for l in out.splitlines() if 'Mixi' in l][0]
    easy = [l for l in out.splitlines() if 'Easy' in l][0]
    check('reines Training ohne Zusatz', 'einfach' not in trainer)
    check('gemischt zeigt einfache Anzahl', '2× einfach' in mixi)
    check('nur einfach zeigt Anzahl', '3× einfach' in easy)

    # Abwaertskompatibel: alte RookHub-Instanz schickt die Felder nicht → nichts Zusaetzliches.
    legacy = {
        'total': 5, 'completedCount': 1,
        'players': [
            {'name': 'Alt', 'discordId': 'd9', 'solvedCount': 5, 'playedCount': 5,
             'totalSeconds': 90, 'completed': True, 'hintsUsed': 1},
        ],
    }
    out_legacy = wp.format_weekly_results(legacy)
    check('ohne Modus-Felder kein Zusatz', 'einfach' not in out_legacy)
    check('ohne Modus-Felder Rest unveraendert', '<@d9> — 5/5 · 1:30 (💡)' in out_legacy)

    # Robust gegen Muell-Werte (None/Strings) aus der Payload.
    junk = {'total': 2, 'completedCount': 0,
            'players': [{'name': 'Junk', 'solvedCount': 1, 'totalSeconds': 10,
                         'trainingCount': None, 'easyCount': 'zwei'}]}
    check('Muell-Werte kippen das Format nicht', 'einfach' not in wp.format_weekly_results(junk))
    print()


class _FlakyThread:
    """Thread, dessen send scheitert, solange ``fail`` gesetzt ist (z. B. Discord 400/5xx)."""
    _counter = 0

    def __init__(self, name, box):
        _FlakyThread._counter += 1
        self.id = 700000 + _FlakyThread._counter
        self.name = name
        self.sent = []
        self._box = box

    async def send(self, content=None, **kwargs):
        if self._box['fail']:
            raise RuntimeError('400 Bad Request (Invalid Form Body)')
        from test_helpers import FakeMessage
        msg = FakeMessage(content=content, **kwargs)
        self.sent.append(msg)
        return msg


class _ThreadChannel(FakeChannel):
    """Channel mit Thread-Cache wie discord.TextChannel.get_thread."""

    def __init__(self, box, channel_id=88888):
        super().__init__(channel_id=channel_id)
        self._box = box
        self.deleted = set()

    async def create_thread(self, name='thread', **kwargs):
        thread = _FlakyThread(name, self._box)
        self.threads.append(thread)
        return thread

    def get_thread(self, thread_id):
        return next((t for t in self.threads if t.id == thread_id and t.id not in self.deleted), None)


def test_weekly_announcement_retry_reuses_thread():
    """N10-001: scheitert der Versand nach create_thread, legt der naechste Lauf keinen weiteren
    Thread an, sondern nutzt den vorgemerkten; nach _MAX_ATTEMPTS Fehlversuchen wird aufgegeben."""
    print('[weekly announcement retry reuses thread]')
    tmpdir = setup_temp_config()
    box = {'fail': True}
    ch = _ThreadChannel(box)

    async def _fetch_channel(cid):
        raise RuntimeError('404 Unknown Channel')

    fake_bot = MagicMock()
    fake_bot.get_channel = lambda cid: ch if cid == 88888 else None
    fake_bot.fetch_channel = _fetch_channel
    old_bot, old_cid = wp._bot, wp._channel_id
    orig_get, orig_results = wp.rookhub.get_weekly_posts, wp.rookhub.get_weekly_results
    wp._bot, wp._channel_id = fake_bot, 88888
    try:
        from test_helpers import atomic_write
        now = datetime.now(timezone.utc)
        atomic_write(wp.WEEKLY_STATE_FILE, {'posted_ids': [], 'seeded': True, 'threads': {}})  # Altbestand ohne pending
        post = {'id': 11, 'title': 'Woche 11', 'scheduledAt': _iso(now - timedelta(minutes=5))}
        wp.rookhub.get_weekly_posts = lambda timeout=15: [post]
        wp.rookhub.get_weekly_results = lambda wid, timeout=15: None

        run_async(wp.run_weekly_announcements())
        run_async(wp.run_weekly_announcements())
        check('2 gescheiterte Laeufe → nur 1 Thread', len(ch.threads) == 1)
        check('Fehlversuche gezaehlt', wp._pending(11).get('failures') == 2)
        check('Thread vorgemerkt', wp._pending(11).get('thread_id') == ch.threads[0].id)
        check('noch nicht als gepostet markiert', 11 not in wp._posted_ids())

        box['fail'] = False
        run_async(wp.run_weekly_announcements())
        check('Erfolg im vorgemerkten Thread, kein neuer', len(ch.threads) == 1 and len(ch.threads[0].sent) == 1)
        check('danach gepostet', 11 in wp._posted_ids())
        check('Zwischenstand aufgeraeumt', wp._pending(11) == {})
        check('Embed-Message fuer Updates gemerkt', (wp._thread_for(11) or {}).get('channel_id') == ch.threads[0].id)

        # Vorgemerkter Thread inzwischen geloescht (nicht im Cache, fetch 404) → neuer Thread.
        box['fail'] = True
        post2 = {'id': 12, 'title': 'Woche 12', 'scheduledAt': _iso(now - timedelta(minutes=4))}
        wp.rookhub.get_weekly_posts = lambda timeout=15: [post, post2]
        run_async(wp.run_weekly_announcements())
        ch.deleted.add(ch.threads[-1].id)
        box['fail'] = False
        run_async(wp.run_weekly_announcements())
        check('geloeschter Thread → genau ein neuer', len(ch.threads) == 3 and len(ch.threads[-1].sent) == 1)

        # Dauerfehler: nach _MAX_ATTEMPTS aufgeben (als gepostet markieren, nicht weiter versuchen).
        box['fail'] = True
        post3 = {'id': 13, 'title': 'Woche 13', 'scheduledAt': _iso(now - timedelta(minutes=3))}
        wp.rookhub.get_weekly_posts = lambda timeout=15: [post3]
        for _ in range(wp._MAX_ATTEMPTS):
            run_async(wp.run_weekly_announcements())
        check('nach _MAX_ATTEMPTS aufgegeben', 13 in wp._posted_ids() and wp._pending(13) == {})
        n_threads = len(ch.threads)
        run_async(wp.run_weekly_announcements())
        check('nach dem Aufgeben kein weiterer Versuch', len(ch.threads) == n_threads)
        check('ueber alle Fehlversuche nur 1 Thread fuer #13', sum(1 for t in ch.threads if 'Woche 13' in t.name) == 1)
    finally:
        wp.rookhub.get_weekly_posts, wp.rookhub.get_weekly_results = orig_get, orig_results
        wp._bot, wp._channel_id = old_bot, old_cid
        teardown_temp_config(tmpdir)
    print()


def test_weekly_discord_limits():
    """N10-001: Embed-Titel <= 256 (RookHub erlaubt 300), Fortschrittsfeld <= 1024 Zeichen."""
    print('[weekly discord limits]')
    tmpdir = setup_temp_config()
    orig_results = wp.rookhub.get_weekly_results
    try:
        wp.rookhub.get_weekly_results = lambda wid, timeout=15: None
        ch = FakeChannel(channel_id=88888)
        long_title = 'Kapitel ' + 'sehr langer Titel ' * 16   # ~300 Zeichen
        run_async(wp._post_announcement(ch, {'id': 21, 'title': long_title,
                                             'scheduledAt': '2026-06-19T18:00:00'}))
        embed = ch.threads[0].sent[0].kwargs.get('embed')
        check('Testtitel > 256', len(long_title) > 256)
        check('Titel > 256 gekuerzt', len(embed.title) <= 256 and embed.title.endswith('…'))
        ch2 = FakeChannel(channel_id=88888)
        run_async(wp._post_announcement(ch2, {'id': 22, 'title': 'Kurz', 'scheduledAt': '2026-06-19T18:00:00'}))
        check('kurzer Titel unveraendert', ch2.threads[0].sent[0].kwargs.get('embed').title == 'Kurz')

        players = [{'name': f'{i:02d}' + 'x' * 48, 'solvedCount': 15, 'totalSeconds': 36000,
                    'completed': True, 'hintsUsed': 1, 'easyCount': 99} for i in range(20)]
        out = wp.format_weekly_results({'total': 15, 'completedCount': 20, 'players': players})
        shown = [l for l in out.splitlines() if l.startswith('✅')]
        more = next((l for l in out.splitlines() if l.startswith('+')), '')
        check('Feldwert <= 1024', len(out) <= 1024)
        check('Fusszeile bleibt', out.endswith('\n_(20 erledigt)_'))
        check('+N weitere zaehlt die weggefallenen mit', more == f'+{20 - len(shown)} weitere' and len(shown) < 15)
    finally:
        wp.rookhub.get_weekly_results = orig_results
        teardown_temp_config(tmpdir)
    print()


class _DiscordError(Exception):
    def __init__(self, text, status, code=0):
        super().__init__(text)
        self.status, self.code = status, code


class _ProgressEmbed:
    def __init__(self):
        self.fields = []

    def add_field(self, **kw):
        self.fields.append(kw)

    def set_field_at(self, idx, **kw):
        self.fields[idx] = kw


class _ArchThread:
    """Wochenpost-Thread, der wie Discord Nachrichten-Edits im archivierten Zustand ablehnt."""

    def __init__(self, archived=True, locked=False):
        self.id, self.archived, self.locked = 501, archived, locked
        self.embeds = [_ProgressEmbed()]
        self.log = []            # Reihenfolge: 'open' | 'write' | 'close'
        self.edit_error = None   # Fehler beim Oeffnen
        self.msg_error = None    # Fehler beim Schreiben

    async def edit(self, archived):
        if self.edit_error:
            raise self.edit_error
        self.archived = archived
        self.log.append('close' if archived else 'open')

    @property
    def value(self):
        return self.embeds[0].fields[0]['value'] if self.embeds[0].fields else ''

    async def fetch_message(self, message_id):
        thread = self

        class _Msg:
            embeds = thread.embeds

            async def edit(self, embed):
                if thread.msg_error:
                    raise thread.msg_error
                if thread.archived:
                    raise _DiscordError('400 Bad Request (error code: 50083): Thread is archived', 400, 50083)
                thread.log.append('write')

        return _Msg()


def _progress(solved):
    return {'total': 9, 'completedCount': 0,
            'players': [{'name': 'Bob', 'solvedCount': solved, 'totalSeconds': 5}]}


def test_weekly_update_archived_thread():
    """Fortschritt im archivierten Thread: gesammelt oeffnen → schreiben → archivieren; gesperrt oder
    ohne Rechte → auslassen und einmal warnen; Neustart waehrend des Sammelns → nachholen."""
    print('[weekly update archived thread]')
    tmpdir = setup_temp_config()
    orig_wait, orig_warn = wp._ARCHIVED_COLLECT_SECONDS, wp.log.warning
    orig_results = wp.rookhub.get_weekly_results
    wp._ARCHIVED_COLLECT_SECONDS = 0.02
    warnings = []
    wp.log.warning = lambda msg, *a, **k: warnings.append(msg % a if a else msg)

    def _bot_for(thread, cached=False):
        async def _fetch(cid):
            return thread
        bot = MagicMock()
        bot.get_channel = lambda cid: thread if cached else None
        bot.fetch_channel = _fetch
        return bot

    async def _drain():
        while wp._archived_tasks:
            await asyncio.gather(*list(wp._archived_tasks), return_exceptions=True)

    def _apply(thread, *solved, cached=False):
        async def _run():
            bot = _bot_for(thread, cached)
            for n in solved:
                await wp.apply_weekly_update(bot, 30, _progress(n))
            await _drain()
        run_async(_run())

    def _dirty():
        return bool(wp._thread_for(30).get('dirty'))

    try:
        # Mehrere Updates kurz hintereinander → einmal auf/zu, letzter Stand gewinnt.
        wp.remember_weekly(30, 501, 601)
        th = _ArchThread()
        _apply(th, 1, 2, 3)
        check('einmal oeffnen, schreiben, archivieren', th.log == ['open', 'write', 'close'])
        check('letzter Stand steht im Embed', '3/9' in th.value)
        check('Vormerkung geloescht, keine Warnung', not _dirty() and warnings == [])
        check('Sammler aufgeraeumt', wp._archived_updates == {})

        # Update, das waehrend des Schreibens eintrifft, geht nicht verloren.
        th = _ArchThread()

        async def _late():
            bot = _bot_for(th)
            orig_edit = th.edit

            async def _edit(archived):
                await orig_edit(archived)
                if th.log == ['open']:
                    await wp.apply_weekly_update(bot, 30, _progress(5))
            th.edit = _edit
            await wp.apply_weekly_update(bot, 30, _progress(4))
            await _drain()
        run_async(_late())
        check('spaetes Update in eigenem Durchgang', th.log == ['open', 'write', 'close'] * 2 and '5/9' in th.value)
        check('danach nichts mehr vorgemerkt', not _dirty())

        # Offener Thread: sofort schreiben, nicht archivieren.
        th = _ArchThread(archived=False)
        _apply(th, 1, 2, cached=True)
        check('offener Thread: direkt geschrieben', th.log == ['write', 'write'] and th.archived is False)

        # Cache veraltet (Thread eben erst archiviert): Fehler 50083 → gesammelter Weg.
        th = _ArchThread()
        stale = _ArchThread(archived=False)
        stale.msg_error = _DiscordError('Thread is archived', 400, 50083)

        async def _stale():
            bot = _bot_for(th)
            bot.get_channel = lambda cid: stale
            await wp.apply_weekly_update(bot, 30, _progress(6))
            await _drain()
        run_async(_stale())
        check('50083 → oeffnen und nachholen', th.log == ['open', 'write', 'close'] and '6/9' in th.value)
        check('bis hierher keine Warnung', warnings == [])

        # Gesperrt: nicht anfassen, je Post nur einmal warnen.
        th = _ArchThread(locked=True)
        _apply(th, 1, 2)
        check('gesperrter Thread bleibt unberuehrt', th.log == [] and th.archived is True)
        check('gesperrt: genau eine Warnung', len(warnings) == 1 and 'gesperrt' in warnings[0])

        # Fehlende Rechte beim Oeffnen: ebenfalls einmal; neuer Post (Eintrag) warnt wieder.
        warnings.clear()
        wp.remember_weekly(30, 501, 601)
        th = _ArchThread()
        th.edit_error = wp.discord.Forbidden('403 Missing Permissions')
        _apply(th, 1)
        _apply(th, 2)
        check('ohne Rechte: genau eine Warnung', len(warnings) == 1 and 'Rechte' in warnings[0])
        check('ohne Rechte: nichts vorgemerkt', not _dirty())

        # Schreiben scheitert: Thread wird trotzdem wieder archiviert.
        wp.remember_weekly(30, 501, 601)
        th = _ArchThread()
        th.msg_error = _DiscordError('503 Service Unavailable', 503)
        _apply(th, 7)
        check('nach Schreibfehler wieder archiviert', th.log == ['open', 'close'] and th.archived is True)
        check('voruebergehender Fehler bleibt vorgemerkt', _dirty())

        async def _resume(thread):
            await wp.resume_archived_updates(_bot_for(thread))
            await _drain()

        # RookHub nicht erreichbar → Vormerkung bleibt; danach Stand frisch von dort geholt.
        wp.rookhub.get_weekly_results = lambda wid, timeout=15: None
        run_async(_resume(th))
        check('RookHub weg → bleibt vorgemerkt', _dirty())

        # Neustart waehrend des Sammelns: Task abgebrochen, Vormerkung steht in der Datei.
        wp.remember_weekly(30, 501, 601)
        th = _ArchThread()

        async def _killed():
            await wp.apply_weekly_update(_bot_for(th), 30, _progress(7))
            await asyncio.sleep(0)
            for task in list(wp._archived_tasks):
                task.cancel()
            await _drain()
        run_async(_killed())
        check('Neustart: nichts geschrieben, aber vorgemerkt', th.log == [] and _dirty())
        wp.rookhub.get_weekly_results = lambda wid, timeout=15: _progress(8)
        run_async(_resume(th))
        check('nach Neustart nachgeholt', th.log == ['open', 'write', 'close'] and '8/9' in th.value)
        run_async(_resume(th))
        check('nur einmal nachgeholt', len(th.log) == 3 and not _dirty())
    finally:
        wp._ARCHIVED_COLLECT_SECONDS, wp.log.warning = orig_wait, orig_warn
        wp.rookhub.get_weekly_results = orig_results
        wp._archived_updates.clear()
        teardown_temp_config(tmpdir)
    print()


def test_weekly_update_fetch_channel_errors():
    """Thread nicht im Cache und fetch_channel scheitert: 5xx/Netz → nachholen, fehlende Rechte →
    einmal warnen, geloescht → still. Glueckwunsch-DMs entfallen nur beim geloeschten Thread."""
    from core import reinforcement
    print('[weekly update fetch_channel errors]')
    tmpdir = setup_temp_config()
    orig_wait, orig_warn = wp._ARCHIVED_COLLECT_SECONDS, wp.log.warning
    orig_results = wp.rookhub.get_weekly_results
    orig_new, orig_spawn = reinforcement.new_weekly_completions, reinforcement.spawn_dm
    orig_notify = reinforcement.notify_weekly_completed
    wp._ARCHIVED_COLLECT_SECONDS = 0.02
    warnings, dms = [], []
    wp.log.warning = lambda msg, *a, **k: warnings.append(msg % a if a else msg)
    reinforcement.new_weekly_completions = lambda wid, players: [{'discordId': 7}]
    reinforcement.notify_weekly_completed = lambda bot, did, wid: did
    reinforcement.spawn_dm = dms.append

    def _run(thread, errors, *solved, resume=False):
        """``errors``: Fehler der ersten fetch_channel-Aufrufe, danach kommt der Thread."""
        errors = list(errors)

        async def _fetch(cid):
            if errors:
                raise errors.pop(0)
            return thread
        bot = MagicMock()
        bot.get_channel = lambda cid: None
        bot.fetch_channel = _fetch

        async def _go():
            for n in solved:
                await wp.apply_weekly_update(bot, 31, _progress(n))
            if resume:
                await wp.resume_archived_updates(bot)
            while wp._archived_tasks:
                await asyncio.gather(*list(wp._archived_tasks), return_exceptions=True)
        run_async(_go())

    def _dirty():
        return bool(wp._thread_for(31).get('dirty'))

    try:
        # Einmaliger 503: der Sammler holt den Thread erneut und schreibt.
        wp.remember_weekly(31, 501, 601)
        th = _ArchThread()
        _run(th, [_DiscordError('503 Service Unavailable', 503)], 1)
        check('503 beim Holen: nachgeholt', th.log == ['open', 'write', 'close'] and '1/9' in th.value)
        check('503 beim Holen: DM trotzdem, nichts offen', dms == [7] and not _dirty() and warnings == [])

        # Laengerer Netzausfall: bleibt vorgemerkt, der Loop holt es nach.
        dms.clear()
        th = _ArchThread()
        _run(th, [OSError('Netz weg'), OSError('Netz weg')], 2)
        check('Netz weg: vorgemerkt, DM trotzdem', th.log == [] and _dirty() and dms == [7])
        wp.rookhub.get_weekly_results = lambda wid, timeout=15: _progress(3)
        _run(th, [], resume=True)
        check('Netz weg: vom Loop nachgeholt', '3/9' in th.value and not _dirty())

        # Kein Zugriff auf den Kanal: genau eine Warnung, DMs gehen raus.
        warnings.clear()
        dms.clear()
        wp.remember_weekly(31, 501, 601)
        th = _ArchThread()
        _run(th, [wp.discord.Forbidden('403 Missing Access')] * 2, 4, 5)
        check('403 beim Holen: genau eine Warnung', len(warnings) == 1 and 'Rechte' in warnings[0])
        check('403 beim Holen: DMs, nichts vorgemerkt', dms == [7, 7] and th.log == [] and not _dirty())

        # Thread geloescht: still auslassen.
        warnings.clear()
        dms.clear()
        _run(th, [wp.discord.NotFound('404 Unknown Channel')], 6)
        check('404 beim Holen: still ausgelassen', warnings == [] and dms == [] and not _dirty())
    finally:
        wp._ARCHIVED_COLLECT_SECONDS, wp.log.warning = orig_wait, orig_warn
        wp.rookhub.get_weekly_results = orig_results
        reinforcement.new_weekly_completions, reinforcement.spawn_dm = orig_new, orig_spawn
        reinforcement.notify_weekly_completed = orig_notify
        wp._archived_updates.clear()
        teardown_temp_config(tmpdir)
    print()
