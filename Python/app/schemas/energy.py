from pydantic import BaseModel, Field


class EnergyPredictionRequest(BaseModel):
    total_organic_kg: float = Field(alias="TotalOrganicKg")
    total_plastic_kg: float = Field(alias="TotalPlasticKg")
    total_paper_kg: float = Field(alias="TotalPaperKg")
    total_metal_kg: float = Field(alias="TotalMetalKg")
    total_glass_kg: float = Field(alias="TotalGlassKg")
    total_weight_kg: float = Field(alias="TotalWeightKg")
    other_weight_kg: float = Field(alias="OtherWeightKg")
    governorate_name: str | None = Field(default=None, alias="GovernorateName")


class EnergyPredictionResponse(BaseModel):
    energy_generated_kwh: float = Field(alias="EnergyGeneratedKWh")
    min_required_weight_kg: float = Field(alias="MinRequiredWeightKg")
    effectiveness_percent: float = Field(alias="EffectivenessPercent")
