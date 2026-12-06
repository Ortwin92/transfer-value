from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

PROJECTMAP = Path(__file__).resolve().parent.parent
MODEL_PAD = PROJECTMAP / "models" / "model_marktwaarde.joblib"
VOORSPELLINGEN_PAD = PROJECTMAP / "batch" / "voorspellingen.csv"

model = joblib.load(MODEL_PAD)
voorspellingen = pd.read_csv(VOORSPELLINGEN_PAD).set_index("player_id")

app = FastAPI(title="Marktwaarde van voetballers")


class Speler(BaseModel):
    leeftijd: float
    position: str
    foot: str = "onbekend"
    height_in_cm: float | None = None
    competitie: str = "onbekend"
    wedstrijden: int = 0
    minuten: int = 0
    goals: int = 0
    assists: int = 0
    prestaties_bekend: int = 0


@app.get("/")
def status():
    return {"status": "ok", "aantal_spelers": len(voorspellingen)}


@app.get("/spelers/{player_id}")
def opzoeken(player_id: int):
    if player_id not in voorspellingen.index:
        raise HTTPException(status_code=404, detail="Speler niet gevonden")
    waarde = voorspellingen.loc[player_id, "voorspelde_marktwaarde"]
    return {"player_id": player_id, "voorspelde_marktwaarde": float(waarde)}


@app.post("/voorspel")
def voorspel(speler: Speler):
    invoer = pd.DataFrame([speler.model_dump()])
    invoer["height_in_cm"] = pd.to_numeric(invoer["height_in_cm"])
    waarde = np.exp(model.predict(invoer))[0]
    return {"voorspelde_marktwaarde": round(float(waarde), -3)}