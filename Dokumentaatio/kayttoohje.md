# Käyttöohje

## Vaatimukset

Ohjelma vaatii Pythonin (versio 3.10 tai uudempi). Itse ohjelma ei tarvitse
lisäkirjastoja. Testeihin ja koodin laadun tarkistukseen tarvitaan pytest,
coverage ja pylint.

## Asennus

Kloonaa repositorio ja siirry sen kansioon:

    git clone https://github.com/sofijasmoro-hub/2048-game.git
    cd 2048-game

Asenna testeihin tarvittavat kirjastot:

    python3 -m pip install -r requirements.txt

## Ohjelman käynnistäminen

Käynnistä ohjelma projektin juuresta:

    python3 -m src.main

Ohjelma näyttää valikon:

    2048-tekoäly
    1 = katso, kun tekoäly pelaa
    2 = pelaa itse
    3 = aja useita pelejä ja näytä tilastot
    q = lopeta

Kirjoita valinta ja paina Enter.

### 1: Katso, kun tekoäly pelaa

Ohjelma kysyy hakusyvyyttä pelin alussa. Paina pelkkää Enteriä, jos haluat
käyttää oletusarvoa 2. Syvyyden pitää olla vähintään 1. Tekoäly kasvattaa
syvyyttä itse, kun lauta täyttyy.

Tämän jälkeen tekoäly pelaa koko pelin, ja lauta tulostetaan jokaisen siirron
jälkeen. Lopuksi näytetään suurin laatta, pisteet ja siirtojen määrä.

Hakusyvyyden valinta:

| Syvyys | Mitattu pelin kesto | Mitatut tulokset |
|---|---|---|
| 1 | 0,1–7 sekuntia | 128–8192, useimmiten 2048–4096 |
| 2 | 1–2 minuuttia | 4096–8192, useimmiten 4096 |
| 3 | noin 16 minuuttia | 4096 (vain yksi mitattu peli) |

Tulokset on mitattu kymmenellä pelillä syvyydellä 1, viidellä pelillä syvyydellä 2
ja yhdellä pelillä syvyydellä 3. Uudet laatat arvotaan, joten tulokset vaihtelevat
pelistä toiseen. Syvyyttä 3 ei suositella, koska peli kestää pitkään.

### 2: Pelaa itse

Siirrä laattoja kirjaimilla ja paina Enter:

- `w` = ylös
- `a` = vasemmalle
- `s` = alas
- `d` = oikealle
- `q` = lopeta peli

Jos siirto ei muuta lautaa, ohjelma pyytää valitsemaan toisen suunnan.

### 3: Tilastot

Ohjelma kysyy pelien määrän ja hakusyvyyden. Se pelaa pelit näyttämättä
lautaa ja tulostaa jokaisen pelin tuloksen, kokonaisajan sekä sen, kuinka
monessa pelissä päästiin mihinkin laattaan.

Ohjelman voi keskeyttää milloin tahansa painamalla Ctrl + C.

## Testit ja koodin laatu

Aja testit:

    python3 -m pytest

Testikattavuus:

    python3 -m coverage run -m pytest
    python3 -m coverage report -m

Koodin laatu:

    python3 -m pylint src
