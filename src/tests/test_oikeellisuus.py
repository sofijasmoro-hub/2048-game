"""Oikeellisuustestit realistisilla syötteillä.

Yksikkötestit test_ai.py:ssä ja test_game.py:ssä käyttävät pieniä, käsin
luettavia lautoja. Tämän tiedoston testit käyttävät oikeasta pelistä
otettuja lautoja ja tarkistavat ominaisuuksia, joiden pitää päteä jokaisella
siirrolla koko pelin ajan.
"""

import random
import unittest

from src.ai import best_move, chance_node, search_depth
from src.game import (DIRECTIONS, add_random_tile, empty_cells, is_game_over,
                      move, new_board, possible_moves)
from src.tests.test_ai import STUCK, reference_expectimax


def board_sum(board):
    """Laattojen arvojen summa."""
    return sum(sum(row) for row in board)


def tile_count(board):
    """Laattojen määrä laudalla."""
    return sum(1 for row in board for x in row if x)


def reference_move(board, direction):
    """Toinen, erilainen toteutus siirrolle vertailua varten.

    Laatat siirretään yksi kerrallaan ruutu ruudulta, ja jokaiselle
    ruudulle pidetään kirjaa, onko siihen jo yhdistetty laatta tämän siirron
    aikana. Toteutus ei käytä game.py:n funktioita.
    """
    dr, dc = {"up": (-1, 0), "down": (1, 0), "left": (0, -1), "right": (0, 1)}[direction]
    grid = [row[:] for row in board]
    merged = [[False] * 4 for _ in range(4)]
    score = 0
    rows = range(4) if dr <= 0 else range(3, -1, -1)
    cols = range(4) if dc <= 0 else range(3, -1, -1)
    for r in rows:
        for c in cols:
            if grid[r][c] == 0:
                continue
            row, col = r, c
            while 0 <= row + dr < 4 and 0 <= col + dc < 4:
                nxt_r, nxt_c = row + dr, col + dc
                if grid[nxt_r][nxt_c] == 0:
                    grid[nxt_r][nxt_c], grid[row][col] = grid[row][col], 0
                    row, col = nxt_r, nxt_c
                elif (grid[nxt_r][nxt_c] == grid[row][col]
                      and not merged[nxt_r][nxt_c]):
                    grid[nxt_r][nxt_c] *= 2
                    score += grid[nxt_r][nxt_c]
                    merged[nxt_r][nxt_c] = True
                    grid[row][col] = 0
                    break
                else:
                    break
    return grid, score


def play_and_collect(seed, depth=1, max_moves=None):
    """Pelaa pelin tekoälyllä ja palauttaa listan laudoista ennen jokaista siirtoa."""
    random.seed(seed)
    board = new_board()
    boards = []
    while max_moves is None or len(boards) < max_moves:
        direction = best_move(board, depth)
        if direction is None:
            break
        boards.append([row[:] for row in board])
        board, _, _ = move(board, direction)
        add_random_tile(board)
    return boards


def midgame_boards():
    """Valitsee oikean pelin loppupuolelta lautoja, joissa on 4-8 tyhjää ruutua."""
    boards = play_and_collect(seed=7, depth=1, max_moves=600)
    chosen = [b for b in boards[200:] if 4 <= len(empty_cells(b)) <= 8]
    return chosen[::60][:6]


class TestPelinInvariantit(unittest.TestCase):
    """Koko pelin ajan pitää päteä samat säännöt.

    Pelataan 400 siirtoa tekoälyllä ja tarkistetaan jokaisen siirron kohdalla:
    - tekoälyn valitsema siirto on laillinen (muuttaa lautaa),
    - kaikkien neljän suunnan lauta ja pisteet ovat täsmälleen samat kuin
      erilaisella vertailutoteutuksella (reference_move),
    - siirto ei muuta laattojen summaa (yhdistäminen säilyttää summan),
    - uusi laatta on 2 tai 4 ja laattoja tulee täsmälleen yksi lisää.
    """

    def test_saannot_patevat_jokaisella_siirrolla(self):
        random.seed(3)
        board = new_board()
        for _ in range(400):
            direction = best_move(board, 1)
            if direction is None:
                self.assertTrue(is_game_over(board))
                break
            self.assertIn(direction, possible_moves(board))

            for d in DIRECTIONS:
                expected_board, expected_score = reference_move(board, d)
                result_board, result_score, _ = move(board, d)
                self.assertEqual(result_board, expected_board)
                self.assertEqual(result_score, expected_score)

            before_sum = board_sum(board)
            new, _, changed = move(board, direction)
            self.assertTrue(changed)
            self.assertEqual(board_sum(new), before_sum)

            after_move_sum = board_sum(new)
            after_move_count = tile_count(new)
            add_random_tile(new)
            self.assertIn(board_sum(new) - after_move_sum, (2, 4))
            self.assertEqual(tile_count(new), after_move_count + 1)
            board = new


class TestLaillisetSiirrot(unittest.TestCase):
    """Tekoäly palauttaa aina laillisen siirron, jos sellainen on olemassa."""

    def test_siirto_on_laillinen_oikean_pelin_laudoilla(self):
        for board in play_and_collect(seed=11, depth=1, max_moves=300):
            self.assertIn(best_move(board, 1), possible_moves(board))

    def test_none_vain_kun_peli_on_ohi(self):
        self.assertIsNone(best_move(STUCK, 2))
        board = [row[:] for row in STUCK]
        board[0][0] = 4  # nyt kaksi 4-laattaa on vierekkäin, joten siirtoja on
        self.assertIsNotNone(best_move(board, 2))


class TestRealistisetLaudat(unittest.TestCase):
    """Expectimax oikean pelin laudoilla, joissa on isoja laattoja.

    Optimoitua hakua (välimuisti, laudan muokkaus paikallaan) verrataan
    vertailutoteutukseen, joka laskee saman asian suoraan määritelmän mukaan.
    """

    @classmethod
    def setUpClass(cls):
        cls.boards = midgame_boards()

    def test_laudat_ovat_realistisia(self):
        self.assertGreaterEqual(len(self.boards), 3)
        for board in self.boards:
            self.assertGreaterEqual(max(max(row) for row in board), 256)

    def test_arvo_sama_kuin_vertailutoteutuksella(self):
        # Syvyys 2 tekoälyn siirron jälkeen eli yhteensä kolme siirtoa.
        for board in self.boards:
            for direction in DIRECTIONS:
                new, _, changed = move(board, direction)
                if changed:
                    self.assertAlmostEqual(
                        chance_node([row[:] for row in new], 2, {}),
                        reference_expectimax(new, 2))

    def test_paras_siirto_sama_kuin_vertailutoteutuksella(self):
        # Syvyydellä 2 (kaksi tekoälyn siirtoa) valitaan sama siirto kuin
        # vertailutoteutuksen arvojen perusteella.
        for board in self.boards[:3]:
            values = {}
            for direction in DIRECTIONS:
                new, _, changed = move(board, direction)
                if changed:
                    values[direction] = reference_expectimax(new, 1)
            expected = max(values, key=values.get)
            self.assertEqual(best_move(board, 2, adaptive=False), expected)


class TestVertailuSiirto(unittest.TestCase):
    """Vertailutoteutus itse antaa oikeat tulokset käsin lasketuissa tapauksissa."""

    def test_kasin_lasketut_rivit(self):
        cases = [
            ([[2, 2, 2, 2]] + [[0] * 4] * 3, [4, 4, 0, 0], 8),
            ([[4, 4, 8, 0]] + [[0] * 4] * 3, [8, 8, 0, 0], 8),
            ([[2, 2, 2, 0]] + [[0] * 4] * 3, [4, 2, 0, 0], 4),
            ([[0, 2, 0, 2]] + [[0] * 4] * 3, [4, 0, 0, 0], 4),
        ]
        for board, first_row, score in cases:
            result, result_score = reference_move(board, "left")
            self.assertEqual(result[0], first_row)
            self.assertEqual(result_score, score)


class TestSatunnaisuus(unittest.TestCase):
    """Uusi laatta arvotaan oikein todennäköisyyksin ja kaikkiin ruutuihin."""

    def test_nelosen_osuus_on_noin_kymmenen_prosenttia(self):
        random.seed(1)
        fours = 0
        for _ in range(10000):
            board = [[0] * 4 for _ in range(4)]
            add_random_tile(board)
            fours += sum(row.count(4) for row in board)
        self.assertTrue(800 < fours < 1200)

    def test_laatta_voi_tulla_mihin_tahansa_tyhjaan_ruutuun(self):
        random.seed(2)
        seen = set()
        for _ in range(1000):
            board = [[0] * 4 for _ in range(4)]
            add_random_tile(board)
            seen.update((r, c) for r in range(4) for c in range(4) if board[r][c])
        self.assertEqual(len(seen), 16)


class TestHakusyvyydenRajat(unittest.TestCase):
    """Hakusyvyys vaihtuu täsmälleen rajoilla 6 ja 3 tyhjää ruutua."""

    def board_with_empty(self, count):
        board = [row[:] for row in STUCK]
        for i in range(count):
            board[i // 4][i % 4] = 0
        return board

    def test_rajat(self):
        expected = {16: 2, 6: 2, 5: 3, 3: 3, 2: 4, 1: 4}
        for empty, depth in expected.items():
            self.assertEqual(search_depth(self.board_with_empty(empty), 2), depth,
                             f"{empty} tyhjää ruutua")


if __name__ == "__main__":
    unittest.main()
