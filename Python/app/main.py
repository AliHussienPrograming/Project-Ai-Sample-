from fastapi import FastAPI

try:
    from .schemas.dispatch import (
        AreaBatchAssignmentRequest,
        AreaBatchAssignmentResponse,
        BatchDispatchRecommendationRequest,
        BatchDispatchRecommendationResponse,
        DispatchRecommendationRequest,
        DispatchRecommendationResponse,
    )
    from .schemas.energy import (
        EnergyPredictionRequest,
        EnergyPredictionResponse,
    )
    from .services.dispatch_service import (
        assign_requests_by_area_batch,
        recommend_batch_assignments,
        recommend_best_assignment,
    )
    from .services.energy_service import predict_energy_summary
except ImportError:
    from schemas.dispatch import (  # type: ignore
        AreaBatchAssignmentRequest,
        AreaBatchAssignmentResponse,
        BatchDispatchRecommendationRequest,
        BatchDispatchRecommendationResponse,
        DispatchRecommendationRequest,
        DispatchRecommendationResponse,
    )
    from schemas.energy import (  # type: ignore
        EnergyPredictionRequest,
        EnergyPredictionResponse,
    )
    from services.dispatch_service import (  # type: ignore
        assign_requests_by_area_batch,
        recommend_batch_assignments,
        recommend_best_assignment,
    )
    from services.energy_service import predict_energy_summary  # type: ignore


app = FastAPI(
    title="Waste AI Service",
    version="1.0.0",
    description="Python service for dispatch recommendation and waste analytics.",
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/dispatch/recommend", response_model=DispatchRecommendationResponse)
def dispatch_recommend(
    payload: DispatchRecommendationRequest,
) -> DispatchRecommendationResponse:
    return recommend_best_assignment(payload)


@app.post("/dispatch/recommend-batch", response_model=BatchDispatchRecommendationResponse)
def dispatch_recommend_batch(
    payload: BatchDispatchRecommendationRequest,
) -> BatchDispatchRecommendationResponse:
    return recommend_batch_assignments(payload)


@app.post("/dispatch/assign-by-area-batch", response_model=AreaBatchAssignmentResponse)
def dispatch_assign_by_area_batch(
    payload: AreaBatchAssignmentRequest,
) -> AreaBatchAssignmentResponse:
    return assign_requests_by_area_batch(payload)


@app.post("/energy/predict", response_model=EnergyPredictionResponse)
def energy_predict(
    payload: EnergyPredictionRequest,
) -> EnergyPredictionResponse:
    return predict_energy_summary(payload)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=False)
