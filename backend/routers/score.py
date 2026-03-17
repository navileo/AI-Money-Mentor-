from fastapi import APIRouter
from pydantic import BaseModel
from services.ai import compute_health_score

router = APIRouter()

class HealthScoreInput(BaseModel):
    emergency_months: int
    has_term_insurance: bool
    has_health_insurance: bool
    num_asset_classes: int
    emi_to_income_pct: int
    uses_80c: bool
    uses_nps: bool
    age: int
    has_retirement_fund: bool

@router.post("/score")
async def get_health_score(data: HealthScoreInput):
    result = compute_health_score(data.dict())
    return result
