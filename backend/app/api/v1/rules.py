import uuid
from fastapi import APIRouter, Depends, HTTPException, status, Query
from app.schemas.rule import RuleCreate, RuleRead, RuleUpdate
from app.repositories.rule_repository import RuleRepository
from app.models.transformation_rule import TransformationRule
from app.dependencies import get_rule_repo

router = APIRouter(prefix="/rules", tags=["Rules"])

@router.get("", response_model=list[RuleRead])
async def list_rules(
    rule_type: str | None = Query(default=None),
    active_only: bool = Query(default=True),
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
    repo: RuleRepository = Depends(get_rule_repo),
) -> list[RuleRead]:
    filters: dict = {}
    if active_only:
        filters["active"] = True
    if rule_type:
        filters["rule_type"] = rule_type
    rules = await repo.get_all(offset=offset, limit=limit, filters=filters)
    return [RuleRead.model_validate(r) for r in rules]

@router.get("/{rule_id}", response_model=RuleRead)
async def get_rule(rule_id: uuid.UUID, repo: RuleRepository = Depends(get_rule_repo)) -> RuleRead:
    rule = await repo.get_by_id(rule_id)
    if not rule:
        raise HTTPException(status_code=404, detail="Rule not found")
    return RuleRead.model_validate(rule)

@router.post("", response_model=RuleRead, status_code=status.HTTP_201_CREATED)
async def create_rule(request: RuleCreate, repo: RuleRepository = Depends(get_rule_repo)) -> RuleRead:
    rule = TransformationRule(**request.model_dump())
    created = await repo.create(rule)
    return RuleRead.model_validate(created)
