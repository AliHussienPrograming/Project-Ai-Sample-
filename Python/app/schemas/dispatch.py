from pydantic import BaseModel, Field


class DriverVehicleAssignmentInput(BaseModel):
    driver_vehicle_assignment_id: int
    driver_id: int
    vehicle_id: int
    area_id: int | None = None
    driver_name: str | None = None
    plate_number: str | None = None
    current_latitude: float | None = None
    current_longitude: float | None = None
    request_count: int = 0
    vehicle_capacity: float | None = None
    is_active: bool = True
    driver_status: str | None = None
    vehicle_status: str | None = None
    distance_override_km: float | None = Field(
        default=None,
        description="Optional precomputed distance from request to assignment.",
    )


class DispatchRecommendationRequest(BaseModel):
    request_area_id: int | None = None
    request_latitude: float
    request_longitude: float
    request_weight_kg: float | None = None
    assignments: list[DriverVehicleAssignmentInput]


class BatchDispatchRequestItem(BaseModel):
    request_id: int
    request_area_id: int | None = None
    request_latitude: float
    request_longitude: float
    request_weight_kg: float | None = None


class BatchDispatchRecommendationRequest(BaseModel):
    requests: list[BatchDispatchRequestItem]
    assignments: list[DriverVehicleAssignmentInput]


class CandidateScore(BaseModel):
    driver_vehicle_assignment_id: int
    driver_id: int
    vehicle_id: int
    score: float
    estimated_distance_km: float | None = None
    reason: str


class DispatchRecommendationResponse(BaseModel):
    best_driver_vehicle_assignment_id: int | None = None
    best_driver_id: int | None = None
    best_vehicle_id: int | None = None
    score: float | None = None
    reason: str
    alternatives: list[CandidateScore] = Field(default_factory=list)


class BatchDispatchRecommendationItem(BaseModel):
    request_id: int
    best_driver_vehicle_assignment_id: int | None = None
    best_driver_id: int | None = None
    best_vehicle_id: int | None = None
    score: float | None = None
    reason: str


class BatchDispatchRecommendationResponse(BaseModel):
    recommendations: list[BatchDispatchRecommendationItem] = Field(default_factory=list)


class AreaBatchRequestItem(BaseModel):
    request_id: int = Field(alias="RequestId")
    container_id: int = Field(alias="ContainerId")
    area_id: int = Field(alias="AreaId")
    container_latitude: float = Field(alias="ContainerLatitude")
    container_longitude: float = Field(alias="ContainerLongitude")


class AreaDriverInput(BaseModel):
    driver_id: int = Field(alias="DriverId")
    area_id: int = Field(alias="AreaId")
    latitude: float = Field(alias="Latitude")
    longitude: float = Field(alias="Longitude")
    current_requests_count: int = Field(alias="CurrentRequestsCount")
    is_available: bool = Field(alias="IsAvailable")


class AreaBatchAssignmentRequest(BaseModel):
    requests: list[AreaBatchRequestItem]
    drivers_by_area: dict[int, dict[int, AreaDriverInput]]


class AreaBatchAssignmentItem(BaseModel):
    request_id: int = Field(alias="RequestId")
    container_id: int = Field(alias="ContainerId")
    assigned_driver_id: int | None = Field(default=None, alias="AssignedDriverId")
    distance_meters: float | None = Field(default=None, alias="DistanceMeters")
    score: float | None = Field(default=None, alias="Score")
    driver_requests_count_after_assignment: int | None = Field(
        default=None,
        alias="DriverRequestsCountAfterAssignment",
    )
    reason: str = Field(default="", alias="Reason")


class AreaBatchAssignmentResponse(BaseModel):
    assignments: list[AreaBatchAssignmentItem] = Field(default_factory=list, alias="Assignments")
