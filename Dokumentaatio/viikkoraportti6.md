# Viikkoraportti 6

**Mitä olen tehnyt tällä viikolla?**  
Ohjaajan (Hannun) palautteen perusteella täydensin testejä. Lisäsin oikeellisuustestit, jotka käyttävät oikeasta pelistä otettuja lautoja, joissa on suuria laattoja. Jokaisen siirron tulosta ja pisteitä verrataan toiseen, erilaiseen siirron toteutukseen, ja expectimaxin arvoa verrataan vertailutoteutukseen syvyydellä 3. Lisäksi testataan, että tekoäly tekee aina laillisen siirron, että uudet laatat arvotaan oikein ja että hakusyvyys vaihtuu oikeilla rajoilla. Korjasin testausdokumentin, joka oli mennyt rikki, kirjoitin käyttöohjeen ja lisäsin ohjelmaan siistin lopetuksen Ctrl + C:llä.

**Miten ohjelma on edistynyt?**  
Ohjelma on valmis. Testejä on 60, ne vievät noin kaksi sekuntia, testikattavuus on 100 % ja pylint antaa 10/10. Tekoäly pääsee parhaimmillaan 8192-laattaan.

**Mitä opin tällä viikolla?**  
Opin, että pelkät pienet käsin tehdyt testilaudat eivät riitä todistamaan, että ohjelma toimii oikein. Lisäksi huomasin, että testien voi tarkistaa muuttamalla koodia tarkoituksella väärin ja katsomalla, huomaavatko testit virheen.

**Mikä jäi epäselväksi tai tuottanut vaikeuksia?**  
Testausdokumentti oli mennyt rikki, kun muokkailin sitä terminaalissa, enkä huomannut sitä heti. Opin tarkistamaan tiedoston sisällön komennoilla ennen kuin lähetän sen GitHubiin. 

**Mitä teen seuraavaksi?**  
Teen toisen vertaisarvioinnin ja viimeistelen työn lopullista palautusta varten.

**Käytetyt tunnit:** 7 h

**Tekoälyn käyttö:**  
Tarkistin ChatGPT:llä lopussa, että mitään ei puutu ja kaikki tarvittava on lisätty koodiin eikä kirjoitusvirheitä ole.
