import logging
import sys
import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

PROJECTMAP = Path(__file__).resolve().parent.parent
MODEL_PAD = PROJECTMAP / "models" / "model_marktwaarde.joblib"
INVOER_PAD = PROJECTMAP / "batch" / "spelers.csv"
UITVOER_PAD = PROJECTMAP / "batch" / "voorspellingen.csv"

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("batch")


def voorspel_alle_spelers(model, spelers: pd.DataFrame) -> pd.DataFrame:
    """Voorspelt per speler de marktwaarde, afgerond op duizend euro."""
    features = spelers.drop(columns=["player_id"])
    voorspelling = np.exp(model.predict(features))
    return pd.DataFrame({
        "player_id": spelers["player_id"],
        "voorspelde_marktwaarde": voorspelling.round(-3),
    })


def main() -> None:
    start = time.time()
    try:
        model = joblib.load(MODEL_PAD)
        spelers = pd.read_csv(INVOER_PAD)
    except FileNotFoundError as fout:
        logger.error("Bestand niet gevonden: %s", fout.filename)
        sys.exit(1)

    resultaat = voorspel_alle_spelers(model, spelers)
    resultaat.to_csv(UITVOER_PAD, index=False)

    duur = time.time() - start
    logger.info("Voorspellingen gemaakt voor %d spelers in %.1f seconden", len(resultaat), duur)


if __name__ == "__main__":
    main()