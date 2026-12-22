# Testausdokumentti

## Testien ajaminen

Testit on tehty unittestillä ja ne ajetaan pytestillä:

    python3 -m pytest

Testikattavuus:

    python3 -m coverage run -m pytest
    python3 -m coverage report -m

Testejä on 46, ja ne vievät alle sekunnin. Testit on jaettu kolmeen tiedostoon:
`test_game.py` (pelin säännöt), `test_ai.py` (tekoäly) ja `test_main.py` (syötteen käsittely).

Jokaisella testillä on docstring, joka kertoo, mitä testi tarkistaa ja miksi syöte on valittu.
Testeissä ei käytetä satunnaisuutta, joten ne antavat joka ajolla saman tuloksen.

## Pelin säännöt (`test_game.py`)

Rivin yhdistämistä testataan syötteillä, joissa tyypillisesti tulee virheitä:

- tyhjä rivi
- laatat, joiden välissä on tyhjiä ruutuja: `[0, 2, 0, 4]`
- neljä samaa laattaa: `[2, 2, 2, 2]` -> `[4, 4, 0, 0]`
- kolme samaa laattaa: `[2, 2, 2, 0]` -> `[4, 2, 0, 0]`
- laatta yhdistyy vain kerran: `[4, 4, 8, 0]` -> `[8, 8, 0, 0]` eikä `[16, 0, 0, 0]`
- erisuuret laatat eivät yhdisty

Rivitesteissä tarkistetaan vain uusi rivi. Koko laudan siirrot testataan kaikkiin neljään
suuntaan käsin lasketuilla laudoilla, ja pisteet tarkistetaan siirroissa vasemmalle ja ylös. Lisäksi testataan,
että alkuperäinen lauta ei muutu, että siirto ilman muutosta tunnistetaan ja että peli päättyy
vain, kun mitään ei voi yhdistää.

## Tekoäly (`test_ai.py`)

### Heuristiikka annetaan parametrina

Expectimaxin funktiot (`max_node`, `chance_node` ja `best_move`) saavat heuristiikan
parametrina. Ohjelma käyttää käärmeheuristiikkaa, mutta testit antavat tilalle funktion, joka
palauttaa jokaiselle laudalle saman luvun `ALIVE` = 10^12. Hävitty peli saa arvon 0.

Silloin expectimaxin arvo on `ALIVE` kerrottuna todennäköisyydellä, että peli jatkuu vielä
d siirtoa, kun tekoäly pelaa parhaalla tavalla. Tämän todennäköisyyden voi laskea käsin pelin
säännöistä, joten haun rakenne voidaan tarkistaa erillään heuristiikasta. Suuri luku pitää
tulokset tarkkoina kokonaislukuina, joten niitä verrataan `assertEqual`-metodilla eikä
likiarvona.

### Testit

- **Käärmeheuristiikka:** kolme ruutua (käärmeen alku, käännös toisella rivillä ja loppu)
  tarkistetaan tarkalla arvolla, esimerkiksi 2048 vasemmassa yläkulmassa = 2048 · 4^15.
  Lisäksi kaksi täyttä, realistista lautaa, joissa jokainen 16 painosta on käytössä. Niiden
  arvot on laskettu käsin ruutu kerrallaan, ja laskut on kirjoitettu testin kuvaukseen. Toinen
  lauta on ensimmäinen peilattuna, ja sen arvo on alle neljäsosa ensimmäisen arvosta.
- **Hakusyvyys:** syvyys vaihtuu täsmälleen rajoilla 6 ja 3 tyhjää ruutua.
- **Hajautustaulu:** avain erottaa max- ja chance-solmun, ja molemmat solmut käyttävät jo
  tallennettua arvoa laskematta uudelleen.
- **Expectimax, käsin lasketut arvot:**
  - syvyydellä 0 lauta arvioidaan heti siirron jälkeen (haku päättyy siirtoon)
  - hävitty peli = 0
  - yksi tyhjä ruutu, jossa laatta 2 (0,9) lopettaa pelin ja laatta 4 (0,1) ei: 0,1 · `ALIVE`
  - kaksi tyhjää ruutua: tuloksista lasketaan keskiarvo eikä summaa
  - pieni hakupuu syvyydellä 2: 0,81 · `ALIVE`. Tekoälyn täytyy valita kahdesta siirrosta
    parempi, ja laatta 4 johtaa heti häviöön. Hakupuu on kirjoitettu testin kommenttiin.
- **Haku käy läpi juuri oikeat solmut:** samassa puussa tarkistetaan, että heuristiikkaa
  kutsutaan täsmälleen neljälle lehdelle eikä hävityille haaroille tai siirroille, jotka eivät
  muuta lautaa, ja että haku ei muuta alkuperäistä lautaa.
- **Syvyys näkee ansan:** kurssimateriaalin esimerkki "löytääkö shakkibotti matin
  laskentasyvyydellään". Kahdella realistisella laudalla (128- ja 256-laattoja) matalampi haku
  valitsee siirron, jonka jälkeen peli loppuu varmasti, ja syvempi haku valitsee toisen siirron.
  Syvyys 1 ei näe häviötä yhden siirron päässä, mutta syvyys 2 näkee. Syvyys 2 ei näe häviötä
  kahden siirron päässä, mutta syvyys 3 näkee. Varma häviö tarkistetaan pelin säännöistä eikä
  tekoälyn koodista.
- **Syvyys löytää voiton:** kurssimateriaalin esimerkki "matti kahdessa siirrossa". Laudalla
  2048-laatan voi tehdä kahdella siirrolla mutta ei yhdellä. Testissä heuristiikka antaa arvon
  `ALIVE` vain laudalle, jossa on 2048. Pelkkää siirron valintaa ei tarkisteta, koska se voisi
  osua oikeaan sattumalta. Sen sijaan tarkistetaan palautuva arvo: syvyys 1 palauttaa 0 ja
  syvyys 2 täsmälleen `ALIVE` eli voiton todennäköisyydellä 1. Lisäksi jokaisen siirron arvo
  tarkistetaan erikseen (voittavat siirrot `ALIVE`, muut 0), ja varma voitto tarkistetaan myös
  pelin säännöistä ilman tekoälyn koodia.
- **Paras siirto:** kun peli on ohi, siirtoa ei palauteta, iso laatta siirretään kulmaan, ja
  syvyys 0 hylätään.

### Testien luotettavuuden tarkistus

Testien toimivuus tarkistettiin muuttamalla tekoälyn koodia tarkoituksella väärin. Testit
epäonnistuivat jokaisessa näistä tapauksista:

- todennäköisyydet 0,9 ja 0,1 vaihdettiin keskenään
- hävitty peli sai heuristiikan arvon nollan sijaan
- keskiarvon jakolasku poistettiin
- max-solmu valitsi pienimmän arvon suurimman sijaan
- myös lautaa muuttamattomat siirrot otettiin mukaan
- haku päättyi satunnaiseen laattaan siirron sijaan
- hajautustaulun avain ei erottanut max- ja chance-solmua
- chance-solmu muutti alkuperäistä lautaa

## Käyttöliittymä (`test_main.py`)

Käyttöliittymästä testataan syötteen käsittely: kelvollinen luku hyväksytään, tyhjä syöte
palauttaa oletusarvon, ja virheellistä syötettä (0, negatiivinen luku, teksti) kysytään uudelleen.
Syöte annetaan testeissä `unittest.mock`-kirjaston avulla. Muuten käyttöliittymä (`main.py`) on
testattu käsin, eikä sitä lasketa mukaan testikattavuuteen.

## Empiirinen testaus

Tekoälyn suorituskykyä testattiin ajamalla useita pelejä käyttöliittymän valinnalla 3.
Testit voi toistaa käynnistämällä ohjelman komennolla `python3 -m src.main` ja valitsemalla 3.

| Syvyys alussa | Pelejä | Suurin laatta | Aika / peli |
|---|---|---|---|
| 1 | 10 | 8192: 1, 4096: 3, 2048: 3, 512: 2, 128: 1 | 0,1–7 s |
| 2 | 5 | 8192: 1, 4096: 4 | noin 1–2 min |
| 3 | 1 | 4096: 1 | noin 16 min |

### Tulosten tulkinta

Syvyys 2 pääsi jokaisessa viidessä pelissä vähintään 4096-laattaan, kun taas syvyydellä 1 tulos
vaihteli paljon (128–8192). Syvempi haku tekee tekoälystä siis selvästi tasaisemman, koska se
huomaa vaaralliset tilanteet useammin ennen kuin lauta täyttyy.

Syvyydellä 3 yksi peli kesti noin 16 minuuttia, eli noin kymmenen kertaa kauemmin kuin
syvyydellä 2. Tämä vastaa aikavaativuutta O((8e)^d): jokainen lisätaso kertoo laskettavien
tilanteiden määrän. Siksi syvyydellä 3 ajettiin vain yksi peli. Sen tulos (4096) on samaa
tasoa kuin syvyydellä 2, joten syvyys 2 on käytännössä paras tasapaino nopeuden ja tuloksen
välillä.

Käärmeheuristiikka oli tekoälyn suurin yksittäinen parannus. Ennen sitä tekoäly pääsi
syvyydellä 1 noin 256-laattaan ja syvyydellä 2 noin 512-laattaan. Käärmeheuristiikalla samat
syvyydet pääsevät tavallisesti 2048–4096-laattaan, eli tulos parani noin kahdeksankertaiseksi.

## Testikattavuus

```
Name              Stmts   Miss Branch BrPart  Cover   Missing
-------------------------------------------------------------
src/__init__.py       0      0      0      0   100%
src/ai.py            54      0     26      0   100%
src/game.py          63      0     22      0   100%
-------------------------------------------------------------
TOTAL               117      0     48      0   100%
```
