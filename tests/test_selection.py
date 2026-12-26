"""
Unit-Tests fuer puzzle/selection.py.

Standalone-Script. Discord + chess werden gemockt bzw. mit echten PGNs getestet.

Ausfuehren: python tests/test_selection.py
"""

import sys
import os
import json
import tempfile
import shutil
import unittest.mock as _mock
from unittest.mock import MagicMock

# ---------------------------------------------------------------------------
# Pfad-Setup
# ---------------------------------------------------------------------------

parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, parent_dir)

# ---------------------------------------------------------------------------
# Discord-Mocking
# ---------------------------------------------------------------------------

for mod_name in (
    'discord', 'discord.ext', 'discord.ext.tasks', 'discord.ext.commands',
    'discord.ui', 'discord.app_commands',
    'PIL', 'PIL.Image', 'PIL.ImageDraw', 'PIL.ImageFont',
    'PIL.ImageChops', 'PIL.ImageOps',
    'svglib', 'svglib.svglib',
    'reportlab', 'reportlab.graphics', 'reportlab.graphics.renderPM',
    'requests',
    'dotenv',
):
    sys.modules.setdefault(mod_name, _mock.MagicMock())

sys.modules['dotenv'].load_dotenv = lambda: None

# ---------------------------------------------------------------------------
# Test-Runner
# ---------------------------------------------------------------------------

PASS = 'OK  '
FAIL = 'FAIL'
total = 0
failed = 0


def check(label, ok, detail=''):
    global total, failed
    total += 1
    if ok:
        print(f'  {PASS} {label}')
    else:
        failed += 1
        msg = f'  {FAIL} {label}'
        if detail:
            msg += f'  ({detail})'
        print(msg)


# ---------------------------------------------------------------------------
# Imports (NACH Mocking)
# ---------------------------------------------------------------------------

import core.paths
import puzzle.state as state_mod
import puzzle.selection as sel_mod
from core.json_store import _locks

# ---------------------------------------------------------------------------
# Synthetische PGN-Dateien
# ---------------------------------------------------------------------------

# Minimales PGN mit [%tqu]-Annotation (3 Runden)
_PGN_A = """\
[Event "Test A"]
[Round "1.1"]
[FEN "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1"]

1... e5 {[%tqu "En","","","e7e5","",10]} *

[Event "Test A"]
[Round "1.2"]
[FEN "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1"]

1... d5 {[%tqu "En","","","d7d5","",10]} *

[Event "Test A"]
[Round "2.1"]
[FEN "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1"]

1... c5 {[%tqu "En","","","c7c5","",10]} *
"""

# 2 Runden, random:false, blind:true
_PGN_B = """\
[Event "Test B"]
[Round "1.1"]
[FEN "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1"]

1... Nf6 {[%tqu "En","","","g8f6","",10]} *

[Event "Test B"]
[Round "1.2"]
[FEN "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1"]

1... Nc6 {[%tqu "En","","","b8c6","",10]} *
"""

_BOOKS_JSON = {
    'test_a.pgn': {'difficulty': 1, 'random': True, 'blind': False},
    'test_b.pgn': {'difficulty': 2, 'random': False, 'blind': True},
}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

_tmpdir = None
_orig_config_dir = None
_orig_books_dir = None


def setup():
    global _tmpdir, _orig_config_dir, _orig_books_dir
    _tmpdir = tempfile.mkdtemp(prefix='schach_test_sel_')
    _orig_config_dir = core.paths.CONFIG_DIR
    _orig_books_dir = state_mod.BOOKS_DIR
    core.paths.CONFIG_DIR = _tmpdir

    # Books-Dir im tmpdir
    books_dir = os.path.join(_tmpdir, 'books')
    os.makedirs(books_dir)
    state_mod.BOOKS_DIR = books_dir
    sel_mod.BOOKS_DIR = books_dir

    # PGN-Dateien schreiben
    with open(os.path.join(books_dir, 'test_a.pgn'), 'w', encoding='utf-8') as f:
        f.write(_PGN_A)
    with open(os.path.join(books_dir, 'test_b.pgn'), 'w', encoding='utf-8') as f:
        f.write(_PGN_B)
    with open(os.path.join(books_dir, 'books.json'), 'w', encoding='utf-8') as f:
        json.dump(_BOOKS_JSON, f)

    # File-Pfade patchen
    state_mod.IGNORE_FILE = os.path.join(_tmpdir, 'puzzle_ignore.json')
    state_mod.CHAPTER_IGNORE_FILE = os.path.join(_tmpdir, 'chapter_ignore.json')
    state_mod.PUZZLE_STATE_FILE = os.path.join(_tmpdir, 'puzzle_state.json')
    # Caches leeren
    sel_mod._lines_cache = None
    sel_mod._lines_cache_fp = None
    state_mod._ignore_cache = None
    state_mod._chapter_ignore_cache = None
    state_mod._books_config_cache = None
    _locks.clear()


def teardown():
    global _tmpdir, _orig_config_dir, _orig_books_dir
    if _orig_config_dir is not None:
        core.paths.CONFIG_DIR = _orig_config_dir
        _orig_config_dir = None
    if _orig_books_dir is not None:
        state_mod.BOOKS_DIR = _orig_books_dir
        sel_mod.BOOKS_DIR = _orig_books_dir
        _orig_books_dir = None
    if _tmpdir:
        shutil.rmtree(_tmpdir, ignore_errors=True)
        _tmpdir = None
    sel_mod._lines_cache = None
    sel_mod._lines_cache_fp = None
    _locks.clear()


# ===================================================================
# TESTS
# ===================================================================


def test_list_pgn_files():
    """Tests fuer _list_pgn_files."""
    print('[_list_pgn_files]')
    setup()
    try:
        files = sel_mod._list_pgn_files()
        check('sortierte Liste', files == ['test_a.pgn', 'test_b.pgn'])

        # books.json nicht enthalten
        check('kein books.json', 'books.json' not in files)

        # Leerer Ordner
        empty_dir = os.path.join(_tmpdir, 'empty')
        os.makedirs(empty_dir)
        old = sel_mod.BOOKS_DIR
        sel_mod.BOOKS_DIR = empty_dir
        check('leerer Ordner: leer', sel_mod._list_pgn_files() == [])
        sel_mod.BOOKS_DIR = old
    finally:
        teardown()


def test_load_all_lines():
    """Tests fuer load_all_lines."""
    print('[load_all_lines]')
    setup()
    try:
        lines = sel_mod.load_all_lines()

        # 5 Linien total (3 aus test_a + 2 aus test_b)
        check('5 Linien geladen', len(lines) == 5, f'got {len(lines)}')

        # Korrekte Tupel
        lid, game = lines[0]
        check('Tupel: line_id ist str', isinstance(lid, str))

        # line_id-Format: "filename:round"
        check('line_id-Format', ':' in lid and lid.startswith('test_'))

        # Alle haben line_ids
        all_ids = [lid for lid, _ in lines]
        check('alle IDs vorhanden', len(all_ids) == 5)
    finally:
        teardown()


def test_fingerprint_and_cache():
    """Tests fuer _books_fingerprint und Cache."""
    print('[fingerprint_and_cache]')
    setup()
    try:
        fp1 = sel_mod._books_fingerprint()

        # Fingerprint ist Tupel
        check('Fingerprint ist Tupel', isinstance(fp1, tuple))

        # VERSION enthalten
        version_items = [item for item in fp1 if item[0] == '__version__']
        check('VERSION enthalten', len(version_items) == 1)

        # Cache-Hit: zweiter Aufruf nutzt Cache
        lines1 = sel_mod.load_all_lines()
        lines2 = sel_mod.load_all_lines()
        check('Cache-Hit: gleiche Referenz', lines1 is lines2)

        # clear_lines_cache
        sel_mod.clear_lines_cache()
        check('clear_lines_cache: cache=None', sel_mod._lines_cache is None)
    finally:
        teardown()


def test_disk_cache():
    """Tests fuer den Pickle-Disk-Cache: Neustart parst nicht neu."""
    print('[disk_cache]')
    setup()
    try:
        lines1 = sel_mod.load_all_lines()
        cache_file = sel_mod._lines_cache_file()
        check('Pickle-Cache geschrieben', os.path.exists(cache_file))

        # Simulierter Neustart: In-Memory-Cache weg, Disk-Cache bleibt.
        sel_mod._lines_cache = None
        sel_mod._lines_cache_fp = None

        def _boom():
            raise AssertionError('Re-Parse trotz gueltigem Disk-Cache!')
        orig_parse = sel_mod._parse_all_lines
        sel_mod._parse_all_lines = _boom
        try:
            lines2 = sel_mod.load_all_lines()
        finally:
            sel_mod._parse_all_lines = orig_parse
        check('Neustart: aus Pickle geladen (kein Re-Parse)', len(lines2) == len(lines1))
        check('Pickle-Roundtrip: line_ids gleich',
              [l for l, _ in lines2] == [l for l, _ in lines1])
        # Games sind nach Unpickle benutzbar
        _, g = lines2[0]
        check('Pickle-Roundtrip: Game benutzbar', g.board() is not None)

        # Geaenderte PGN → Fingerprint aendert sich → Disk-Cache ungueltig → Re-Parse
        sel_mod._lines_cache = None
        sel_mod._lines_cache_fp = None
        with open(os.path.join(sel_mod.BOOKS_DIR, 'test_a.pgn'), 'a', encoding='utf-8') as f:
            f.write('\n')
        parse_calls = []
        def _counting_parse():
            parse_calls.append(1)
            return orig_parse()
        sel_mod._parse_all_lines = _counting_parse
        try:
            sel_mod.load_all_lines()
        finally:
            sel_mod._parse_all_lines = orig_parse
        check('geaenderte PGN → Re-Parse', len(parse_calls) == 1)

        # clear_lines_cache (/reindex) loescht auch den Disk-Cache
        sel_mod.clear_lines_cache()
        check('clear_lines_cache loescht Disk-Cache', not os.path.exists(cache_file))
    finally:
        teardown()


def test_chapter_helpers():
    """Tests fuer _find_chapter_prefix und _list_chapters."""
    print('[chapter_helpers]')
    setup()
    try:
        # _list_chapters
        chapters = sel_mod._list_chapters('test_a.pgn')
        check('_list_chapters: 2 Kapitel', len(chapters) == 2,
              f'got {len(chapters)}: {chapters}')
        check('_list_chapters: Kapitel 1 hat 2 Linien',
              chapters.get('1') == 2 or chapters.get('1.') == 2,
              f'chapters={chapters}')

        # _find_chapter_prefix
        prefix = sel_mod._find_chapter_prefix('test_a.pgn', 1)
        check('_find_chapter_prefix: gefunden', prefix == '1')

        # _find_chapter_prefix: nicht-existentes Kapitel
        prefix = sel_mod._find_chapter_prefix('test_a.pgn', 99)
        check('_find_chapter_prefix: nicht gefunden', prefix is None)

        # Nicht-existentes Buch
        chapters = sel_mod._list_chapters('nonexistent.pgn')
        check('nicht-existentes Buch: leer', len(chapters) == 0)
    finally:
        teardown()


def test_get_random_books():
    """Tests fuer get_random_books."""
    print('[get_random_books]')
    setup()
    try:
        result = sel_mod.get_random_books()
        check('nur random:true', 'test_a.pgn' in result)
        check('test_b nicht enthalten', 'test_b.pgn' not in result)
    finally:
        teardown()


def test_get_blind_books():
    """Tests fuer get_blind_books."""
    print('[get_blind_books]')
    setup()
    try:
        result = sel_mod.get_blind_books()
        check('nur blind:true', 'test_b.pgn' in result)
        check('test_a nicht enthalten', 'test_a.pgn' not in result)
    finally:
        teardown()


def test_find_line_by_id():
    """Tests fuer find_line_by_id."""
    print('[find_line_by_id]')
    setup()
    try:
        # Exakt-Match
        result = sel_mod.find_line_by_id('test_a.pgn:1.1')
        check('Exakt-Match', result is not None and result[0] == 'test_a.pgn:1.1')

        # Suffix-Match mit ':'
        result = sel_mod.find_line_by_id('1.1')
        check('Suffix-Match', result is not None and result[0].endswith(':1.1'))

        # Nicht gefunden
        result = sel_mod.find_line_by_id('nonexistent:99.99')
        check('nicht gefunden', result is None)

        # 'id:'-Prefix
        result = sel_mod.find_line_by_id('id:test_a.pgn:1.1')
        check('id:-Prefix', result is not None and result[0] == 'test_a.pgn:1.1')

        # Laenge >200
        result = sel_mod.find_line_by_id('x' * 201)
        check('Laenge >200: None', result is None)
    finally:
        teardown()


def test_pick_sequential_lines():
    """Tests fuer pick_sequential_lines."""
    print('[pick_sequential_lines]')
    setup()
    try:
        # Korrekte Anzahl
        result = sel_mod.pick_sequential_lines('test_a.pgn', 0, 2)
        check('korrekte Anzahl', len(result) == 2, f'got {len(result)}')

        # Ignorierte uebersprungen
        state_mod.ignore_puzzle('test_a.pgn:1.1')
        state_mod._ignore_cache = None
        result = sel_mod.pick_sequential_lines('test_a.pgn', 0, 10)
        ids = [lid for lid, _ in result]
        check('ignorierte uebersprungen', 'test_a.pgn:1.1' not in ids)

        # book_training_lines = gemeinsame Basis fuer Auswahl UND Fortschritts-
        # anzeige: der Total-Wert muss dieselbe (gefilterte) Basis nutzen wie
        # der Positions-Index, sonst zeigt der Footer "5/100" fuer Position 5
        # von 80 und Ignorieren mitten im Training verschiebt die Indizes.
        book_lines = sel_mod.book_training_lines('test_a.pgn')
        check('book_training_lines: gefilterte Anzahl (3-1 ignoriert = 2)',
              len(book_lines) == 2, f'got {len(book_lines)}')
        check('book_training_lines == pick_sequential-Basis',
              [lid for lid, _ in book_lines] == ids)
    finally:
        teardown()


def test_pick_random_lines_atomic_mark():
    """pick_random_lines markiert gewaehlte Linien als posted und waehlt nicht doppelt."""
    print('[pick_random_lines]')
    setup()
    try:
        picked = []
        for _ in range(3):  # test_a.pgn hat 3 Linien
            res = sel_mod.pick_random_lines(1, 'test_a.pgn')
            check('genau 1 Linie gewaehlt', len(res) == 1)
            if res:
                picked.append(res[0][0])
        check('3 verschiedene Linien (keine Doppel-Auswahl)', len(set(picked)) == 3)
        posted = set(state_mod.load_puzzle_state().get('posted', []))
        check('alle gewaehlten Linien als posted markiert', all(p in posted for p in picked))
        # Pool erschoepft -> Reset -> wieder waehlbar
        res4 = sel_mod.pick_random_lines(1, 'test_a.pgn')
        check('nach Erschoepfung wieder Auswahl', len(res4) == 1)
    finally:
        teardown()


def test_is_broken_position():
    """Kaputte Startstellungen fliegen raus, nur unerreichbare (aber spielbare) bleiben."""
    print('[is_broken_position]')
    import chess
    broken = sel_mod._is_broken_position
    for fen, name in (
        (chess.STARTING_FEN, 'Grundstellung'),
        # zwei Springer geben Schach: unerreichbar, als Aufgabe spielbar
        ('4k3/8/3N1N2/8/8/8/8/4K3 b - - 0 1', 'unmoegliches Doppelschach'),
        ('4k3/4p3/8/8/8/8/PPPPPPPP/QQQ1KQQQ w - - 0 1', 'zu viel Material'),
    ):
        check(f'{name} bleibt im Pool', not broken(chess.Board(fen)), fen)
    for fen, name in (
        ('8/8/8/8/8/8/8/4K3 w - - 0 1', 'ein Koenig fehlt'),
        ('4k3/8/8/8/8/8/8/3KK3 w - - 0 1', 'zwei weisse Koenige'),
        ('8/8/8/8/8/8/8/8 w - - 0 1', 'leeres Brett'),
        ('P3k3/8/8/8/8/8/8/4K3 w - - 0 1', 'Bauer auf der Grundreihe'),
        ('4k3/8/8/8/8/8/4R3/4K3 w - - 0 1', 'Gegner steht im Schach'),
        ('4k3/8/3N1N2/8/8/8/4R3/4K3 b - - 0 1', 'drei Schachgeber'),
    ):
        check(f'{name} fliegt raus', broken(chess.Board(fen)), fen)


def test_comments_and_variations():
    """Kommentare und Hauptlinie ueberstehen Parser und Export (chess 2: Kommentarlisten)."""
    print('[Kommentare + Varianten]')
    import io
    import chess.pgn
    from puzzle import lichess, processing as proc

    def parse(text):
        return chess.pgn.read_game(io.StringIO(text))

    game = parse('1. e4 {a} {b} e5 *')
    check('zwei Kommentare stehen in einer Klammer',
          proc._solution_pgn(game) == '1. e4 { a b } 1... e5 *', proc._solution_pgn(game))
    check('ebenso im Lichess-Export',
          '1. e4 { a b } 1... e5' in lichess._export_pgn_for_lichess(game))

    # Training-Marke im zweiten Kommentar; danach Kommentar + Variante mit Startkommentar
    game = parse('1. e4 {x} {[%tqu "En","","","","e7e5","",10] Los} e5 {gut} '
                 '({oder} 1... c5 {auch}) 2. Nf3 *')
    trimmed = proc._trim_to_training_position(game)
    check('Trainingsstellung nach 1. e4', trimmed.board().fen().split()[1] == 'b')
    sol = proc._solution_pgn(trimmed)
    check('Loesung mit allen Kommentaren',
          ' '.join(sol.split()) == '{ x Los } 1... e5 { gut } ( { oder } 1... c5 { auch } ) 2. Nf3 *', sol)

    # Unspielbarer Zug in einer Variante darf die Hauptlinie nicht abschneiden
    game = parse('1. e4 e5 ({falsch} 1... Qh4 {weg}) 2. Nf3 Nc6 *')
    check('Hauptlinie nach fehlerhafter Variante vollstaendig',
          [m.uci() for m in game.mainline_moves()] == ['e2e4', 'e7e5', 'g1f3', 'b8c6'])


# ===================================================================
# MAIN
# ===================================================================

if __name__ == '__main__':
    print('=== test_selection.py ===\n')
    test_list_pgn_files()
    test_load_all_lines()
    test_fingerprint_and_cache()
    test_disk_cache()
    test_chapter_helpers()
    test_get_random_books()
    test_get_blind_books()
    test_find_line_by_id()
    test_pick_sequential_lines()
    test_pick_random_lines_atomic_mark()
    test_is_broken_position()
    test_comments_and_variations()
    print(f'\n--- {total} checks, {failed} failed ---')
    sys.exit(1 if failed else 0)
