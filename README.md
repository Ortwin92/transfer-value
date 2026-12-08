# Transfer Value - marktwaarde van voetballers voorspellen

Project voor het vak Cloud for AI (VIVES, 2026-2027).

Een ML-model dat de marktwaarde van een voetballer voorspelt. Een scout van een Belgische club kan daarmee een vraagprijs objectief beoordelen voor de club een bod uitbrengt.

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
├── Dockerfile
├── .dockerignore
├── requirements.txt           # packages voor de notebooks
└── requirements-api.txt       # packages voor de API, met vaste versies
```

## Snel aan de slag met Docker

### Vereisten

- Docker Desktop moet actief zijn.

### De API starten

```
docker build -t marktwaarde-api .
docker run -p 8000:8000 marktwaarde-api
```

Open daarna http://127.0.0.1:8000/docs. Daar kun je alle endpoints rechtstreeks testen.

### De dagelijkse berekening starten

```
docker run --rm marktwaarde-api python src/batch.py
```

### Afsluiten

Druk op Ctrl+C in de terminal waar de container draait.

## Endpoints

- **GET /**: controle of de API draait.
- **GET /spelers/{player_id}**: de voorspelde marktwaarde van een speler, uit de dagelijkse berekening.
- **POST /voorspel**: een nieuwe voorspelling op basis van zelf ingegeven kenmerken.

Voorbeeld van een vraag aan `/voorspel`:

```json
{
  "leeftijd": 23,
  "position": "Midfield",
  "foot": "right",
  "height_in_cm": 180,
  "competitie": "BE1"
}
```

Velden die je weglaat, krijgen dezelfde standaardwaarde als in de notebooks ("onbekend" of 0).

## Lokaal werken zonder Docker

### Installatie

```
py -3.13 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pip install -r requirements-api.txt
```

### De API lokaal starten

```
python src/batch.py
uvicorn api:app --app-dir src --reload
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
- **MAPE op de testdata**: 106,5%, tegenover 115,1% voor de benchmark.
- **Grootte modelbestand**: 0,54 MB.
- **Grootte Docker-image**: 682 MB, of 156 MB gecomprimeerd.
- **Dagelijkse berekening**: 0,7 seconden voor 19.252 spelers.
- **Responstijd**: ongeveer 4 ms voor een opzoeking en ongeveer 12 ms voor een nieuwe voorspelling.

## Waarom deze aanpak?

- **Batch inference**: de gegevens van een speler veranderen hoogstens na een wedstrijd. Eén berekening per dag volstaat, waardoor een opzoeking snel en goedkoop is.
- **Pipeline in één bestand**: de voorbereiding van de data (invullen, schalen en one-hot encoding) zit mee in het modelbestand. De API moet de data dus niet zelf voorbereiden.
- **Aparte requirements voor de API**: de container bevat alleen wat de API nodig heeft. Zo blijft de image onder het doel van 1 GB uit de scoping.
- **Vaste versies**: het model werkt alleen met dezelfde versie van scikit-learn als waarmee het opgeslagen is. Daarom staan de versies vast in `requirements-api.txt`.