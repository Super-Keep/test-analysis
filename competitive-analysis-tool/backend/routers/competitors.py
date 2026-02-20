import json
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database import get_db
from models import Competitor, CollectedData
from services.search import search_competitor
from services.collector import collect_competitor_data
from services.llm import enhance_search_results

router = APIRouter()


class SearchRequest(BaseModel):
    query: str
    max_results: int = 5


from typing import Optional


class CompetitorCreate(BaseModel):
    name: str
    website: Optional[str] = None
    description: Optional[str] = None
    industry: Optional[str] = None


@router.post("/search")
async def search(req: SearchRequest):
    results = await search_competitor(req.query, req.max_results)
    # 用 LLM 增强搜索结果 + 维度分析
    enhanced = enhance_search_results(req.query, results)
    return enhanced


@router.post("")
def create_competitor(data: CompetitorCreate, db: Session = Depends(get_db)):
    comp = Competitor(**data.model_dump())
    db.add(comp)
    db.commit()
    db.refresh(comp)
    return comp


@router.get("")
def list_competitors(db: Session = Depends(get_db)):
    return db.query(Competitor).order_by(Competitor.updated_at.desc()).all()


@router.get("/{competitor_id}")
def get_competitor(competitor_id: int, db: Session = Depends(get_db)):
    comp = db.query(Competitor).filter(Competitor.id == competitor_id).first()
    if not comp:
        raise HTTPException(status_code=404, detail="竞品不存在")
    collected = db.query(CollectedData).filter(
        CollectedData.competitor_id == competitor_id
    ).order_by(CollectedData.collected_at.desc()).all()
    return {"competitor": comp, "collected_data": collected}


@router.delete("/{competitor_id}")
def delete_competitor(competitor_id: int, db: Session = Depends(get_db)):
    comp = db.query(Competitor).filter(Competitor.id == competitor_id).first()
    if not comp:
        raise HTTPException(status_code=404, detail="竞品不存在")
    db.delete(comp)
    db.commit()
    return {"message": f"已删除竞品: {comp.name}"}


@router.post("/{competitor_id}/collect")
async def collect_data(competitor_id: int, db: Session = Depends(get_db)):
    comp = db.query(Competitor).filter(Competitor.id == competitor_id).first()
    if not comp:
        raise HTTPException(status_code=404, detail="竞品不存在")

    result = await collect_competitor_data(comp.name, comp.website)

    for category, items in result["data"].items():
        if items:
            record = CollectedData(
                competitor_id=competitor_id,
                category=category,
                content=json.dumps(items, ensure_ascii=False),
                source_url=items[0].get("source", "") if items else "",
            )
            db.add(record)

    db.commit()
    return {"message": f"采集完成: {comp.name}", "sources": result["sources"]}


@router.get("/{competitor_id}/history")
def get_history(competitor_id: int, db: Session = Depends(get_db)):
    records = db.query(CollectedData).filter(
        CollectedData.competitor_id == competitor_id
    ).order_by(CollectedData.collected_at.desc()).all()
    return records
