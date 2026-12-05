# Testausdokumentti

## Testien ajaminen

Testit on tehty unittestillä ja ne ajetaan pytestillä:

    python3 -m pytest

Testikattavuus:

    python3 -m coverage run -m pytest
    python3 -m coverage report -m

Testejä on 60, ja ne kaikki vievät noin kaksi sekuntia.

Testit on jaettu neljään tiedostoon: `test_game.py` (pelin säännöt), `test_ai.py` (tekoäly pienillä, käsin luettavilla laudoilla), `test_oikeellisuus.py` (oikeellisuus oikean pelin laudoilla) ja `test_main.py` (syötteen käsittely).

## Yksikkötestit

### Pelin säännöt (`test_game.py`)

Rivin yhdistämistä testataan syötteillä, joissa tyypillisesti tulee virheitä:

- tyhjä rivi
- laatat, joiden välissä on tyhjiä ruutuja: `[0, 2, 0, 4]`
- neljä samaa laattaa: `[2, 2, 2, 2]` -> `[4, 4, 0, 0]`
- kolme samaa laattaa: `[2, 2, 2, 0]` -> `[4, 2, 0, 0]`
- laatta yhdistyy vain kerran: `[4, 4, 8, 0]` -> `[8, 8, 0, 0]` eikä `[16, 0, 0, 0]`
- erisuuret laatat eivät yhdisty

Lisäksi testataan siirrot kaikkiin neljään suuntaan, että alkuperäinen lauta ei muutu,
että siirto ilman muutosta tunnistetaan ja että peli päättyy vain, kun mitään ei voi yhdistää.

### Tekoäly (`test_ai.py`)

- **Käärmeheuristiikka:** tyhjä lauta on 0, iso laatta kulmassa on parempi kuin keskellä,
  käärmeen järjestys on parempi kuin käänteinen, ja käärme kääntyy toisella rivillä oikealta.
- **Hakusyvyys:** tyhjällä laudalla käytetään perussyvyyttä, ja syvyys kasvaa laudan täyttyessä.
  Syvyys 0 aiheuttaa selkeän virheen (`ValueError`).
- **Expectimax, syvyys 1:**
  - Haku päättyy siirtoon: syvyydellä 0 lauta arvioidaan ilman satunnaista laattaa.
  - Hävitty peli saa arvon 0.
  - Odotusarvo tarkistetaan laudalla, jossa on yksi tyhjä ruutu (painotus 0,9 ja 0,1).
  - Kahden tyhjän ruudun tulokset lasketaan yhteen ja jaetaan kahdella.
- **Expectimax, tarkka arvo syvyydellä 2 (`TestTarkkaArvo`):**
  Testiä varten valittiin lauta, jonka koko hakupuu on niin pieni, että sen voi laskea käsin.
  Puussa on kuitenkin kaikki olennainen: kaksi siirtovaihtoehtoa, satunnaiset laatat 2 ja 4,
  haarat, joissa peli häviää (arvo 0), ja valinta parhaasta siirrosta. Hakupuu on kirjoitettu
  testin kommenttiin, ja odotusarvo on 0,9 · 0,1 · LEAF_2 + 0,1 · 0,1 · LEAF_4, missä LEAF_2 ja
  LEAF_4 ovat parhaiden lehtisolmujen arvot. Lisäksi testataan, että lehtisolmujen laudat ovat
  oikeat ja että tekoäly valitsee siirron, joka ei johda varmaan häviöön.
- **Vertailutoteutus:** optimoidun haun tulosta verrataan yksinkertaiseen toteutukseen, joka
  laskee saman asian suoraan määritelmän mukaan ilman välimuistia. Vertailu tehdään kymmenellä
  satunnaisella laudalla syvyyksillä 1 ja 2.
- **Hajautustaulu:** taulu täyttyy haun aikana, ja jo tallennettu arvo palautetaan laskematta uudelleen.
- **Paras siirto:** kun peli on ohi, siirtoa ei palauteta, ja iso laatta siirretään kulmaan.
- **Voittotilanne:** kun laudalla on kaksi 1024-laattaa, tekoäly yhdistää ne 2048-laataksi kulmaan.
  Tämä korvasi aiemman testin, joka pelasi kokonaisen pelin ja oli hidas.

### Oikeellisuus realistisilla syötteillä (`test_oikeellisuus.py`)

Muut tekoälyn testit käyttävät pieniä lautoja, joissa on lähinnä 2- ja 4-laattoja. Nämä testit
käyttävät oikeasta pelistä otettuja lautoja, joissa on suuria laattoja (256–1024).

- **Pelin invariantit:** tekoäly pelaa 400 siirtoa, ja jokaisen siirron kohdalla tarkistetaan,
  että siirto on laillinen, että siirto ei muuta laattojen summaa (yhdistäminen säilyttää summan)
  ja että uusi laatta on 2 tai 4 ja laattoja tulee täsmälleen yksi lisää. Jos tekoäly ei palauta
  siirtoa, peli on oikeasti ohi.
- **Siirron vertailutoteutus:** jokaisella näistä 400 laudasta kaikkien neljän suunnan tulos ja
  pisteet verrataan toiseen, täysin erilaiseen siirron toteutukseen (`reference_move`). Se siirtää
  laattoja ruutu kerrallaan ja pitää kirjaa jo yhdistetyistä ruuduista, eikä se käytä `game.py`:n
  funktioita. Vertailutoteutukselle on myös omat käsin lasketut testinsä.
- **Lailliset siirrot:** 300 laudalla oikeasta pelistä tarkistetaan, että tekoälyn siirto on
  aina mahdollisten siirtojen joukossa. Siirtoa ei palauteta vain, kun peli on ohi.
- **Realistiset laudat:** oikean pelin loppupuolelta valitaan kuusi lautaa, joissa on 4–8 tyhjää
  ruutua. Niillä optimoidun haun arvoa verrataan vertailutoteutukseen syvyydellä 3 (siirto + kaksi
  siirtoa eteenpäin), ja tarkistetaan, että tekoäly valitsee saman siirron kuin vertailutoteutus.
- **Satunnaisuus:** 10 000 arvonnasta 4-laattoja on 8–12 %, ja uusi laatta voi tulla kaikkiin 16 ruutuun.
- **Hakusyvyyden rajat:** syvyys vaihtuu täsmälleen rajoilla 6 ja 3 tyhjää ruutua (16, 6, 5, 3, 2 ja 1 tyhjää).

### Testien luotettavuuden tarkistus

Testien toimivuus tarkistettiin muuttamalla koodia tarkoituksella väärin. Testit epäonnistuivat,
kun todennäköisyydet 0,9 ja 0,1 vaihdettiin keskenään, kun hävitylle pelille annettiin
heuristiikan arvo nollan sijaan, kun keskiarvon jakolasku poistettiin ja kun rivin yhdistämistä
muutettiin niin, että juuri yhdistetty laatta saattoi yhdistyä uudelleen.

### Käyttöliittymä (`test_main.py`)

Käyttöliittymästä testataan syötteen käsittely: kelvollinen luku hyväksytään, tyhjä syöte
palauttaa oletusarvon, ja virheellistä syötettä (0, negatiivinen luku, teksti) kysytään uudelleen.
Syöte annetaan testeissä `unittest.mock`-kirjaston avulla.

Muuten käyttöliittymä (`main.py`) on testattu käsin, eikä sitä lasketa mukaan testikattavuuteen.

## Empiirinen testaus

Tekoälyn suorituskykyä testattiin ajamalla useita pelejä käyttöliittymän valinnalla 3.
Testit voi toistaa käynnistämällä ohjelman komennolla `python3 -m src.main` ja valitsemalla 3.

| Syvyys alussa | Pelejä | Suurin laatta | Aika / peli |
|---|---|---|---|
| 1 | 10 | 8192: 1, 4096: 3, 2048: 3, 512: 2, 128: 1 | 0,1–7 s |
| 2 | 5 | 8192: 1, 4096: 4 | 54–105 s |
| 3 | 1 | 4096: 1 | noin 16 min |

Syvyydellä 3 ajettiin vain yksi peli, koska se kesti noin 16 minuuttia. Yhden pelin
perusteella ei voi sanoa, pelaako tekoäly syvyydellä 3 paremmin kuin syvyydellä 2.

Ennen käärmeheuristiikkaa tekoäly pääsi syvyydellä 1 noin 256-laattaan ja syvyydellä 2 noin 512-laattaan.

## Testikattavuus

```
Name              Stmts   Miss Branch BrPart  Cover   Missing
-------------------------------------------------------------
src/__init__.py       0      0      0      0   100%
src/ai.py            60      0     30      0   100%
src/game.py          63      0     22      0   100%
-------------------------------------------------------------
TOTAL               123      0     52      0   100%
```
