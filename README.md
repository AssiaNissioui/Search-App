# 9arn.ma — comparateur de prix marocain

Site web qui recherche un produit (ex: "laptop i5") en meme temps sur
plusieurs boutiques marocaines en ligne (Jumia.ma, Electroplanet, ...)
et affiche les resultats classes du moins cher au plus cher.

## Installation

```bash
cd souk-compare
python3 -m venv venv
source venv/bin/activate        # Windows : venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Ouvrez http://127.0.0.1:5000

## Mode demo vs mode reel

Le fichier `config.py` contient :

```python
DEMO_MODE = True
```

- **True** (par defaut) : le site utilise `MockScraper`, qui invente des
  resultats realistes. Aucune connexion internet requise, pratique pour
  tester le design et le flux tout de suite.
- **False** : le site interroge vraiment Jumia.ma et Electroplanet via
  `requests` + `BeautifulSoup`. Il vous faut une vraie connexion
  internet, et il faut verifier que les selecteurs CSS dans
  `scrapers/jumia.py` et `scrapers/electroplanet.py` correspondent
  toujours au HTML actuel de ces sites (les sites changent leur design
  de temps en temps, ce qui peut casser un selecteur).

Pour verifier/adapter un selecteur : ouvrez la page de recherche du
site dans un navigateur, clic droit sur une carte produit -> Inspecter,
et comparez avec les selecteurs commentes dans le fichier du scraper.

## Structure du projet

```
souk-compare/
├── app.py                  # routes Flask (page + API JSON)
├── engine.py                # SearchEngine : lance tous les scrapers en parallele, trie par prix
├── config.py                 # DEMO_MODE et prix de base pour la demo
├── scrapers/
│   ├── base.py               # classe abstraite Scraper + Product (dataclass)
│   ├── jumia.py               # JumiaScraper
│   ├── electroplanet.py       # ElectroplanetScraper
│   └── mock.py                 # MockScraper (demo) + GenericMagentoScraper (reutilisable)
├── templates/index.html
└── static/{css,js}
```

## Ajouter une nouvelle boutique

La plupart des sites marchands marocains tournent sous Magento et
partagent la meme structure HTML. Pour en ajouter un, pas besoin
d'ecrire une nouvelle classe — une ligne suffit dans `engine.py` :

```python
GenericMagentoScraper(
    store_name="NomDuSite",
    search_url="https://www.nomdusite.ma/catalogsearch/result/",
)
```

Si un site a une structure differente (comme Jumia), copiez
`scrapers/jumia.py` en `scrapers/nomdusite.py`, adaptez les selecteurs,
et ajoutez-le a la liste dans `engine.py`.

## Notes importantes

- Respectez le fichier `robots.txt` et les conditions d'utilisation de
  chaque site avant de scraper en production, et ajoutez un delai entre
  les requetes si vous scrapez beaucoup de mots-cles a la suite.
- Ce prototype fait une requete a la demande (pas de cache). Pour un
  vrai lancement, pensez a mettre en cache les resultats quelques
  minutes (ex: avec `Flask-Caching`) pour eviter de surcharger les
  sites cibles et pour repondre plus vite aux utilisateurs.
