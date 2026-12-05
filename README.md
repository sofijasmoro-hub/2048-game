# 2048-tekoäly

Tekoäly, joka pelaa 2048-peliä expectimax-algoritmilla ja käärmeheuristiikalla. Tekoäly pääsee parhaimmillaan 8192-laattaan. Ohjelmassa voi myös pelata itse.

## Dokumentaatio

- [Käyttöohje](Dokumentaatio/kayttoohje.md)
- [Määrittelydokumentti](Dokumentaatio/maarittelydokumentti.md)
- [Toteutusdokumentti](Dokumentaatio/toteutusdokumentti.md)
- [Testausdokumentti](Dokumentaatio/testausdokumentti.md)
- [Viikkoraportti 1](Dokumentaatio/viikkoraportti1.md)
- [Viikkoraportti 2](Dokumentaatio/viikkoraportti2.md)
- [Viikkoraportti 3](Dokumentaatio/viikkoraportti3.md)
- [Viikkoraportti 4](Dokumentaatio/viikkoraportti4.md)
- [Viikkoraportti 5](Dokumentaatio/viikkoraportti5.md)
- [Viikkoraportti 6](Dokumentaatio/viikkoraportti6.md)

## Vaatimukset

- Python 3.10 tai uudempi. Tarkista versio komennolla `python3 --version`.
- Git

Itse ohjelma ei tarvitse lisäkirjastoja. Testeihin ja koodin laadun tarkistukseen tarvitaan pytest, coverage ja pylint.

## Asennus

### 1. Kloonaa repositorio

    git clone https://github.com/sofijasmoro-hub/2048-game.git
    cd 2048-game

### 2. Luo virtuaaliympäristö (suositeltava)

Virtuaaliympäristö pitää projektin kirjastot erillään muusta koneesta.

Mac ja Linux:

    python3 -m venv venv
    source venv/bin/activate

Windows:

    python -m venv venv
    venv\Scripts\activate

Kun ympäristö on päällä, komentorivin alussa näkyy `(venv)`. Ympäristö suljetaan komennolla `deactivate`.

### 3. Asenna riippuvuudet

    python3 -m pip install -r requirements.txt

## Käynnistys

Käynnistä ohjelma projektin juuresta:

    python3 -m src.main

Ohjelma näyttää valikon, josta voi valita:

1. tekoälyn pelin katsominen
2. oma peli näppäimillä w, a, s ja d
3. useiden pelien ajaminen ja tilastojen näyttäminen

Tarkemmat ohjeet ovat [käyttöohjeessa](Dokumentaatio/kayttoohje.md). Ohjelman voi lopettaa milloin tahansa painamalla Ctrl + C.

## Testit ja koodin laatu

Aja testit:

    python3 -m pytest

Testikattavuus:

    python3 -m coverage run -m pytest
    python3 -m coverage report -m

Koodin laatu:

    python3 -m pylint src

## Projektin rakenne

    src/
        game.py        pelin säännöt
        ai.py          tekoäly: expectimax ja käärmeheuristiikka
        main.py        tekstikäyttöliittymä
        tests/         yksikkö- ja oikeellisuustestit
    Dokumentaatio/     dokumentit ja viikkoraportit

## Ongelmatilanteet

- **`command not found: python`**: käytä komentoa `python3`. Windowsissa komento on yleensä `python`.
- **`No module named src`**: aja komennot projektin juuresta eli `2048-game`-kansiosta, ei `src`-kansiosta.
- **`externally-managed-environment` pip-asennuksessa**: luo virtuaaliympäristö kohdan 2 ohjeen mukaan ja asenna riippuvuudet uudelleen.
- **`No module named pytest`**: riippuvuuksia ei ole asennettu, tai virtuaaliympäristö ei ole päällä. Aktivoi ympäristö ja aja asennus uudelleen.
