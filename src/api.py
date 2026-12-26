import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal

import joblib
import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

PROJECTMAP = Path(__file__).resolve().parent.parent
MODEL_PAD = PROJECTMAP / "models" / "model_marktwaarde.joblib"
VOORSPELLINGEN_PAD = PROJECTMAP / "batch" / "voorspellingen.csv"

toestand = {}


@asynccontextmanager
async def levensduur(app: FastAPI):
    """Laadt het model en de voorspellingen één keer, bij het opstarten."""
    toestand["model"] = joblib.load(MODEL_PAD)
    toestand["voorspellingen"] = pd.read_csv(VOORSPELLINGEN_PAD).set_index("player_id")
    yield
    toestand.clear()


app = FastAPI(title="Marktwaarde van voetballers", lifespan=levensduur)


class Speler(BaseModel):
    """De features van één speler, zoals het model ze verwacht."""

    leeftijd: float = Field(ge=15, le=45)
    position: Literal["Goalkeeper", "Defender", "Midfield", "Attack"]
    foot: Literal["right", "left", "both", "onbekend"] = "onbekend"
    height_in_cm: float | None = Field(default=None, ge=150, le=210)
    competitie: str = "onbekend"
    wedstrijden: int = Field(default=0, ge=0)
    minuten: int = Field(default=0, ge=0)
    goals: int = Field(default=0, ge=0)
    assists: int = Field(default=0, ge=0)
    prestaties_bekend: Literal[0, 1] = 0
    laatste_fee: float = Field(default=0, ge=0)
    hoogste_fee: float = Field(default=0, ge=0)
    aantal_transfers: int = Field(default=0, ge=0)
    dagen_sinds_transfer: float | None = Field(default=None, ge=0)
    transfer_bekend: Literal[0, 1] = 0


class Voorspelling(BaseModel):
    """Wat de API teruggeeft."""

    voorspelde_marktwaarde: float


@app.get("/health")
def health() -> dict:
    """Leeft de service, is het model geladen en welke versie draait er?"""
    return {
        "status": "ok",
        "model_geladen": "model" in toestand,
        "versie": os.environ.get("APP_VERSIE", "onbekend"),
    }


@app.get(
    "/spelers/{player_id}",
    response_model=Voorspelling,
    responses={404: {"description": "Speler niet gevonden"}},
)
def opzoeken(player_id: int) -> Voorspelling:
    """Geeft de voorspelling uit de dagelijkse batch voor een gekende speler."""
    voorspellingen = toestand["voorspellingen"]
    if player_id not in voorspellingen.index:
        raise HTTPException(status_code=404, detail="Speler niet gevonden")
    waarde = voorspellingen.loc[player_id, "voorspelde_marktwaarde"]
    return Voorspelling(voorspelde_marktwaarde=float(waarde))


@app.post("/voorspel", response_model=Voorspelling)
def voorspel(speler: Speler) -> Voorspelling:
    """Voorspelt de marktwaarde van een speler die niet in de batch zit."""
    invoer = pd.DataFrame([speler.model_dump()])
    # Lege waarden worden NaN, zodat het model ze invult met de mediaan.
    for kolom in ["height_in_cm", "dagen_sinds_transfer"]:
        invoer[kolom] = pd.to_numeric(invoer[kolom])
    waarde = np.exp(toestand["model"].predict(invoer))[0]
    return Voorspelling(voorspelde_marktwaarde=round(float(waarde), -3))