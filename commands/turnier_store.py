"""turnier.json – einziger Besitzer der Turnier-/Rallye-Datei (lesen, schreiben, sperren).

Alle Termine liegen in EINER Datei mit Tags (``schachrallye`` = Rallye-Termin mit Reminder +
Subscribern), dazu ``subscribers`` (Tag → User-IDs), ``reviewers`` und ``next_id``. Abgelehnte
Termine bleiben mit ``rejected: true`` stehen, bis das Aufraeumen sie mit den alten Terminen
entfernt; Leser nehmen deshalb ``termine.active_events`` statt ``data['events']``.
``announce_failed`` steht an freigegebenen Terminen, deren Ankuendigung nicht rausging. Andere
Module fassen ``TURNIER_FILE`` nicht an, sondern lesen/aendern ueber ``read``/``update``
(``core.json_store``: Lock je Datei, atomares Ersetzen).
"""

import logging
import os
from datetime import date, timedelta

from commands import termine
from core.json_store import atomic_read, atomic_update
from core.paths import CONFIG_DIR

log = logging.getLogger('schach-bot')

TURNIER_FILE = os.path.join(CONFIG_DIR, 'turnier.json')
_PRUNE_DAYS = 90  # Alte Events nach N Tagen entfernen


def _fresh_default():
    """Frisches Default-Dict (Deep Copy) — vermeidet Shared-State durch shallow copy."""
    return {"events": [], "subscribers": {}, "reviewers": [], "next_id": 1}


def read() -> dict:
    """Inhalt von turnier.json (fehlend/kaputt → ``{}``)."""
    return atomic_read(TURNIER_FILE, default=dict)


def update(fn, default=None):
    """``fn(data) -> data`` unter dem Datei-Lock anwenden und atomar zurueckschreiben."""
    return atomic_update(TURNIER_FILE, fn, default=default)


def reject(event_id: int) -> bool:
    """Termin als abgelehnt vermerken; False, wenn es ihn nicht (mehr) gibt oder er es schon ist."""
    found = [False]

    def _reject(data):
        if not isinstance(data, dict) or 'events' not in data:
            return _fresh_default()
        for e in termine.active_events(data):
            if e['id'] == event_id:
                e['approved'] = False
                e['rejected'] = True
                found[0] = True
        return data

    update(_reject)
    return found[0]


def mark_announce_failed(event_id: int):
    """Vermerken, dass der Termin freigegeben, aber nicht angekuendigt ist (die naechste Freigabe holt es nach)."""
    def _mark(data):
        for e in termine.active_events(data):
            if e['id'] == event_id:
                e['announce_failed'] = True
        return data

    update(_mark)


def is_outdated(datum: str) -> bool:
    """Liegt ``datum`` (JJJJ-MM-TT) laenger als _PRUNE_DAYS zurueck oder ist es unlesbar?"""
    return (termine._parse_stored(datum) or date.min) < date.today() - timedelta(days=_PRUNE_DAYS)


def _prune_old_events():
    """Entfernt Events die aelter als _PRUNE_DAYS Tage sind (auch abgelehnte)."""
    pruned = [0]

    def _prune(data):
        before = len(data.get('events', []))
        data['events'] = [
            e for e in data.get('events', []) if not is_outdated(e.get('datum', ''))
        ]
        pruned[0] = before - len(data['events'])
        return data

    update(_prune, default=_fresh_default)
    if pruned[0]:
        log.info('Turnier-Prune: %d alte Events entfernt (> %d Tage).', pruned[0], _PRUNE_DAYS)
