from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import joblib
import pandas as pd

try:
    from ..schemas.energy import EnergyPredictionRequest, EnergyPredictionResponse
except ImportError:
    from schemas.energy import EnergyPredictionRequest, EnergyPredictionResponse  # type: ignore


MODEL_PATH = Path(__file__).resolve().parents[2] / "energy_model.pkl"
FEATURE_COLUMNS = [
    "OrganicWeightKg",
    "PlasticWeightKg",
    "PaperWeightKg",
    "MetalWeightKg",
    "GlassWeightKg",
    "EstimatedTotalWeightKg",
    "OtherWeightKg",
]


@lru_cache(maxsize=1)
def load_energy_model():
    if MODEL_PATH.exists():
        return joblib.load(MODEL_PATH)
    return None


def _calculate_quality_score(payload: EnergyPredictionRequest) -> float:
    total = max(payload.total_weight_kg, 1.0)
    combustible = (
        (payload.total_organic_kg * 0.28)
        + (payload.total_plastic_kg * 0.95)
        + (payload.total_paper_kg * 0.72)
        + (payload.other_weight_kg * 0.46)
    )
    penalty = (payload.total_metal_kg * 0.10) + (payload.total_glass_kg * 0.08)
    score = max(0.0, (combustible - penalty) / total)
    return min(score, 1.0)


def _predict_energy_with_model(payload: EnergyPredictionRequest) -> float:
    model = load_energy_model()
    sample = pd.DataFrame(
        [
            {
                "OrganicWeightKg": payload.total_organic_kg,
                "PlasticWeightKg": payload.total_plastic_kg,
                "PaperWeightKg": payload.total_paper_kg,
                "MetalWeightKg": payload.total_metal_kg,
                "GlassWeightKg": payload.total_glass_kg,
                "EstimatedTotalWeightKg": payload.total_weight_kg,
                "OtherWeightKg": payload.other_weight_kg,
            }
        ],
        columns=FEATURE_COLUMNS,
    )

    if model is not None:
        try:
            predicted = float(model.predict(sample)[0])
            if predicted > 0:
                return predicted
        except Exception:
            pass

    return 0.0


def predict_energy_summary(payload: EnergyPredictionRequest) -> EnergyPredictionResponse:
    total_weight = max(payload.total_weight_kg, 0.0)
    quality_score = _calculate_quality_score(payload)

    model_energy = _predict_energy_with_model(payload)
    heuristic_energy = (
        (payload.total_organic_kg * 0.22)
        + (payload.total_plastic_kg * 0.88)
        + (payload.total_paper_kg * 0.56)
        + (payload.other_weight_kg * 0.34)
        - (payload.total_metal_kg * 0.03)
        - (payload.total_glass_kg * 0.02)
    )
    heuristic_energy = max(0.0, heuristic_energy)

    blended_energy = (model_energy * 0.55) + (heuristic_energy * 0.45)
    if blended_energy <= 0:
        blended_energy = max(total_weight * 0.18, 100.0)

    effectiveness_percent = round(90.0 + (quality_score * 8.0), 2)
    effectiveness_percent = min(max(effectiveness_percent, 90.0), 98.0)

    min_required_weight = total_weight if effectiveness_percent <= 0 else round(total_weight * 100.0 / effectiveness_percent, 2)
    energy_generated = round(blended_energy, 2)

    return EnergyPredictionResponse(
        EnergyGeneratedKWh=energy_generated,
        MinRequiredWeightKg=min_required_weight,
        EffectivenessPercent=effectiveness_percent,
    )
