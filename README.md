# Transfer Value – marktwaarde van voetballers voorspellen

Project voor het vak **Cloud for AI** (VIVES, 2026-2027).

Een ML-model dat de marktwaarde van een voetballer voorspelt, zodat een Belgische club
een vraagprijs objectief kan beoordelen voor ze een bod uitbrengt.

## Data

De data komt van de Kaggle-dataset
[Football Data from Transfermarkt](https://www.kaggle.com/datasets/davidcariboo/player-scores).
De csv-bestanden staan niet in deze repository omdat ze te groot zijn.
Download deze bestanden en zet ze in de map `data/`:

- `players.csv`
- `player_valuations.csv`
- `appearances.csv`
- `competitions.csv`
- `transfers.csv`

## Structuur

```
data/        csv-bestanden (niet op GitHub)
notebooks/   data-exploratie
src/         code voor data, features en training
models/      opgeslagen model
```

## Installatie

```
py -3.13 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```
