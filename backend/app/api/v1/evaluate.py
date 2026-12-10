from fastapi import APIRouter, Depends
from app.schemas.evaluation import EvaluationRequest, EvaluationReport
from app.services.evaluation_service import EvaluationService
from app.dependencies import get_evaluation_service

router = APIRouter(prefix="/evaluate", tags=["Evaluation"])

@router.post("", response_model=EvaluationReport)
async def evaluate(
    request: EvaluationRequest,
    service: EvaluationService = Depends(get_evaluation_service),
) -> EvaluationReport:
    return await service.evaluate(request)
