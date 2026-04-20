try:
    from ..schemas.dispatch import (
        AreaBatchAssignmentItem,
        AreaBatchAssignmentRequest,
        AreaBatchAssignmentResponse,
        BatchDispatchRecommendationItem,
        BatchDispatchRecommendationRequest,
        BatchDispatchRecommendationResponse,
        CandidateScore,
        DispatchRecommendationRequest,
        DispatchRecommendationResponse,
    )
    from .ml_dispatch import build_feature_frame, score_feature_frame
except ImportError:
    from schemas.dispatch import (  # type: ignore
        AreaBatchAssignmentItem,
        AreaBatchAssignmentRequest,
        AreaBatchAssignmentResponse,
        BatchDispatchRecommendationItem,
        BatchDispatchRecommendationRequest,
        BatchDispatchRecommendationResponse,
        CandidateScore,
        DispatchRecommendationRequest,
        DispatchRecommendationResponse,
    )
    from services.ml_dispatch import build_feature_frame, score_feature_frame  # type: ignore

from copy import deepcopy
from math import asin, cos, radians, sin, sqrt


def recommend_best_assignment(
    payload: DispatchRecommendationRequest,
) -> DispatchRecommendationResponse:
    frame = build_feature_frame(
        request_area_id=payload.request_area_id,
        request_latitude=payload.request_latitude,
        request_longitude=payload.request_longitude,
        request_weight_kg=payload.request_weight_kg,
        assignments=payload.assignments,
    )
    artifacts = score_feature_frame(frame)

    if artifacts.frame.empty:
        return DispatchRecommendationResponse(
            reason="No assignments were provided.",
            alternatives=[],
        )

    ranked = artifacts.frame.sort_values(
        by=["ml_score_100", "proximity_score", "fairness_score"],
        ascending=[False, False, False],
    )

    candidates: list[CandidateScore] = []
    for row in ranked.itertuples(index=False):
        reasons = [
            "ml ranking",
            f"probability {float(row.ml_probability) * 100.0:.1f}%",
            f"distance {float(row.distance_km):.2f} km",
            f"load {int(row.request_count)}",
            "same area" if float(row.same_area) >= 1.0 else "cross area",
            "available" if float(row.availability_score) >= 1.0 else "availability penalty",
            "capacity ok" if float(row.capacity_sufficient) >= 1.0 else "capacity penalty",
        ]
        candidates.append(
            CandidateScore(
                driver_vehicle_assignment_id=int(row.driver_vehicle_assignment_id),
                driver_id=int(row.driver_id),
                vehicle_id=int(row.vehicle_id),
                score=float(round(float(row.ml_score_100), 2)),
                estimated_distance_km=float(round(float(row.distance_km), 2)),
                reason=", ".join(reasons),
            )
        )

    best = candidates[0]

    return DispatchRecommendationResponse(
        best_driver_vehicle_assignment_id=best.driver_vehicle_assignment_id,
        best_driver_id=best.driver_id,
        best_vehicle_id=best.vehicle_id,
        score=best.score,
        reason=best.reason,
        alternatives=candidates[:3],
    )


def recommend_batch_assignments(
    payload: BatchDispatchRecommendationRequest,
) -> BatchDispatchRecommendationResponse:
    available_assignments = list(payload.assignments)
    recommendations: list[BatchDispatchRecommendationItem] = []

    for request in payload.requests:
        same_area_assignments = [
            assignment
            for assignment in available_assignments
            if request.request_area_id is None or assignment.area_id == request.request_area_id
        ]

        scoped_assignments = same_area_assignments if same_area_assignments else available_assignments

        if not scoped_assignments:
            recommendations.append(
                BatchDispatchRecommendationItem(
                    request_id=request.request_id,
                    reason="No assignment was provided to the AI service."
                )
            )
            continue

        result = recommend_best_assignment(
            DispatchRecommendationRequest(
                request_area_id=request.request_area_id,
                request_latitude=request.request_latitude,
                request_longitude=request.request_longitude,
                request_weight_kg=request.request_weight_kg,
                assignments=scoped_assignments,
            )
        )

        recommendations.append(
            BatchDispatchRecommendationItem(
                request_id=request.request_id,
                best_driver_vehicle_assignment_id=result.best_driver_vehicle_assignment_id,
                best_driver_id=result.best_driver_id,
                best_vehicle_id=result.best_vehicle_id,
                score=result.score,
                reason=result.reason,
            )
        )

    return BatchDispatchRecommendationResponse(recommendations=recommendations)


def assign_requests_by_area_batch(
    payload: AreaBatchAssignmentRequest,
) -> AreaBatchAssignmentResponse:
    working_drivers_by_area = deepcopy(payload.drivers_by_area)
    assignments: list[AreaBatchAssignmentItem] = []

    for request in payload.requests:
        area_drivers = working_drivers_by_area.get(request.area_id, {})
        candidate_drivers = [
            driver
            for driver in area_drivers.values()
            if driver.is_available
        ]

        if not candidate_drivers:
            assignments.append(
                AreaBatchAssignmentItem(
                    RequestId=request.request_id,
                    ContainerId=request.container_id,
                    AssignedDriverId=None,
                    DistanceMeters=None,
                    Score=None,
                    DriverRequestsCountAfterAssignment=None,
                    Reason="No available driver in the request area.",
                )
            )
            continue

        best_driver = None
        best_distance_meters = None
        best_score = None

        for driver in candidate_drivers:
            distance_meters = haversine_distance_meters(
                driver.latitude,
                driver.longitude,
                request.container_latitude,
                request.container_longitude,
            )
            score = distance_meters + ((driver.current_requests_count ** 2) * 100)

            if best_score is None or score < best_score:
                best_driver = driver
                best_distance_meters = distance_meters
                best_score = score

        if best_driver is None or best_distance_meters is None or best_score is None:
            assignments.append(
                AreaBatchAssignmentItem(
                    RequestId=request.request_id,
                    ContainerId=request.container_id,
                    AssignedDriverId=None,
                    DistanceMeters=None,
                    Score=None,
                    DriverRequestsCountAfterAssignment=None,
                    Reason="No driver could be selected.",
                )
            )
            continue

        best_driver.current_requests_count += 1

        assignments.append(
            AreaBatchAssignmentItem(
                RequestId=request.request_id,
                ContainerId=request.container_id,
                AssignedDriverId=best_driver.driver_id,
                DistanceMeters=round(best_distance_meters, 2),
                Score=round(best_score, 2),
                DriverRequestsCountAfterAssignment=best_driver.current_requests_count,
                Reason="Assigned from same AreaId with cumulative batch update.",
            )
        )

    return AreaBatchAssignmentResponse(Assignments=assignments)


def haversine_distance_meters(
    from_latitude: float,
    from_longitude: float,
    to_latitude: float,
    to_longitude: float,
) -> float:
    earth_radius_meters = 6_371_000.0
    lat1 = radians(from_latitude)
    lon1 = radians(from_longitude)
    lat2 = radians(to_latitude)
    lon2 = radians(to_longitude)

    delta_lat = lat2 - lat1
    delta_lon = lon2 - lon1
    a = (
        sin(delta_lat / 2) ** 2
        + cos(lat1) * cos(lat2) * sin(delta_lon / 2) ** 2
    )
    c = 2 * asin(sqrt(a))
    return earth_radius_meters * c
