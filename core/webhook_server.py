"""HTTP-Webhook-Empfaenger fuer RookHub-Events (z. B. Daily-Puzzle-Solve).

RookHub feuert ``POST /webhook/puzzle-attempt`` mit HMAC-signiertem Body. Der
Server laeuft als aiohttp-Site neben dem discord.py-Bot-Loop (gleiches Event-
Loop, kein eigener Thread). Wenn das Puzzle in der Nachricht dem gemerkten
Daily-Post entspricht, wird der Embed aktualisiert.

Konfig via Env:
- ``WEBHOOK_PORT`` (default 9000) — interne Bind-Port im Compose-Netz.
- ``WEBHOOK_BIND_HOST`` (default 0.0.0.0).
- ``WEBHOOK_SECRET`` — Shared-Secret mit RookHub. Leer = Webhook deaktiviert.

Schnittstelle:
- :func:`start(bot, host, port, secret)` startet den Server, gibt das ``AppRunner``-
  Objekt zurueck (oder ``None`` wenn deaktiviert).
- :func:`stop(runner)` schliesst sauber.

Sicherheit:
- HMAC-SHA256 ueber ``"<ts>.<body>"`` (rohe Request-Bytes), signed mit ``WEBHOOK_SECRET``.
- Header ``X-Webhook-Signature: sha256=<hex>`` + ``X-Webhook-Timestamp: <unix-sekunden>``
  (Pflicht, ±5 min Fenster = Replay-Schutz; ohne Zeitstempel → 401).
- ``hmac.compare_digest`` gegen Timing-Angriffe.
- 401 bei fehlender/falscher Signatur, 400 bei kaputtem JSON, 200 sonst (auch
  wenn der Daily-Post nicht zur gelieferten puzzleId passt — vermeidet
  Retry-Loops auf RookHub-Seite, dort steht das schliesslich nur als „Info").
- ``GET /webhook/build-info`` ist separat abgesichert (der Port ist host-published,
  die Commit-SHA soll nicht oeffentlich lesbar sein): ``X-Bot-Timestamp`` +
  ``X-Bot-Signature`` mit ``ROOKHUB_STATS_SECRET``, s. :func:`_verify_build_info_auth`.
"""

import asyncio
import hashlib
import hmac
import json
import logging
import os
import time
from typing import Any

from aiohttp import web

from core.secret_env import secret_from_env

log = logging.getLogger('schach-bot')

# Replay-/Timestamp-Schutz: der ``X-Webhook-Timestamp``-Header ist Pflicht, fliesst
# in die HMAC ein UND muss innerhalb dieses Fensters (Sekunden) liegen. Der fruehere
# rueckwaertskompatible Pfad (HMAC nur ueber den Body, ohne Zeitstempel = unbegrenzt
# replaybar) ist entfernt, s. _verify_signature.
_TIMESTAMP_HEADER = 'X-Webhook-Timestamp'
_TIMESTAMP_TOLERANCE = 300  # ±5 min
# Maximale akzeptierte Body-Groesse fuer Webhook-POSTs (Schutz vor Speicher-DoS).
_MAX_BODY_SIZE = 256 * 1024  # 256 KiB
# Zeitgrenzen (Sekunden), damit keine Verbindung haengen bleibt. Leerlauf bzw. noch keine Anfrage:
# aiohttps Vorgabe ist ueber eine Stunde; laenger als die 60 s, nach denen RookHubs HttpClient
# ungenutzte Verbindungen selbst schliesst, sonst traefe eine Meldung auf eine gerade getrennte.
_KEEPALIVE_TIMEOUT = 75
# Vollstaendiger Body einer Anfrage (kleines JSON).
_BODY_TIMEOUT = 15


def _verify_signature(secret: str, body: bytes, signature_header: str | None,
                      timestamp_header: str | None = None, now: float | None = None) -> bool:
    """Prueft den ``X-Webhook-Signature``-Header gegen HMAC-SHA256.

    Replay-Schutz (Pflicht): ``timestamp_header`` (Wert des ``X-Webhook-Timestamp``-
    Headers, Unix-Sekunden) MUSS gesetzt sein und innerhalb ±``_TIMESTAMP_TOLERANCE``
    liegen; die HMAC wird ueber ``"<ts>.<body>"`` gebildet, so kann ein abgefangener
    Request nach Ablauf des Fensters nicht erneut eingespielt werden. Fehlt der Header
    oder ist er leer → ``False`` (wie ``BotStatsController.VerifySignature`` in der
    Gegenrichtung). Der fruehere Rueckfall auf eine HMAC nur ueber ``body`` ist
    entfernt: rookhub (``SchachBotWebhookService``) schickt den Zeitstempel in allen
    drei Webhooks mit. Ein Rollback von rookhub auf einen Stand ohne
    ``X-Webhook-Timestamp`` braucht deshalb auch den Bot-Rollback.
    """
    if not signature_header:
        return False
    if signature_header.startswith('sha256='):
        signature_header = signature_header[len('sha256='):]

    if timestamp_header is None or str(timestamp_header).strip() == '':
        log.warning('Webhook: X-Webhook-Timestamp fehlt — abgewiesen (kein Replay-Schutz ohne Zeitstempel)')
        return False
    try:
        ts = int(str(timestamp_header).strip())
    except (ValueError, TypeError):
        log.warning('Webhook: ungueltiger Timestamp-Header %r', timestamp_header)
        return False
    if now is None:
        now = time.time()
    if abs(now - ts) > _TIMESTAMP_TOLERANCE:
        log.warning('Webhook: Timestamp ausserhalb Fenster (ts=%s now=%s diff=%.0fs)',
                    ts, int(now), abs(now - ts))
        return False
    signed = str(ts).encode('utf-8') + b'.' + body

    expected = hmac.new(secret.encode('utf-8'), signed, hashlib.sha256).hexdigest()
    try:
        return hmac.compare_digest(expected, signature_header)
    except Exception:
        return False


def _verify_request(secret: str, raw: bytes, request: web.Request) -> bool:
    """Bequemer Wrapper: zieht Signatur- + Timestamp-Header aus dem Request."""
    return _verify_signature(
        secret, raw,
        request.headers.get('X-Webhook-Signature'),
        request.headers.get(_TIMESTAMP_HEADER),
    )


def _is_int(value: Any) -> bool:
    """True nur fuer echte ints — ``bool`` (Subklasse von int) wird abgelehnt."""
    return type(value) is int


async def _read_verified_json(secret: str, request: web.Request, label: str = 'Webhook'):
    """Liest den Body, prüft HMAC/Timestamp und parst JSON — der in allen Handlern
    identische Eingangsblock, hier einmal zentral.

    Rückgabe: ``(payload, None)`` bei Erfolg, sonst ``(None, web.Response)`` mit der
    passenden 401/400/408-Antwort (der Aufrufer gibt sie einfach zurück).
    """
    try:
        raw = await asyncio.wait_for(request.read(), _BODY_TIMEOUT)
    except asyncio.TimeoutError:
        log.warning('%s: Body nach %s s nicht vollständig', label, _BODY_TIMEOUT)
        response = web.Response(status=408, text='body timeout')
        response.force_close()
        return None, response
    if not _verify_request(secret, raw, request):
        log.warning('%s: HMAC-Signatur ungültig (len=%d)', label, len(raw))
        return None, web.Response(status=401, text='invalid signature')
    try:
        return json.loads(raw.decode('utf-8')), None
    except Exception as e:
        log.warning('%s: kaputter JSON-Body: %s', label, e)
        return None, web.Response(status=400, text='invalid json')


def _make_handler(bot, secret: str):
    """Baut den aiohttp-Handler, der den Bot per Closure mitnimmt."""
    from puzzle import daily_results

    async def handle(request: web.Request) -> web.Response:
        payload, err = await _read_verified_json(secret, request, 'Webhook')
        if err:
            return err

        puzzle_id = payload.get('puzzleId')
        if not _is_int(puzzle_id):
            return web.Response(status=400, text='missing puzzleId')

        # Aktuelles ODER frueheres Daily (History): wer das gestrige Puzzle erst heute
        # loest, soll trotzdem im gestrigen Post stehen.
        cur = daily_results.find(puzzle_id)
        if not cur:
            log.debug('Webhook fuer puzzle %s passt zu keinem gemerkten Daily-Post.', puzzle_id)
            return web.Response(status=200, text='not a tracked daily')

        # RookHub liefert ein Sub-Objekt ``results`` mit den Solver-Daten,
        # akzeptiert aber auch eine flache Form (alle Keys auf Top-Level) —
        # so kann RookHub den Payload-Schaden des aufrufenden Codes minimal halten.
        results = payload.get('results') if isinstance(payload.get('results'), dict) else payload
        # Reinforcement-DMs („heutiges Tagespuzzle gelöst“) nur fuers aktuelle Daily;
        # ein spaet geloestes fruehers Daily aktualisiert nur dessen Post (S2-004).
        await daily_results.apply_solver_update(
            bot, cur, results, notify=daily_results.is_current(puzzle_id))
        return web.Response(status=200, text='ok')

    return handle


def _make_daily_regenerate_handler(bot, secret: str, daily_channels):
    """Handler für ``POST /webhook/daily-regenerate`` — postet das neu generierte Tagespuzzle.

    ``daily_channels``: Liste von ``(channel_id, lang)`` (Haupt-Guild + gespiegelte
    2. Guild; lang = de/en pro Channel). Einzelne IDs (ohne Sprache) werden toleriert.
    Der alte Post wird in JEDEM gemerkten Channel in dessen Sprache als ersetzt markiert;
    das neue Daily wird in ALLE konfigurierten Channels gepostet (gleiches Puzzle, da
    RookHubs ``daily`` pro Tag deterministisch ist)."""
    from puzzle import daily_results
    from core import i18n

    # Normalisieren auf Liste von (channel_id, lang). Einzel-int/Liste-von-int tolerieren.
    if isinstance(daily_channels, int):
        daily_channels = [daily_channels]
    norm_channels: list[tuple[int, str]] = []
    for entry in (daily_channels or []):
        if isinstance(entry, (tuple, list)):
            cid = int(entry[0]); lang = i18n.norm(entry[1] if len(entry) > 1 else None)
        else:
            cid = int(entry); lang = i18n.DEFAULT_LANG
        if cid:
            norm_channels.append((cid, lang))

    async def handle(request: web.Request) -> web.Response:
        payload, err = await _read_verified_json(secret, request, 'DailyRegenerate-Webhook')
        if err:
            return err

        date_str = payload.get('date')
        new_puzzle_id = payload.get('puzzleId')
        if not date_str or not _is_int(new_puzzle_id):
            return web.Response(status=400, text='missing date or puzzleId')

        log.info('DailyRegenerate-Webhook: date=%s newPuzzleId=%s', date_str, new_puzzle_id)

        cur = daily_results.current()
        # Idempotenz: feuert RookHub den Regenerate mehrfach (Retry/Doppel-Klick),
        # darf NICHT wiederholt ein neues Daily gepostet werden. Steht das aktuell
        # gemerkte Puzzle bereits auf ``new_puzzle_id``, ist die Regeneration schon
        # verarbeitet → no-op (sonst entstuenden Duplikat-Posts/Reinforcement-DMs).
        if cur and cur.get('date') == date_str and cur.get('puzzle_id') == new_puzzle_id:
            log.info('DailyRegenerate: puzzle %s bereits aktuell (date=%s) – idempotenter no-op.',
                     new_puzzle_id, date_str)
            return web.Response(status=200, text='already current')

        # NUR das aktive (heutige) Tagespuzzle live ersetzen. Ein Regenerate fuer einen
        # VERGANGENEN Tag darf KEIN Discord-Update ausloesen: post_rookhub_puzzle('daily')
        # holt immer das HEUTIGE Puzzle (RookHubs daily-Pool = heute) und remember() stempelt
        # es als heutiges — bei einem Alt-Datum wuerde also verfrueht das heutige Puzzle
        # gepostet und die Solver-Verfolgung aufs falsche Puzzle umgebogen. (current().date
        # hinkt bis zum Tages-Post dem gestrigen Daily hinterher, darum reicht
        # cur.date == date_str allein nicht — date_str muss zusaetzlich == heute sein.)
        today = daily_results._today()
        if cur and cur.get('date') == date_str and date_str == today:
            # Alten Post in JEDEM gemerkten Channel als ersetzt markieren
            # (_posts_of normalisiert auch migriertes Einzel-Format).
            for post in daily_results._posts_of(cur):
                try:
                    old_ch = bot.get_channel(post['channel_id']) or await bot.fetch_channel(post['channel_id'])
                    old_msg = await old_ch.fetch_message(post['message_id'])
                    await old_msg.reply(i18n.t('daily.replaced', post.get('lang')))
                except Exception as e:
                    log.warning('DailyRegenerate: Alter Post (Channel %s) nicht erreichbar: %s',
                                post.get('channel_id'), e)

            # Neues Daily in ALLE Channels posten (holt frisches Puzzle von RookHub;
            # remember() sammelt die Posts unter dem neuen Puzzle). Sprache pro Channel.
            from puzzle import posting
            for cid, lang in norm_channels:
                try:
                    channel = bot.get_channel(cid) or await bot.fetch_channel(cid)
                    await posting.post_rookhub_puzzle(channel, 'daily', with_board=True, lang=lang)
                except Exception as e:
                    log.exception('DailyRegenerate: Neues Daily (Channel %s) fehlgeschlagen: %s', cid, e)
            log.info('DailyRegenerate: Neues Daily in %d Channel(s) gepostet (date=%s)',
                     len(norm_channels), date_str)
            # Schon vorhandene Loeser des neuen Puzzles sofort eintragen.
            try:
                await daily_results.refresh(bot)
            except Exception as e:
                log.warning('DailyRegenerate: Loeser-Stand nicht geholt: %s', e)
        else:
            log.info('DailyRegenerate: date=%s ist nicht das aktive heutige Daily '
                     '(current=%s, today=%s) – kein Discord-Update.',
                     date_str, cur.get('date') if cur else None, today)

        return web.Response(status=200, text='ok')

    return handle


def _make_weekly_handler(bot, secret: str):
    """Handler für ``POST /webhook/weekly-progress`` — aktualisiert den Wochenpost-Thread."""
    from commands import weeklypost

    async def handle(request: web.Request) -> web.Response:
        payload, err = await _read_verified_json(secret, request, 'Weekly-Webhook')
        if err:
            return err

        wid = payload.get('weeklyPostId')
        if not _is_int(wid):
            return web.Response(status=400, text='missing weeklyPostId')

        results = payload.get('results') if isinstance(payload.get('results'), dict) else payload
        await weeklypost.apply_weekly_update(bot, wid, results)
        return web.Response(status=200, text='ok')

    return handle


# Header-Namen fuer die Build-Info-Authentifizierung (fester Vertrag mit der
# rookhub-Abrufseite — beide Enden werden synchron gehalten).
_BUILD_INFO_TS_HEADER = 'X-Bot-Timestamp'
_BUILD_INFO_SIG_HEADER = 'X-Bot-Signature'


def _verify_build_info_auth(secret: str, ts_header: str | None, sig_header: str | None,
                            now: float | None = None) -> bool:
    """Prueft das feste Header-Schema fuer ``GET /webhook/build-info``.

    Vertrag (die rookhub-Seite baut die Header exakt so): ``X-Bot-Timestamp`` traegt
    Unix-Sekunden, ``X-Bot-Signature`` = ``"sha256=" + HMAC_SHA256(ROOKHUB_STATS_SECRET,
    "<ts>")`` hex. Der Timestamp muss innerhalb ±``_TIMESTAMP_TOLERANCE`` liegen
    (Replay-Schutz), verglichen wird via ``hmac.compare_digest``. Leeres Secret
    (ENV nicht gesetzt) deaktiviert den Endpoint → immer ``False``.
    """
    if not secret or not ts_header or not sig_header:
        return False
    ts_raw = ts_header.strip()
    try:
        ts = int(ts_raw)
    except ValueError:
        return False
    if now is None:
        now = time.time()
    if abs(now - ts) > _TIMESTAMP_TOLERANCE:
        return False
    # HMAC ueber den Header-Wert wie gesendet (keine Re-Kanonisierung — sonst wuerde
    # z. B. eine fuehrende Null die vom Client korrekt gebildete Signatur invalidieren).
    expected = 'sha256=' + hmac.new(secret.encode('utf-8'), ts_raw.encode('utf-8'),
                                    hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected.encode('utf-8'), sig_header.strip().encode('utf-8'))


def _make_build_info_handler(stats_secret: str):
    """Handler fuer ``GET /webhook/build-info`` → {sha, ref} des laufenden Images
    (aus GIT_SHA/GIT_REF-ENV).

    Nur mit gueltigem ``X-Bot-Timestamp``/``X-Bot-Signature``-Paar (s.
    :func:`_verify_build_info_auth`) — der Webhook-Port ist host-published, die
    Commit-SHA soll nicht unauthentifiziert abrufbar sein.
    """
    async def handle(request: web.Request) -> web.Response:
        if not _verify_build_info_auth(stats_secret,
                                       request.headers.get(_BUILD_INFO_TS_HEADER),
                                       request.headers.get(_BUILD_INFO_SIG_HEADER)):
            # Sichtbar machen statt still abweisen: ein 401 hier ist entweder ein
            # Konfig-Drift (Secret ungleich) oder jemand klopft den Port ab.
            log.warning('build-info: unauthentifizierter Zugriff abgewiesen (remote=%s)',
                        getattr(request, 'remote', '?'))
            return web.Response(status=401, text='unauthorized')
        return web.json_response({
            'sha': os.environ.get('GIT_SHA', ''),
            'ref': os.environ.get('GIT_REF', ''),
        })

    return handle


async def start(bot, host: str, port: int, secret: str, daily_channels=None) -> web.AppRunner | None:
    """Startet den aiohttp-Webhook-Server. Gibt den ``AppRunner`` zurueck (zum spaeteren Stop).

    Wird ``secret`` leer uebergeben, ist der Webhook deaktiviert → ``None``-Return.
    """
    if not secret:
        log.info('Webhook-Server deaktiviert (WEBHOOK_SECRET nicht gesetzt).')
        return None

    # client_max_size kappt zu grosse Bodies serverseitig (413 statt unbegrenztem
    # Speicher-Verbrauch beim .read()) — der Webhook erwartet nur kleine JSON-Payloads.
    app = web.Application(client_max_size=_MAX_BODY_SIZE)
    app.router.add_post('/webhook/puzzle-attempt', _make_handler(bot, secret))
    app.router.add_post('/webhook/weekly-progress', _make_weekly_handler(bot, secret))
    app.router.add_post('/webhook/daily-regenerate', _make_daily_regenerate_handler(bot, secret, daily_channels))
    # Health-Endpoint fuer Compose-Healthcheck.
    app.router.add_get('/webhook/health', lambda r: web.Response(status=200, text='ok'))
    # Build-Herkunft (CI setzt GIT_SHA/GIT_REF als Build-Arg → ENV). RookHubs Admin-CI-Seite
    # ruft das ab, um den GitHub-Actions-Run des laufenden Bot-Images zu markieren.
    # Authentifiziert via ROOKHUB_STATS_SECRET (dasselbe Shared-Secret wie puzzle/rookhub.py,
    # rookhub-seitig ``SchachBot__StatsSecret``) — nicht via WEBHOOK_SECRET, weil der Abrufer
    # RookHubs Stats-/Admin-Pfad ist, nicht der Solver-Webhook-Sender. Platzhalter = leer = aus.
    app.router.add_get('/webhook/build-info',
                       _make_build_info_handler(secret_from_env('ROOKHUB_STATS_SECRET',
                                                                '/webhook/build-info')))

    runner = web.AppRunner(app, keepalive_timeout=_KEEPALIVE_TIMEOUT)
    await runner.setup()
    site = web.TCPSite(runner, host, port)
    await site.start()
    log.info('Webhook-Server gestartet auf %s:%d', host, port)
    return runner


async def stop(runner: web.AppRunner | None) -> None:
    """Beendet den Webhook-Server sauber. ``None`` ist no-op."""
    if runner is None:
        return
    try:
        await runner.cleanup()
        log.info('Webhook-Server gestoppt.')
    except Exception as e:
        log.warning('Webhook-Server Cleanup fehlgeschlagen: %s', e)
