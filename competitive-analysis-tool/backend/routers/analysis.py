import json
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database import get_db
from models import Competitor, CollectedData, AnalysisReport
from services.analyzer import compare_competitors, generate_report_markdown

router = APIRouter()


class CompareRequest(BaseModel):
    competitor_ids: List[int]
    title: str = "竞品对比分析报告"


@router.post("/compare")
def compare(req: CompareRequest, db: Session = Depends(get_db)):
    if len(req.competitor_ids) < 2:
        raise HTTPException(status_code=400, detail="至少选择 2 个竞品进行对比")

    competitors_data = []
    for cid in req.competitor_ids:
        comp = db.query(Competitor).filter(Competitor.id == cid).first()
        if not comp:
            raise HTTPException(status_code=404, detail=f"竞品 ID {cid} 不存在")

        collected = db.query(CollectedData).filter(
            CollectedData.competitor_id == cid
        ).order_by(CollectedData.collected_at.desc()).all()

        features = []
        pricing = []
        for record in collected:
            items = json.loads(record.content) if record.content else []
            if record.category == "features":
                features.extend(items)
            elif record.category == "pricing":
                pricing.extend(items)

        competitors_data.append({
            "name": comp.name,
            "description": comp.description or "",
            "features": features,
            "pricing": pricing,
        })

    analysis = compare_competitors(competitors_data)

    # 生成报告并保存
    markdown = generate_report_markdown(req.title, analysis)
    report = AnalysisReport(
        title=req.title,
        competitor_ids=json.dumps(req.competitor_ids),
        content=markdown,
    )
    db.add(report)
    db.commit()
    db.refresh(report)

    return {"analysis": analysis, "report_id": report.id}
