try:
    from ..schemas.dispatch import CandidateScore, DriverVehicleAssignmentInput
    from .ml_dispatch import build_feature_frame, score_feature_frame
except ImportError:
    from schemas.dispatch import CandidateScore, DriverVehicleAssignmentInput  # type: ignore
    from services.ml_dispatch import build_feature_frame, score_feature_frame  # type: ignore


def score_assignment(
    request_area_id: int | None,
    request_latitude: float,
    request_longitude: float,
    request_weight_kg: float | None,
    assignment: DriverVehicleAssignmentInput,
) -> CandidateScore:
    frame = build_feature_frame(
        request_area_id=request_area_id,
        request_latitude=request_latitude,
        request_longitude=request_longitude,
        request_weight_kg=request_weight_kg,
        assignments=[assignment],
    )
    artifacts = score_feature_frame(frame)
    row = artifacts.frame.iloc[0]

    reasons: list[str] = []

    if bool(row["is_active"]):
        reasons.append("active assignment")
    else:
        reasons.append("inactive assignment penalty")

    if row["same_area"] >= 1.0:
        reasons.append("same area priority")
    else:
        reasons.append("cross-area penalty")

    if row["availability_score"] >= 1.0:
        reasons.append("driver and vehicle available")
    else:
        reasons.append("availability penalty")

    if row["capacity_sufficient"] >= 1.0:
        reasons.append("capacity fit confirmed")
    else:
        reasons.append("capacity risk penalty")

    reasons.append(f"distance {float(row['distance_km']):.2f} km")
    reasons.append(f"request load {int(row['request_count'])}")
    reasons.append(f"ml probability {float(row['ml_probability']) * 100.0:.1f}%")

    return CandidateScore(
        driver_vehicle_assignment_id=assignment.driver_vehicle_assignment_id,
        driver_id=assignment.driver_id,
        vehicle_id=assignment.vehicle_id,
        score=float(round(float(row["ml_score_100"]), 2)),
        estimated_distance_km=float(round(float(row["distance_km"]), 2)),
        reason=", ".join(reasons),
    )
