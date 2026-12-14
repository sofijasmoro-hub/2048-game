"""2048-pelin tekoäly: expectimax-haku ja käärmeheuristiikka.

Tämä on harjoitustyön ydin.
"""

from src.game import DIRECTIONS, SIZE, empty_cells, move

# Käärmeheuristiikan järjestys: suurin paino vasemmassa yläkulmassa,
# ja painot pienenevät mutkitellen rivi riviltä kuin käärme.
SNAKE_ORDER = [
    [15, 14, 13, 12],
    [8, 9, 10, 11],
    [7, 6, 5, 4],
    [0, 1, 2, 3],
]

# Jokaisen ruudun paino on 4^järjestysnumero. Painot ovat jyrkkiä, jotta
# yksi iso laatta oikeassa paikassa on arvokkaampi kuin monta pientä.
SNAKE_WEIGHTS = [[4 ** n for n in row] for row in SNAKE_ORDER]

# Uuden laatan arvot ja niiden todennäköisyydet.
TILE_PROBABILITIES = ((2, 0.9), (4, 0.1))


def evaluate(board):
    """Käärmeheuristiikka: mitä suurempi arvo, sitä parempi lauta.

    Jokainen laatta kerrotaan oman ruutunsa painolla ja tulot lasketaan
    yhteen. Tekoäly pyrkii siis pitämään suurimman laatan kulmassa ja
    muut laatat suuruusjärjestyksessä käärmeen muotoisella reitillä.
    """
    return sum(board[r][c] * SNAKE_WEIGHTS[r][c]
               for r in range(SIZE) for c in range(SIZE))


def cache_key(board, depth, is_max_node):
    """Hajautustaulun avain: lauta, syvyys ja solmun tyyppi.

    Lista ei kelpaa dictin avaimeksi, joten lauta muutetaan tupleksi.
    Solmun tyyppi (True = max-solmu, False = chance-solmu) on mukana, koska
    sama lauta samalla syvyydellä tarkoittaa eri asiaa ennen tekoälyn siirtoa
    (max-solmu) ja tekoälyn siirron jälkeen (chance-solmu).
    """
    return (tuple(tuple(row) for row in board), depth, is_max_node)


def search_depth(board, base_depth):
    """Valitsee hakusyvyyden sen mukaan, kuinka täynnä lauta on.

    Kun tyhjiä ruutuja on vähän, satunnaisia vaihtoehtoja on vähän ja
    haku on nopea, joten voidaan laskea syvemmälle.

    Args:
        board: pelilauta.
        base_depth: käyttäjän antama syvyys, jota käytetään pelin alussa.
    """
    empty = len(empty_cells(board))
    if empty >= 6:
        return base_depth
    if empty >= 3:
        return base_depth + 1
    return base_depth + 2


def next_boards(board):
    """Palauttaa parit (suunta, uusi lauta) kaikista siirroista, jotka muuttavat lautaa."""
    boards = []
    for direction in DIRECTIONS:
        new_board, _, changed = move(board, direction)
        if changed:
            boards.append((direction, new_board))
    return boards


def max_node(board, depth, cache, heuristic=evaluate):
    """Tekoälyn vuoro: paras arvo kaikista mahdollisista siirroista.

    Args:
        board: pelilauta.
        depth: montako tekoälyn siirtoa vielä lasketaan (vähintään 1).
        cache: hajautustaulu jo lasketuille tilanteille.
        heuristic: funktio, joka antaa laudalle arvon. Testeissä tilalle
            voi antaa yksinkertaisemman funktion.

    Returns:
        Parhaan siirron arvo, tai 0 jos siirtoja ei ole (peli hävitty).
    """
    key = cache_key(board, depth, True)
    if key not in cache:
        # Lasketaan jokaisen mahdollisen siirron arvo. Siirron jälkeen on
        # satunnaisen laatan vuoro, joten kutsutaan chance_node-funktiota.
        values = [chance_node(new_board, depth - 1, cache, heuristic)
                  for _, new_board in next_boards(board)]
        # Tekoäly valitsee parhaan siirron. Jos siirtoja ei ole, peli on
        # hävitty, ja default=0 antaa arvon 0.
        cache[key] = max(values, default=0)
    return cache[key]


def chance_node(board, depth, cache, heuristic=evaluate):
    """Satunnaisen laatan vuoro: odotusarvo kaikista mahdollisista laatoista.

    Jokainen tyhjä ruutu on yhtä todennäköinen, ja laatta on 2 tai 4.
    Haku päättyy aina tekoälyn siirtoon: jos syvyys on 0, lauta arvioidaan
    heti siirron jälkeen ennen uuden laatan lisäämistä.

    Args:
        board: pelilauta tekoälyn siirron jälkeen. Siinä on aina vähintään
            yksi tyhjä ruutu, koska lautaa muuttava siirto vapauttaa ruudun.
        depth: montako tekoälyn siirtoa vielä lasketaan.
        cache: hajautustaulu jo lasketuille tilanteille.
        heuristic: funktio, joka antaa laudalle arvon.

    Returns:
        Laudan odotusarvo.
    """
    # Kun syvyys on käytetty, haku pysähtyy ja lauta arvioidaan.
    if depth == 0:
        return heuristic(board)

    key = cache_key(board, depth, False)
    if key not in cache:
        cells = empty_cells(board)
        total = 0
        for r, c in cells:
            for tile, probability in TILE_PROBABILITIES:
                # Tehdään kopio, jotta alkuperäinen lauta ei muutu.
                spawned = [row[:] for row in board]
                spawned[r][c] = tile
                # Laatan jälkeen on tekoälyn vuoro (max_node). Tulos
                # painotetaan laatan todennäköisyydellä (0,9 tai 0,1).
                total += probability * max_node(spawned, depth, cache, heuristic)
        # Jokainen tyhjä ruutu on yhtä todennäköinen, joten otetaan keskiarvo.
        cache[key] = total / len(cells)
    return cache[key]


def best_move(board, depth=2, adaptive=True, heuristic=evaluate):
    """Palauttaa parhaan siirtosuunnan, tai None jos siirtoja ei ole.

    Args:
        board: pelilauta.
        depth: montako tekoälyn siirtoa eteenpäin lasketaan pelin alussa.
        adaptive: jos True, syvyyttä kasvatetaan laudan täyttyessä.
        heuristic: funktio, joka antaa laudalle arvon.

    Raises:
        ValueError: jos syvyys on pienempi kuin 1.
    """
    if depth < 1:
        raise ValueError("Hakusyvyyden pitää olla vähintään 1")
    if adaptive:
        depth = search_depth(board, depth)
    # Uusi, tyhjä hajautustaulu jokaista siirtoa varten.
    cache = {}
    best_direction, best_value = None, None
    for direction, new_board in next_boards(board):
        # Yksi siirto on nyt tehty, joten jäljellä on depth - 1 siirtoa.
        value = chance_node(new_board, depth - 1, cache, heuristic)
        if best_value is None or value > best_value:
            best_direction, best_value = direction, value
    return best_direction
