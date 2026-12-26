# Transfer Value - marktwaarde van voetballers voorspellen

Project voor het vak Cloud for AI (VIVES, 2026-2027).

Een ML-model dat de marktwaarde van een voetballer voorspelt. Een scout van een Belgische club kan daarmee een vraagprijs objectief beoordelen voor de club een bod uitbrengt.

De API draait online op https://marktwaarde-api.onrender.com/docs (gratis instance in de regio Frankfurt, de eerste vraag na een pauze kan tot een minuut duren).

## Architectuur

Het project bestaat uit twee delen: de ontwikkeling van het model in notebooks, en de deployment als API in een Docker-container.

1. **Notebooks**: data-exploratie, opbouw van de dataset, training en evaluatie van de modellen. Het beste model (gradient boosting) wordt opgeslagen als pipeline in `models/model_marktwaarde.joblib`, inclusief de voorbereiding van de data.
2. **Dagelijkse berekening** (`src/batch.py`): laadt het model, voorspelt de marktwaarde van alle spelers in `batch/spelers.csv` in één keer en slaat het resultaat op in `batch/voorspellingen.csv`.
3. **API** (`src/api.py`): zoekt een voorspelling op uit de dagelijkse berekening, of maakt een nieuwe voorspelling op basis van ingegeven kenmerken.

## Projectstructuur

```
transfer-value/
├── data/                      # csv-bestanden van Kaggle (niet op GitHub)
├── notebooks/
│   ├── 01_verkenning_marktwaarde.ipynb
│   └── 02_model.ipynb
├── models/
│   └── model_marktwaarde.joblib
├── batch/
│   ├── spelers.csv            # invoer: features van alle spelers
│   └── voorspellingen.csv     # uitvoer van de dagelijkse berekening
├── src/
│   ├── api.py                 # FastAPI-endpoints
│   └── batch.py               # dagelijkse berekening
├── tests/
│   └── test_api.py            # tests voor de API
├── Dockerfile
├── .dockerignore
├── pytest.ini                 # instellingen voor pytest
├── requirements.txt           # packages voor de notebooks en de tests, met vaste versies
└── requirements-api.txt       # packages voor de API, met vaste versies
```

## Snel aan de slag met Docker

### Vereisten

- Docker Desktop moet actief zijn.

### De API starten

```
docker build -t marktwaarde-api:1.1 .
docker run -p 8000:8000 -e APP_VERSIE=1.1 marktwaarde-api:1.1
```

Open daarna http://127.0.0.1:8000/docs. Daar kun je alle endpoints rechtstreeks testen.

### De dagelijkse berekening starten

```
docker run --rm marktwaarde-api:1.1 python src/batch.py
```

### Afsluiten

Druk op Ctrl+C in de terminal waar de container draait.

## Endpoints

- **GET /health**: controle of de API draait, of het model geladen is en welke versie draait.
- **GET /spelers/{player_id}**: de voorspelde marktwaarde van een speler, uit de dagelijkse berekening.
- **POST /voorspel**: een nieuwe voorspelling op basis van zelf ingegeven kenmerken.

Voorbeeld van een vraag aan `/voorspel`:

```json
{
  "leeftijd": 24,
  "position": "Attack",
  "foot": "right",
  "height_in_cm": 182,
  "competitie": "BE1",
  "laatste_fee": 2000000,
  "hoogste_fee": 2000000,
  "aantal_transfers": 2,
  "dagen_sinds_transfer": 400,
  "transfer_bekend": 1
}
```

Velden die je weglaat, krijgen dezelfde standaardwaarde als in de notebooks ("onbekend" of 0).

## Lokaal werken zonder Docker

### Installatie

```
py -3.13 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### De API lokaal starten

```
python src/batch.py
uvicorn api:app --app-dir src --reload
```

### De tests uitvoeren

```
pytest
```

### De notebooks opnieuw uitvoeren

De data komt van de Kaggle-dataset [Football Data from Transfermarkt](https://www.kaggle.com/datasets/davidcariboo/player-scores). De csv-bestanden staan niet in deze repository omdat ze te groot zijn. Download deze bestanden en zet ze in de map `data/`:

- `players.csv`
- `player_valuations.csv`
- `appearances.csv`
- `competitions.csv`
- `clubs.csv`
- `transfers.csv`
- `game_lineups.csv`

Voer daarna eerst `01_verkenning_marktwaarde.ipynb` uit en dan `02_model.ipynb`.

## Resultaten

- **Model**: gradient boosting, afgesteld op validatiedata.
- **MAPE op de testdata**: 92,0%, tegenover 115,1% voor de benchmark.
- **Grootte modelbestand**: 17,17 MB.
- **Grootte Docker-image**: 707 MB, of 163 MB gecomprimeerd.
- **Dagelijkse berekening**: 1,4 seconden voor 19.252 spelers.
- **Responstijd**: ongeveer 5 ms voor een opzoeking en ongeveer 34 ms voor een nieuwe voorspelling.

## Waarom deze aanpak?

- **Batch inference**: de gegevens van een speler veranderen hoogstens na een wedstrijd. Eén berekening per dag volstaat, waardoor een opzoeking snel en goedkoop is.
- **Pipeline in één bestand**: de voorbereiding van de data (invullen, schalen en one-hot encoding) zit mee in het modelbestand. De API moet de data dus niet zelf voorbereiden.
- **Aparte requirements voor de API**: de container bevat alleen wat de API nodig heeft. Zo blijft de image onder het doel van 1 GB uit de scoping.
- **Vaste versies**: het model werkt alleen met dezelfde versie van scikit-learn als waarmee het opgeslagen is. Daarom staan de versies vast in `requirements.txt` en `requirements-api.txt`.