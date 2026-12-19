"""Yksikkötestit tekoälylle: käärmeheuristiikka, hakusyvyys ja expectimax.

Expectimaxin testeissä heuristiikka annetaan parametrina. Testit antavat
tilalle funktion, joka palauttaa jokaiselle laudalle saman luvun ALIVE
(biljoona). Hävitty peli saa arvon 0. Silloin expectimaxin arvo on
ALIVE kerrottuna todennäköisyydellä, että peli jatkuu vielä d siirtoa, kun
tekoäly pelaa parhaalla tavalla. Tämän voi laskea käsin pelin säännöistä,
ja suuri luku pitää tulokset tarkkoina kokonaislukuina, joten niitä voi
verrata assertEqual-metodilla.
"""

import unittest

from src.ai import (best_move, cache_key, chance_node, evaluate, max_node,
                    search_depth)
from src.game import empty_cells, max_tile, move, possible_moves

# Testiheuristiikan arvo: biljoona. Suuri luku pitää todennäköisyyksillä
# kerrotut tulokset kokonaislukuina (esim. 0,81 * ALIVE = 810 000 000 000).
ALIVE = 10 ** 12

# Täysi lauta, jossa ei voi tehdä yhtään siirtoa.
STUCK = [[2, 4, 2, 4], [4, 2, 4, 2], [2, 4, 2, 4], [4, 2, 4, 2]]


def alive(_board):
    """Testiheuristiikka: jokainen lauta, jolla peli jatkuu, on yhtä hyvä."""
    return ALIVE


def empty():
    """Tyhjä 4x4-lauta."""
    return [[0] * 4 for _ in range(4)]


def copy(board):
    """Kopio laudasta, jotta testit eivät muuta vakioita."""
    return [row[:] for row in board]


def survives(board, moves):
    """Pelin säännöistä: voiko peli jatkua vielä `moves` siirtoa jollain tavalla.

    `board` on lauta tekoälyn siirron jälkeen. Tämä ei käytä tekoälyn koodia,
    joten sillä voi tarkistaa tekoälyn valinnat.
    """
    if moves == 0:
        return True
    # Kokeillaan jokainen tapa, jolla uusi laatta voi ilmestyä.
    for r, c in empty_cells(board):
        for tile in (2, 4):
            spawned = copy(board)
            spawned[r][c] = tile
            # Jos jollain siirrolla peli jatkuu loppuun asti, peli voi jatkua.
            if any(survives(move(spawned, d)[0], moves - 1)
                   for d in possible_moves(spawned)):
                return True
    return False



def win(board):
    """Testiheuristiikka: vain lauta, jossa on 2048-laatta, on arvokas (voitto)."""
    return ALIVE if max_tile(board) >= 2048 else 0


def wins_next_move(board):
    """Pelin säännöistä: syntyykö 2048 seuraavalla siirrolla, tuli uusi laatta mihin tahansa.

    `board` on lauta tekoälyn siirron jälkeen. Tämä ei käytä tekoälyn koodia.
    """
    for r, c in empty_cells(board):
        for tile in (2, 4):
            spawned = copy(board)
            spawned[r][c] = tile
            # Jos edes yhdellä uudella laatalla voittavaa siirtoa ei ole,
            # voitto ei ole varma.
            if not any(max_tile(move(spawned, d)[0]) >= 2048
                       for d in possible_moves(spawned)):
                return False
    return True

class TestHeuristic(unittest.TestCase):
    """Käärmeheuristiikka: laatan arvo kerrotaan ruudun painolla 4^n.

    Kolme ruutua käärmeen alusta, käännöksestä ja lopusta riittävät
    osoittamaan, että painot ovat oikeissa ruuduissa.
    """

    def test_kaarmeen_alku_vasen_ylakulma(self):
        """Vasen yläkulma on käärmeen alku, ja sen paino on suurin, 4^15."""
        board = empty()
        board[0][0] = 2048
        self.assertEqual(evaluate(board), 2048 * 4 ** 15)

    def test_kaarme_kaantyy_toisella_rivilla(self):
        """Ensimmäisen rivin jälkeen käärme jatkuu toisen rivin oikeasta reunasta (4^11)."""
        board = empty()
        board[1][3] = 8
        self.assertEqual(evaluate(board), 8 * 4 ** 11)

    def test_kaarmeen_loppu_vasen_alakulma(self):
        """Vasen alakulma on käärmeen viimeinen ruutu, ja sen paino on pienin, 4^0 = 1."""
        board = empty()
        board[3][0] = 2
        self.assertEqual(evaluate(board), 2)


class TestSearchDepth(unittest.TestCase):
    """Hakusyvyys kasvaa, kun lauta täyttyy."""

    def test_rajat(self):
        """Syvyys vaihtuu täsmälleen rajoilla 6 ja 3 tyhjää ruutua."""
        # Avain on tyhjien ruutujen määrä ja arvo odotettu syvyys,
        # kun käyttäjä antaa syvyyden 2.
        for empty_count, expected in {16: 2, 6: 2, 5: 3, 3: 3, 2: 4, 1: 4}.items():
            board = copy(STUCK)
            for i in range(empty_count):
                board[i // 4][i % 4] = 0
            self.assertEqual(search_depth(board, 2), expected, f"{empty_count} tyhjää")


class TestCache(unittest.TestCase):
    """Hajautustaulu, johon jo lasketut tilanteet tallennetaan."""

    BOARD = [[2, 4, 0, 0], [0, 2, 0, 0], [0, 0, 0, 0], [0, 0, 0, 2]]

    def test_avain_erottaa_solmun_tyypin(self):
        """Sama lauta on eri avain max- ja chance-solmussa, mutta kopio samalla avaimella."""
        self.assertEqual(cache_key(self.BOARD, 2, True), cache_key(copy(self.BOARD), 2, True))
        self.assertNotEqual(cache_key(self.BOARD, 2, True), cache_key(self.BOARD, 2, False))

    def test_chance_node_kayttaa_tallennettua_arvoa(self):
        """Jos arvo on jo taulussa, chance-solmu palauttaa sen laskematta."""
        # 12345 ei voi olla oikea laskettu arvo, joten jos se palautuu,
        # arvo luettiin taulusta.
        cache = {cache_key(self.BOARD, 2, False): 12345}
        self.assertEqual(chance_node(copy(self.BOARD), 2, cache), 12345)

    def test_max_node_kayttaa_tallennettua_arvoa(self):
        """Jos arvo on jo taulussa, max-solmu palauttaa sen laskematta."""
        cache = {cache_key(self.BOARD, 2, True): 12345}
        self.assertEqual(max_node(copy(self.BOARD), 2, cache), 12345)


class TestExpectimax(unittest.TestCase):
    """Expectimaxin arvot laskettuna käsin, kun heuristiikka on `alive`."""

    # Hakupuu syvyydellä 2, tyhjä ruutu (2, 2):
    #
    #     4  64   2  64
    #    16   8  32  16
    #   128  64   .  128
    #    64  16   2   8
    #
    # Laatta 4 (0,1): yhtään siirtoa ei ole -> 0.
    # Laatta 2 (0,9): siirrot up ja down.
    #     up:   seuraavaksi laatta 2 lopettaa pelin, laatta 4 ei -> 0,1
    #     down: seuraavaksi laatta 2 ei lopeta peliä, laatta 4 lopettaa -> 0,9
    #     tekoäly valitsee paremman: 0,9
    # Arvo = (0,9 * 0,9 + 0,1 * 0) * ALIVE = 0,81 * ALIVE
    TREE = [[4, 64, 2, 64], [16, 8, 32, 16], [128, 64, 0, 128], [64, 16, 2, 8]]

    def test_syvyys_0_palauttaa_heuristiikan(self):
        """Haku päättyy tekoälyn siirtoon: syvyydellä 0 lauta arvioidaan sellaisenaan."""
        self.assertEqual(chance_node(copy(self.TREE), 0, {}, alive), ALIVE)

    def test_havitty_peli_on_nolla(self):
        """Kun siirtoja ei ole, peli on hävitty ja arvo on 0."""
        self.assertEqual(max_node(copy(STUCK), 1, {}, alive), 0)

    def test_laattojen_todennakoisyydet(self):
        """Ainoaan tyhjään ruutuun laatta 2 (0,9) lopettaa pelin ja laatta 4 (0,1) ei."""
        board = copy(STUCK)
        board[3][3] = 0
        self.assertEqual(chance_node(board, 1, {}, alive), ALIVE // 10)

    def test_keskiarvo_tyhjista_ruuduista(self):
        """Kahdesta tyhjästä ruudusta lasketaan keskiarvo eikä summaa.

        Peli jatkuu, tuli laatta kumpaan tahansa ruutuun, joten arvo on 1 * ALIVE.
        """
        board = copy(STUCK)
        board[3][2] = board[3][3] = 0
        self.assertEqual(chance_node(board, 1, {}, alive), ALIVE)

    def test_kasin_laskettu_puu_syvyydella_2(self):
        """Painotus ja parhaan siirron valinta syvyydellä 2: 0,81 * ALIVE."""
        self.assertEqual(chance_node(copy(self.TREE), 2, {}, alive), 81 * ALIVE // 100)

    def test_haku_kay_lapi_juuri_puun_lehdet(self):
        """Heuristiikkaa kutsutaan täsmälleen puun neljälle lehdelle eikä muille.

        Hävityissä haaroissa ja siirroissa, jotka eivät muuta lautaa, ei lasketa mitään.
        Haku ei myöskään muuta alkuperäistä lautaa.
        """
        leaves = [
            [[4, 64, 2, 64], [16, 8, 32, 16], [128, 64, 8, 128], [64, 16, 0, 8]],
            [[4, 64, 0, 64], [16, 8, 2, 16], [128, 64, 32, 128], [64, 16, 8, 8]],
            [[4, 64, 4, 64], [16, 8, 32, 16], [128, 64, 4, 128], [64, 16, 0, 8]],
            [[4, 64, 0, 64], [16, 8, 4, 16], [128, 64, 32, 128], [64, 16, 4, 8]],
        ]
        # record on heuristiikka, joka kirjaa muistiin jokaisen laudan,
        # jolle sitä kutsutaan.
        visited = []

        def record(board):
            visited.append(copy(board))
            return ALIVE

        board = copy(self.TREE)
        chance_node(board, 2, {}, record)
        self.assertEqual(sorted(visited), sorted(leaves))
        self.assertEqual(board, self.TREE)


class TestSyvyysNakeeAnsan(unittest.TestCase):
    """Syvempi haku välttää siirron, joka johtaa varmaan häviöön.

    Vastaa kurssin esimerkkiä "löytääkö shakkibotti matin laskentasyvyydellään".
    Matalampi haku valitsee siirron, jonka jälkeen peli loppuu varmasti, ja
    syvempi haku välttää sen. Varma häviö tarkistetaan pelin säännöistä.
    Laudat ovat realistisia: niissä on 128- ja 256-laattoja.
    """

    def test_syvyys_2_nakee_havion_yhden_siirron_paassa(self):
        """Siirron right jälkeen mikään uusi laatta ei jätä yhtään siirtoa."""
        board = [[4, 2, 4, 32], [32, 16, 128, 16], [16, 32, 4, 128], [128, 0, 32, 256]]
        # adaptive=False pitää syvyyden täsmälleen annettuna.
        self.assertEqual(best_move(board, 1, adaptive=False), "right")
        self.assertFalse(survives(move(board, "right")[0], 1))
        self.assertEqual(best_move(board, 2, adaptive=False), "down")
        self.assertTrue(survives(move(board, "down")[0], 1))

    def test_syvyys_3_nakee_havion_kahden_siirron_paassa(self):
        """Siirto up näyttää syvyydellä 2 hyvältä, mutta peli loppuu varmasti kahden siirron päästä."""
        board = [[64, 0, 16, 8], [32, 64, 128, 256], [8, 256, 64, 128], [16, 32, 128, 256]]
        self.assertEqual(best_move(board, 2, adaptive=False), "up")
        self.assertTrue(survives(move(board, "up")[0], 1))
        self.assertFalse(survives(move(board, "up")[0], 2))
        self.assertEqual(best_move(board, 3, adaptive=False), "right")
        self.assertTrue(survives(move(board, "right")[0], 2))



class TestSyvyysLoytaaVoiton(unittest.TestCase):
    """Syvempi haku löytää kahden siirron "voiton" eli 2048-laatan.

    Vastaa kurssin esimerkkiä "löytääkö shakkibotti matin kahdessa siirrossa".
    Heuristiikka `win` antaa arvon vain laudalle, jossa on 2048-laatta, joten
    tekoäly löytää voiton vain, jos haku ulottuu tarpeeksi syvälle.
    """

    #   1024  512  512    .
    #      8   16   32    .
    #     16   32    8    4
    #      8   16   32    8
    #
    # Yhdellä siirrolla 2048 ei synny. Siirto left tekee kaksi 1024-laattaa
    # vierekkäin, ja toinen siirto yhdistää ne, tuli uusi laatta mihin tahansa.
    # Siirto up rikkoo tilanteen, eikä sen jälkeen voi voittaa.
    BOARD = [[1024, 512, 512, 0], [8, 16, 32, 0], [16, 32, 8, 4], [8, 16, 32, 8]]

    def test_syvyys_2_loytaa_voiton_kahdessa_siirrossa(self):
        """Syvyys 1 ei näe voittoa, mutta syvyys 2 valitsee siirron, joka voittaa varmasti."""
        board = copy(self.BOARD)
        # Yksikään siirto ei tee 2048-laattaa heti.
        for direction in possible_moves(board):
            self.assertLess(max_tile(move(board, direction)[0]), 2048)
        # Syvyys 1 ei näe voittoa: kaikki siirrot ovat yhtä hyviä (0), joten
        # tekoäly valitsee ensimmäisen eli up, jonka jälkeen voitto ei onnistu.
        self.assertEqual(best_move(board, 1, adaptive=False, heuristic=win), "up")
        self.assertFalse(wins_next_move(move(board, "up")[0]))
        # Syvyys 2 näkee voiton ja valitsee siirron left.
        self.assertEqual(best_move(board, 2, adaptive=False, heuristic=win), "left")
        self.assertTrue(wins_next_move(move(board, "left")[0]))
        # Voitto on varma, joten arvo on täsmälleen ALIVE (todennäköisyys 1).
        self.assertEqual(chance_node(move(board, "left")[0], 1, {}, win), ALIVE)

class TestBestMove(unittest.TestCase):
    """Parhaan siirron valinta ja virheelliset syötteet."""

    def test_ei_siirtoa_kun_peli_on_ohi(self):
        """Kun siirtoja ei ole, tekoäly ei palauta siirtoa."""
        self.assertIsNone(best_move(copy(STUCK)))

    def test_siirtaa_ison_laatan_kulmaan(self):
        """Yksinäinen iso laatta siirretään käärmeen kulmaan eli vasemmalle."""
        board = empty()
        board[0][1] = 2048
        self.assertEqual(best_move(board, 1, adaptive=False), "left")

    def test_syvyys_nolla_ei_kelpaa(self):
        """Syvyys 0 aiheuttaisi loputtoman rekursion, joten se hylätään."""
        with self.assertRaises(ValueError):
            best_move(empty(), 0)


if __name__ == "__main__":
    unittest.main()
