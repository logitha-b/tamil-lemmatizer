from fastapi import APIRouter, Depends
from app.schemas.training import TrainingRequest, TrainingResponse
from app.services.training_service import TrainingService
from app.dependencies import get_training_service

router = APIRouter(prefix="/train", tags=["Training"])

@router.post("", response_model=TrainingResponse)
async def run_training(
    request: TrainingRequest,
    service: TrainingService = Depends(get_training_service),
) -> TrainingResponse:
    return await service.run_training(request)
