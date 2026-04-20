# Waste AI Service

This project exposes Python APIs that work alongside the C# system.

## APIs

- `POST /dispatch/recommend`
  - Receives request location plus `driver_vehicle_assignments`
  - Builds a feature matrix with `Pandas`
  - Normalizes candidate features with `scikit-learn`
  - Scores candidates with a cold-start ML ranking model
  - Returns the best assignment and top alternatives

## Run

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Suggested integration with C#

- Keep the C# backend as the main system
- Let C# read data from SQL Server
- Send active candidate assignments to Python
- Let Python return the best assignment

## Dispatch features

- `distance_km`
- `same_area`
- `availability_score`
- `capacity_fit`
- `fairness_score`
- `location_confidence`
- `request_count`

## Model style

The current dispatch engine is not random scoring. It is a cold-start ML-style ranking pipeline:

1. `Pandas` builds the candidate feature table.
2. `NumPy` computes vectorized distance and weighted scores.
3. `scikit-learn` normalizes request-specific features.
4. A logistic transformation converts raw ranking output into a score from `0-100`.

This gives you a professional base now, while keeping the project ready for a later trained model using historical request data.
