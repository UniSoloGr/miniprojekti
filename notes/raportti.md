# Miniprojektin loppuraportti

**Ryhmän jäsenet:**
* Filipp Barkov: @UniSoloGr, @netraceer
* Christian Escabillas: @zzeho
* Verónika Reznichenko: @yashvtsn

---

## Sprinttien eteneminen ja kohdatut ongelmat

### Sprintti 1
Projektimme alkuvaiheessa tiimistämme jäi pois kaksi jäsentä omista syistään, emmekä kolmistaan osanneet heti arvioida, kuinka paljon työtä ehtisimme tehdä tai mistä työ olisi järkevintä aloittaa. Lopulta, tavattuamme kampuksella, päädyimme siihen, että jokainen suoritti niin paljon tehtäviä sprintin arvostelulistalta kuin ehti. Keskityimme tässä vaiheessa ennen kaikkea työskentely-ympäristön organisointiin – kuten GitHub Projectin, backlogin ja boilerplate-koodin pystyttämiseen – varsinaisen sovelluskehityksen sijaan. Tämän tuloksena saimme kasaan toimivan ympäristön GitHubiin, mutta itse sovelluksen kehitys jarrutti, ja ensimmäiseen asiakastapaamiseen tulimme käytännössä pelkän boilerplate-koodin kanssa.

### Sprintti 2
Saatuamme asiakkaalta toiveet sovelluksen ensimmäisten ominaisuuksien osalta sovimme heti paikan päällä työnjaon user storyjen mukaan, mikä suoraviivaisti työskentelyä huomattavasti ja pääsimme vihdoin kehittämään itse sovellusta. Emme kuitenkaan huomioineet tässä vaiheessa kaikkia sprintin teknisiä ja prosessivaatimuksia, kuten GitHubin issueiden ja taskien merkitsemistä omille käyttäjille tai burnup-kaavioiden hyödyntämistä. Tämän vuoksi toisessa asiakastapaamisessa useampi arvostelukriteeri jäi täyttämättä. Tilanne parani selvästi, kun asia nostettiin esille toisessa retrospektiivissa ja tiimin jäsenet alkoivat raportoida Telegramissa myös niistä suoritetuista tehtävistä, jotka eivät suoraan näkyneet backlogissa.

Toisen sprintin aikana paljastui myös, että olimme aliarvioineet työmäärän kuormituksen ja yliarvioineet kolmen hengen kapasiteettimme. Muutama user story jäi toteuttamatta, koska päätimme priorisoida työn ja koodin laatua esimerkiksi panostamalla kattavaan testaukseen.

### Sprintti 3
Siirryttyämme kolmanteen sprinttiin olimme jo huomattavasti kokeneempia: osasimme arvioida realistisemmin, kuinka paljon työtä kukin saa valmiiksi kuuden tunnin työajan sisällä, ja suurin osa prosessin vaiheista sujui rutiinilla. Tämän ansiosta pääsimme keskittymään uusien ominaisuuksien laadukkaaseen toteuttamiseen. Kriittiset kysymykset hoidettiin Telegram-ryhmässä, kun taas laajemmista asioista keskusteltiin tavatessamme paikan päällä. Ainoa toistuva tekninen puute oli backlogin hieman epämääräinen toteutus, joka jäi matalan prioriteettinsa vuoksi jatkuvasti siirrettäväksi myöhemmälle.

### Sprintti 4
Varsinaisen loppudemon lähestyessä jouduimme kirimään sovelluksen ominaisuuksien kanssa saadaksemme sen käyttövalmiiksi esitykseen mennessä. Tämän vuoksi sovelluksen sisäistä rakennetta jouduttiin muuttamaan merkittävästi, kun vanhaa tietokantaa purettiin pienempiin osiin. Muutosten seurauksena osa sovelluksen ominaisuuksista hajosi, mutta reagoimme ongelmiin nopeasti ja saimme kaiken korjattua juuri ennen esitystä. Lopulta sovellus saatiin saatettua loogiseen loppuun.

---

## Mikä sujui hyvin ja mitä parantaisimme seuraavaa kertaa varten

### Onnistumiset
* **Sopeutuminen ja työnjako:** Vaikka ryhmä pieneni alussa viidestä kolmeen, saimme user storyihin perustuvan työnjaon toimimaan selkeästi toisesta sprintistä lähtien.
* **Laatuun panostaminen:** Pidimme kiinni koodin laadusta ja testauksesta silloinkin, kun aikataulu kiristyi.
* **Reagointikyky:** Loppuvaiheen tietokantamuutoksista johtuneet ongelmat saatiin ratkaistua nopeasti yhdessä ennen demoa.

### Parannettavaa seuraavaa projektia varten
* **Viestintäkanavan valinta (Discord Telegramin sijaan):** Telegramissa tekniset selostukset, koodipätkät ja kuvaliitteet täyttivät nopeasti saman viestiketjun, mikä teki viestinnästä sekavaa. Discord mahdollistaisi useamman erillisen kanavan (esim. tekniset asiat, yleinen keskustelu, tapaamiset).
* **Selkeämpi backlog GitHubissa:** GitHub Projectiin kannattaisi rakentaa heti alussa selkeämpi backlog, jossa suoritetut user storyt olisi ryhmitelty selkeästi sprinttien mukaan ja suoritusjärjestyksessä.
* **Arvostelu- ja prosessivaatimusten tarkistus etukäteen:** Etenkin projektin alussa tekniset vaatimukset (kuten taskien leimaaminen ja kaaviot) olisi kannattanut käydä systemaattisemmin läpi jo ennen sprintin toteutusvaihetta.

---

## Opitut asiat ja pohdinta

### Mitä opimme
Projektin aikana kehitimme erityisesti käytännön ryhmätyöskentelytaitoja, selkeää työnjakoa sekä vastuullisuutta oman työpanoksen osalta. Lisäksi opimme arvioimaan omaa työkapasiteettia realistisemmin sprinttien edetessä.

### Mitä olisimme halunneet oppia
Olisimme halunneet syventää osaamistamme työkalujen, kuten GitHub Projectsin, tehokkaassa käytössä ja siinä, miten backlog rakennetaan ja ylläpidetään selkeänä ja ajantasaisena ilman, että siitä tulee ylimääräinen taakka kiireen keskellä.

### Mikä tuntui turhalta
Ei välttämättä niinkään turhaa kuin uuvuttavaa, mutta jokaisen user storyn ja taskin joutui erikseen merkkaamaan kuuluvaksi tiettyyn sprinttiin, eikä GitHub antanut mahdollisuutta määrittää mitään oletusasetusta kentille.
