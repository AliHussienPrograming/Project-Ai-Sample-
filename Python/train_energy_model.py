from __future__ import annotations

from dataclasses import dataclass

import joblib
import numpy as np
import pandas as pd
from catboost import CatBoostRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split


MODEL_PATH = "energy_model.pkl"
RANDOM_SEED = 42
ROW_COUNT = 1200

FEATURE_COLUMNS = [
    "TotalOrganicKg",
    "TotalPlasticKg",
    "TotalPaperKg",
    "TotalMetalKg",
    "TotalGlassKg",
    "TotalWeightKg",
    "OtherWeightKg",
]

PREDICTION_INPUT_COLUMNS = [
    "TotalOrganicKg",
    "TotalPlasticKg",
    "TotalPaperKg",
    "TotalMetalKg",
    "TotalGlassKg",
    "TotalWeightKg",
]

TARGET_COLUMN = "EnergyKwh"


@dataclass
class TrainingArtifacts:
    model: CatBoostRegressor
    train_df: pd.DataFrame
    test_df: pd.DataFrame
    metrics: dict[str, float]


def generate_synthetic_dataset(row_count: int = ROW_COUNT, seed: int = RANDOM_SEED) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    total_weight = rng.uniform(3_000, 45_000, size=row_count)

    composition = rng.dirichlet(alpha=[5.5, 2.0, 1.8, 0.8, 0.7, 1.1], size=row_count)

    organic_ratio = composition[:, 0]
    plastic_ratio = composition[:, 1]
    paper_ratio = composition[:, 2]
    metal_ratio = composition[:, 3]
    glass_ratio = composition[:, 4]
    other_ratio = composition[:, 5]

    organic_kg = total_weight * organic_ratio
    plastic_kg = total_weight * plastic_ratio
    paper_kg = total_weight * paper_ratio
    metal_kg = total_weight * metal_ratio
    glass_kg = total_weight * glass_ratio
    other_kg = total_weight * other_ratio

    recyclable_penalty = (metal_kg * 0.05) + (glass_kg * 0.03)
    combustible_gain = (
        (organic_kg * 0.42)
        + (plastic_kg * 1.85)
        + (paper_kg * 1.12)
        + (other_kg * 0.67)
        + (metal_kg * 0.08)
        + (glass_kg * 0.04)
    )

    scale_bonus = np.log1p(total_weight) * 18
    organic_moisture_penalty = np.sqrt(organic_kg) * 1.8
    interaction_bonus = ((plastic_kg * paper_kg) / np.maximum(total_weight, 1)) * 0.012

    noise = rng.normal(loc=0.0, scale=95.0, size=row_count)

    energy_kwh = (
        combustible_gain
        + scale_bonus
        + interaction_bonus
        - recyclable_penalty
        - organic_moisture_penalty
        + noise
    )
    energy_kwh = np.clip(energy_kwh, a_min=50, a_max=None)

    df = pd.DataFrame(
        {
            "TotalOrganicKg": np.round(organic_kg, 2),
            "TotalPlasticKg": np.round(plastic_kg, 2),
            "TotalPaperKg": np.round(paper_kg, 2),
            "TotalMetalKg": np.round(metal_kg, 2),
            "TotalGlassKg": np.round(glass_kg, 2),
            "TotalWeightKg": np.round(total_weight, 2),
            "OtherWeightKg": np.round(other_kg, 2),
            "EnergyKwh": np.round(energy_kwh, 2),
        }
    )

    return df


def train_model(df: pd.DataFrame, seed: int = RANDOM_SEED) -> TrainingArtifacts:
    x = df[FEATURE_COLUMNS]
    y = df[TARGET_COLUMN]

    x_train, x_test, y_train, y_test = train_test_split(
        x,
        y,
        test_size=0.20,
        random_state=seed,
    )

    model = CatBoostRegressor(
        iterations=350,
        learning_rate=0.06,
        depth=6,
        loss_function="RMSE",
        eval_metric="RMSE",
        random_seed=seed,
        verbose=False,
    )

    model.fit(x_train, y_train)

    predictions = model.predict(x_test)

    metrics = {
        "MAE": float(mean_absolute_error(y_test, predictions)),
        "RMSE": float(np.sqrt(mean_squared_error(y_test, predictions))),
        "R2": float(r2_score(y_test, predictions)),
    }

    return TrainingArtifacts(
        model=model,
        train_df=pd.concat([x_train, y_train], axis=1),
        test_df=pd.concat([x_test, y_test], axis=1),
        metrics=metrics,
    )


def save_model(model: CatBoostRegressor, model_path: str = MODEL_PATH) -> None:
    joblib.dump(model, model_path)


def load_model(model_path: str = MODEL_PATH) -> CatBoostRegressor:
    return joblib.load(model_path)


def predict_energy(
    TotalOrganicKg: float,
    TotalPlasticKg: float,
    TotalPaperKg: float,
    TotalMetalKg: float,
    TotalGlassKg: float,
    TotalWeightKg: float,
    model: CatBoostRegressor | None = None,
) -> float:
    if model is None:
        model = load_model()

    inferred_other_weight = max(
        0.0,
        TotalWeightKg
        - (
            TotalOrganicKg
            + TotalPlasticKg
            + TotalPaperKg
            + TotalMetalKg
            + TotalGlassKg
        ),
    )

    sample = pd.DataFrame(
        [
            {
                "TotalOrganicKg": TotalOrganicKg,
                "TotalPlasticKg": TotalPlasticKg,
                "TotalPaperKg": TotalPaperKg,
                "TotalMetalKg": TotalMetalKg,
                "TotalGlassKg": TotalGlassKg,
                "TotalWeightKg": TotalWeightKg,
                "OtherWeightKg": inferred_other_weight,
            }
        ],
        columns=FEATURE_COLUMNS,
    )

    predicted_energy_kwh = float(model.predict(sample)[0])
    return round(predicted_energy_kwh, 2)


def print_training_report(df: pd.DataFrame, artifacts: TrainingArtifacts) -> None:
    print("\n===== Waste-to-Energy Training Report =====")
    print(f"Dataset rows: {len(df)}")
    print(f"Train rows : {len(artifacts.train_df)}")
    print(f"Test rows  : {len(artifacts.test_df)}")
    print("\nMetrics")
    print(f"MAE  : {artifacts.metrics['MAE']:.4f}")
    print(f"RMSE : {artifacts.metrics['RMSE']:.4f}")
    print(f"R2   : {artifacts.metrics['R2']:.4f}")


def main() -> None:
    print("Generating synthetic dataset...")
    dataset = generate_synthetic_dataset()

    print("Training CatBoostRegressor...")
    artifacts = train_model(dataset)

    print_training_report(dataset, artifacts)

    print(f"\nSaving model to {MODEL_PATH} ...")
    save_model(artifacts.model, MODEL_PATH)

    demo_prediction = predict_energy(
        TotalOrganicKg=11_000,
        TotalPlasticKg=3_500,
        TotalPaperKg=2_800,
        TotalMetalKg=900,
        TotalGlassKg=700,
        TotalWeightKg=20_000,
        model=artifacts.model,
    )

    print("\nSample prediction")
    print(f"predicted_energy_kwh = {demo_prediction}")


if __name__ == "__main__":
    main()
