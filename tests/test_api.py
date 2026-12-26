import pytest
from fastapi.testclient import TestClient

from src.api import app

GELDIG = {
    "leeftijd": 24,
    "position": "Attack",
    "competitie": "BE1",
    "laatste_fee": 2000000,
    "hoogste_fee": 2000000,
    "aantal_transfers": 2,
    "dagen_sinds_transfer": 400,
    "transfer_bekend": 1,
}


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


def test_health_meldt_model_geladen(client):
    antwoord = client.get("/health")
    assert antwoord.status_code == 200
    assert antwoord.json()["model_geladen"] is True


def test_geldige_speler_geeft_positieve_waarde(client):
    # Arrange: een geldige speler (GELDIG)
    # Act
    antwoord = client.post("/voorspel", json=GELDIG)
    # Assert: geen exacte waarde, wel een positief bedrag
    assert antwoord.status_code == 200
    assert antwoord.json()["voorspelde_marktwaarde"] > 0


def test_speler_zonder_optionele_velden(client):
    antwoord = client.post("/voorspel", json={"leeftijd": 20, "position": "Defender"})
    assert antwoord.status_code == 200


@pytest.mark.parametrize("veld, waarde", [
    ("leeftijd", 80),
    ("position", "Keeper"),
    ("laatste_fee", -5),
    ("transfer_bekend", 2),
])
def test_ongeldige_invoer_geeft_422(client, veld, waarde):
    antwoord = client.post("/voorspel", json={**GELDIG, veld: waarde})
    assert antwoord.status_code == 422


def test_onbekende_speler_geeft_404(client):
    assert client.get("/spelers/-1").status_code == 404