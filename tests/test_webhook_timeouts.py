"""Standalone-Test fuer die Zeitgrenzen des Webhook-Servers (core/webhook_server.py).

Ausfuehren: python tests/test_webhook_timeouts.py
Echter aiohttp-Server auf 127.0.0.1 mit freiem Port: Eine Verbindung ohne Anfrage und eine
Anfrage, deren Body nie fertig wird, werden nach der jeweiligen Grenze beendet; normale
Anfragen laufen weiter.
"""

import asyncio
import os
import sys

_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _REPO)

import discord.ext.commands  # noqa: F401 — wie bot.py vor den Handlern geladen (puzzle.commands)

from core import webhook_server as ws

_failures = []


def check(name, cond, detail=''):
    print(('  OK   ' if cond else '  FAIL ') + name + (f'  ({detail})' if detail and not cond else ''))
    if not cond:
        _failures.append(name)


async def _exchange(port, data, wait=5.0):
    """``data`` senden und die Antwort-Kopfzeilen (bzw. das Verbindungsende) lesen; None = nach
    ``wait`` s kam nichts. aiohttp schliesst nach einer Antwort auf einen unfertigen Body erst
    mit einigen Sekunden Nachlauf, deshalb zaehlt dort die Antwort mit ``Connection: close``."""
    reader, writer = await asyncio.open_connection('127.0.0.1', port)
    try:
        if data:
            writer.write(data)
            await writer.drain()
        return await asyncio.wait_for(reader.readuntil(b'\r\n\r\n'), wait)
    except asyncio.IncompleteReadError as e:   # Verbindung ohne (weitere) Antwort beendet
        return e.partial
    except asyncio.TimeoutError:
        return None
    finally:
        writer.close()


async def _run():
    runner = await ws.start(None, '127.0.0.1', 0, 'geheim')
    try:
        port = runner.addresses[0][1]
        silent, slow, health = await asyncio.gather(
            _exchange(port, b''),
            _exchange(port, b'POST /webhook/puzzle-attempt HTTP/1.1\r\nHost: x\r\n'
                            b'Content-Length: 100\r\n\r\n{"puzz'),
            _exchange(port, b'GET /webhook/health HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n'),
        )
        check('Verbindung ohne Anfrage wird getrennt', silent == b'', repr(silent))
        check('unfertiger Body → 408 und Verbindungsende',
              slow is not None and slow.startswith(b'HTTP/1.1 408') and b'connection: close' in slow.lower(),
              repr(slow))
        check('normale Anfrage → 200', health is not None and health.startswith(b'HTTP/1.1 200'), repr(health))
    finally:
        await ws.stop(runner)


def main():
    # Laenger als .NETs Leerlauf-Grenze fuer gepoolte Verbindungen (60 s): RookHub schliesst zuerst.
    check('Leerlauf-Grenze zwischen 60 s und 5 min', 60 < getattr(ws, '_KEEPALIVE_TIMEOUT', 0) <= 300)
    check('Body-Grenze hoechstens 30 s', 0 < getattr(ws, '_BODY_TIMEOUT', 0) <= 30)
    ws._KEEPALIVE_TIMEOUT = 1
    ws._BODY_TIMEOUT = 1
    asyncio.run(_run())
    print()
    if _failures:
        print(f'FAILED: {len(_failures)} Checks')
        sys.exit(1)
    print('Alle Zeitgrenzen-Tests bestanden.')


if __name__ == '__main__':
    main()
