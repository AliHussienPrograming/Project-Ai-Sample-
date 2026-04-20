from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler

try:
    from ..schemas.dispatch import DriverVehicleAssignmentInput
except ImportError:
    from schemas.dispatch import DriverVehicleAssignmentInput  # type: ignore


AVAILABLE_STATUSES = {"", "1", "active", "available", "ready"}


@dataclass(slots=True)
class DispatchModelArtifacts:
    frame: pd.DataFrame
    weighted_scores: np.ndarray
    probabilities: np.ndarray


def _normalize_status(value: str | None) -> str:
    if value is None:
        return ""
    return value.strip().lower()


def _haversine_series(
    request_latitude: float,
    request_longitude: float,
    latitudes: pd.Series,
    longitudes: pd.Series,
) -> pd.Series:
    radius_km = 6371.0

    lat1 = np.radians(request_latitude)
    lon1 = np.radians(request_longitude)
    lat2 = np.radians(latitudes.astype(float))
    lon2 = np.radians(longitudes.astype(float))

    d_lat = lat2 - lat1
    d_lon = lon2 - lon1

    a = np.sin(d_lat / 2.0) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin(d_lon / 2.0) ** 2
    c = 2.0 * np.arcsin(np.sqrt(a))
    return pd.Series(radius_km * c, index=latitudes.index, dtype="float64")


def build_feature_frame(
    request_area_id: int | None,
    request_latitude: float,
    request_longitude: float,
    request_weight_kg: float | None,
    assignments: list[DriverVehicleAssignmentInput],
) -> pd.DataFrame:
    rows: list[dict[str, object]] = []

    for assignment in assignments:
        rows.append(
            {
                "driver_vehicle_assignment_id": assignment.driver_vehicle_assignment_id,
                "driver_id": assignment.driver_id,
                "vehicle_id": assignment.vehicle_id,
                "area_id": assignment.area_id,
                "driver_name": assignment.driver_name,
                "plate_number": assignment.plate_number,
                "current_latitude": assignment.current_latitude,
                "current_longitude": assignment.current_longitude,
                "request_count": max(assignment.request_count, 0),
                "vehicle_capacity": assignment.vehicle_capacity,
                "is_active": bool(assignment.is_active),
                "driver_status": _normalize_status(assignment.driver_status),
                "vehicle_status": _normalize_status(assignment.vehicle_status),
                "distance_override_km": assignment.distance_override_km,
            }
        )

    frame = pd.DataFrame(rows)
    if frame.empty:
        return frame

    frame["driver_available"] = frame["driver_status"].isin(AVAILABLE_STATUSES).astype(float)
    frame["vehicle_available"] = frame["vehicle_status"].isin(AVAILABLE_STATUSES).astype(float)
    frame["same_area"] = (
        1.0
        if request_area_id is None
        else (frame["area_id"].fillna(-1).astype(float) == float(request_area_id)).astype(float)
    )

    frame["location_known"] = (
        frame["current_latitude"].notna() & frame["current_longitude"].notna()
    ).astype(float)

    frame["distance_km"] = frame["distance_override_km"].astype("float64")
    missing_distance_mask = frame["distance_km"].isna() & frame["location_known"].eq(1.0)
    if missing_distance_mask.any():
        frame.loc[missing_distance_mask, "distance_km"] = _haversine_series(
            request_latitude=request_latitude,
            request_longitude=request_longitude,
            latitudes=frame.loc[missing_distance_mask, "current_latitude"],
            longitudes=frame.loc[missing_distance_mask, "current_longitude"],
        )

    frame["distance_km"] = frame["distance_km"].fillna(frame["distance_km"].max(skipna=True))
    if frame["distance_km"].isna().all():
        frame["distance_km"] = 999.0
    else:
        frame["distance_km"] = frame["distance_km"].fillna(999.0)

    if request_weight_kg is None or request_weight_kg <= 0:
        frame["capacity_ratio"] = 1.0
        frame["capacity_sufficient"] = 1.0
    else:
        frame["capacity_ratio"] = (
            frame["vehicle_capacity"].astype("float64").fillna(0.0) / float(request_weight_kg)
        )
        frame["capacity_sufficient"] = (frame["capacity_ratio"] >= 1.0).astype(float)

    frame["capacity_fit"] = frame["capacity_ratio"].clip(lower=0.0, upper=1.5) / 1.5
    frame["capacity_fit"] = frame["capacity_fit"].fillna(0.0)

    scaler = MinMaxScaler()
    frame["proximity_score"] = 1.0
    frame["fairness_score"] = 1.0

    if len(frame) > 1:
        frame["proximity_score"] = 1.0 - scaler.fit_transform(frame[["distance_km"]]).reshape(-1)
        frame["fairness_score"] = 1.0 - scaler.fit_transform(frame[["request_count"]]).reshape(-1)
    else:
        frame["proximity_score"] = np.where(frame["distance_km"] <= 3.0, 1.0, 0.55)
        frame["fairness_score"] = np.where(frame["request_count"] <= 2, 1.0, 0.65)

    frame["availability_score"] = (
        frame["is_active"].astype(float)
        * frame["driver_available"]
        * frame["vehicle_available"]
    )

    frame["load_pressure"] = np.clip(frame["request_count"].astype(float) / 10.0, 0.0, 1.0)
    frame["location_confidence"] = frame["location_known"]

    return frame


def score_feature_frame(frame: pd.DataFrame) -> DispatchModelArtifacts:
    if frame.empty:
        return DispatchModelArtifacts(frame=frame, weighted_scores=np.array([]), probabilities=np.array([]))

    feature_columns = [
        "proximity_score",
        "same_area",
        "availability_score",
        "capacity_fit",
        "fairness_score",
        "location_confidence",
    ]
    weights = np.array([0.34, 0.18, 0.20, 0.14, 0.09, 0.05], dtype="float64")

    feature_matrix = frame[feature_columns].astype("float64").to_numpy()
    weighted_scores = feature_matrix @ weights

    penalties = (
        np.where(frame["is_active"].to_numpy(dtype=bool), 0.0, 0.85)
        + np.where(frame["driver_available"].to_numpy() >= 1.0, 0.0, 0.55)
        + np.where(frame["vehicle_available"].to_numpy() >= 1.0, 0.0, 0.55)
        + np.where(frame["capacity_sufficient"].to_numpy() >= 1.0, 0.0, 0.45)
        + (frame["load_pressure"].to_numpy(dtype="float64") * 0.35)
    )

    raw_scores = weighted_scores - penalties
    probabilities = 1.0 / (1.0 + np.exp(-4.0 * raw_scores))

    frame["ml_raw_score"] = raw_scores
    frame["ml_probability"] = probabilities
    frame["ml_score_100"] = np.round(probabilities * 100.0, 2)

    return DispatchModelArtifacts(
        frame=frame,
        weighted_scores=weighted_scores,
        probabilities=probabilities,
    )
