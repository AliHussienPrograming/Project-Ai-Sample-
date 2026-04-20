from __future__ import annotations

from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from catboost import CatBoostRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split


DATASET_PATH = Path(r"C:\Users\alihu\Downloads\waste_batches_dataset_v2.xlsx")
SHEET_NAME = "Waste_Batches"
MODEL_PATH = Path("energy_model.pkl")
RANDOM_SEED = 42

FEATURE_COLUMNS = [
    "OrganicWeightKg",
    "PlasticWeightKg",
    "PaperWeightKg",
    "MetalWeightKg",
    "GlassWeightKg",
    "EstimatedTotalWeightKg",
    "OtherWeightKg",
]

DERIVED_TARGET_COLUMN = "EnergyKwh"


def load_dataset(dataset_path: Path = DATASET_PATH, sheet_name: str = SHEET_NAME) -> pd.DataFrame:
    if not dataset_path.exists():
        raise FileNotFoundError(f"Dataset not found: {dataset_path}")

    df = pd.read_excel(dataset_path, sheet_name=sheet_name)
    return df


def validate_dataset(df: pd.DataFrame) -> None:
    missing_columns = [column for column in FEATURE_COLUMNS if column not in df.columns]
    if missing_columns:
        raise ValueError(f"Missing required feature columns: {missing_columns}")


def derive_energy_target(df: pd.DataFrame, seed: int = RANDOM_SEED) -> pd.DataFrame:
    """
    This dataset does not contain a real EnergyKwh label.
    We derive a baseline target using a waste-to-energy heuristic so we can
    train and validate the ML pipeline until real labeled energy data is available.
    """
    rng = np.random.default_rng(seed)

    organic = df["OrganicWeightKg"].astype(float)
    plastic = df["PlasticWeightKg"].astype(float)
    paper = df["PaperWeightKg"].astype(float)
    metal = df["MetalWeightKg"].astype(float)
    glass = df["GlassWeightKg"].astype(float)
    other = df["OtherWeightKg"].astype(float)
    total = df["EstimatedTotalWeightKg"].astype(float)

    combustible_component = (
        (organic * 0.38)
        + (plastic * 1.95)
        + (paper * 1.08)
        + (other * 0.64)
    )

    non_combustible_penalty = (metal * 0.04) + (glass * 0.03)
    scale_effect = np.log1p(total) * 22.0
    seasonal_effect = ((df["Month"].astype(float) % 12) / 12.0) * 35.0 if "Month" in df.columns else 0.0
    noise = rng.normal(loc=0.0, scale=120.0, size=len(df))

    energy_kwh = combustible_component + scale_effect + seasonal_effect - non_combustible_penalty + noise
    energy_kwh = np.clip(energy_kwh, a_min=100.0, a_max=None)

    result = df.copy()
    result[DERIVED_TARGET_COLUMN] = np.round(energy_kwh, 2)
    return result


def train_model(df: pd.DataFrame) -> tuple[CatBoostRegressor, pd.DataFrame, pd.DataFrame, np.ndarray, np.ndarray]:
    x = df[FEATURE_COLUMNS]
    y = df[DERIVED_TARGET_COLUMN]

    x_train, x_test, y_train, y_test = train_test_split(
        x,
        y,
        test_size=0.20,
        random_state=RANDOM_SEED,
    )

    model = CatBoostRegressor(
        iterations=400,
        depth=6,
        learning_rate=0.05,
        loss_function="RMSE",
        eval_metric="RMSE",
        random_seed=RANDOM_SEED,
        verbose=False,
    )

    model.fit(x_train, y_train)
    predictions = model.predict(x_test)
    return model, x_test, y_test, predictions, x_train


def evaluate_model(y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, float]:
    return {
        "MAE": float(mean_absolute_error(y_true, y_pred)),
        "RMSE": float(np.sqrt(mean_squared_error(y_true, y_pred))),
        "R2": float(r2_score(y_true, y_pred)),
    }


def save_model(model: CatBoostRegressor, model_path: Path = MODEL_PATH) -> None:
    joblib.dump(model, model_path)


def predict_energy(
    OrganicWeightKg: float,
    PlasticWeightKg: float,
    PaperWeightKg: float,
    MetalWeightKg: float,
    GlassWeightKg: float,
    EstimatedTotalWeightKg: float,
    OtherWeightKg: float,
    model: CatBoostRegressor | None = None,
) -> float:
    if model is None:
        model = joblib.load(MODEL_PATH)

    sample = pd.DataFrame(
        [
            {
                "OrganicWeightKg": OrganicWeightKg,
                "PlasticWeightKg": PlasticWeightKg,
                "PaperWeightKg": PaperWeightKg,
                "MetalWeightKg": MetalWeightKg,
                "GlassWeightKg": GlassWeightKg,
                "EstimatedTotalWeightKg": EstimatedTotalWeightKg,
                "OtherWeightKg": OtherWeightKg,
            }
        ]
    )

    prediction = float(model.predict(sample)[0])
    return round(prediction, 2)


def main() -> None:
    print("Loading Excel dataset...")
    raw_df = load_dataset()
    validate_dataset(raw_df)

    print(f"Dataset rows: {len(raw_df)}")
    print("Deriving baseline EnergyKwh target because the Excel file has no real target column...")
    df = derive_energy_target(raw_df)

    print("Training CatBoostRegressor...")
    model, x_test, y_test, predictions, x_train = train_model(df)

    metrics = evaluate_model(y_test.to_numpy(), predictions)

    print("\n===== Training Results =====")
    print(f"Train rows: {len(x_train)}")
    print(f"Test rows : {len(x_test)}")
    print(f"MAE       : {metrics['MAE']:.4f}")
    print(f"RMSE      : {metrics['RMSE']:.4f}")
    print(f"R2 Score  : {metrics['R2']:.4f}")

    save_model(model)
    print(f"\nModel saved to: {MODEL_PATH.resolve()}")

    sample_prediction = predict_energy(
        OrganicWeightKg=87511,
        PlasticWeightKg=33176,
        PaperWeightKg=23777,
        MetalWeightKg=8359,
        GlassWeightKg=10370,
        EstimatedTotalWeightKg=184802,
        OtherWeightKg=21609,
        model=model,
    )
    print(f"Sample predicted_energy_kwh: {sample_prediction}")


if __name__ == "__main__":
    main()
