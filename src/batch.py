import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

PROJECTMAP = Path(__file__).resolve().parent.parent
MODEL_PAD = PROJECTMAP / "models" / "model_marktwaarde.joblib"
INVOER_PAD = PROJECTMAP / "batch" / "spelers.csv"
UITVOER_PAD = PROJECTMAP / "batch" / "voorspellingen.csv"


def main():
    start = time.time()

    model = joblib.load(MODEL_PAD)
    spelers = pd.read_csv(INVOER_PAD)

    features = spelers.drop(columns=["player_id"])
    voorspelling = np.exp(model.predict(features))

    resultaat = pd.DataFrame({
        "player_id": spelers["player_id"],
        "voorspelde_marktwaarde": voorspelling.round(-3)
    })
    resultaat.to_csv(UITVOER_PAD, index=False)

    duur = time.time() - start
    print(f"Voorspellingen gemaakt voor {len(resultaat)} spelers in {duur:.1f} seconden")


if __name__ == "__main__":
    main()