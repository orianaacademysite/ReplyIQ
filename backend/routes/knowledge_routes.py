from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
from database.connection import get_db
from models.user import User
from models.knowledge_base import KnowledgeBase, FAQ
from models.priority_keyword import PriorityKeyword
from models.auto_reply_rule import AutoReplyRule
from auth.security import get_current_user

router = APIRouter(prefix="/api/knowledge", tags=["Knowledge Base"])


class KnowledgeBaseRequest(BaseModel):
    company_name: Optional[str] = ""
    tone: Optional[str] = "Professional and friendly"
    signature: Optional[str] = ""
    business_description: Optional[str] = ""


class FAQRequest(BaseModel):
    question: str
    answer: str


class PriorityKeywordRequest(BaseModel):
    keyword: str
    priority_level: str  # High, Medium, Low


class AutoReplyRuleRequest(BaseModel):
    rule_text: str


@router.get("")
def get_knowledge_base(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    kb = db.query(KnowledgeBase).filter(
        KnowledgeBase.user_id == current_user.id
    ).first()
    faqs = db.query(FAQ).filter(FAQ.user_id == current_user.id).all()

    return {
        "knowledge_base": kb.to_dict() if kb else None,
        "faqs": [f.to_dict() for f in faqs],
    }


@router.post("")
def save_knowledge_base(
    req: KnowledgeBaseRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    kb = db.query(KnowledgeBase).filter(
        KnowledgeBase.user_id == current_user.id
    ).first()

    if kb:
        kb.company_name = req.company_name
        kb.tone = req.tone
        kb.signature = req.signature
        kb.business_description = req.business_description
    else:
        kb = KnowledgeBase(
            user_id=current_user.id,
            company_name=req.company_name,
            tone=req.tone,
            signature=req.signature,
            business_description=req.business_description,
        )
        db.add(kb)

    db.commit()
    db.refresh(kb)
    return kb.to_dict()


@router.post("/faqs")
def add_faq(
    req: FAQRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    faq = FAQ(
        user_id=current_user.id,
        question=req.question,
        answer=req.answer,
    )
    db.add(faq)
    db.commit()
    db.refresh(faq)
    return faq.to_dict()


@router.put("/faqs/{faq_id}")
def update_faq(
    faq_id: int,
    req: FAQRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    faq = db.query(FAQ).filter(
        FAQ.id == faq_id, FAQ.user_id == current_user.id
    ).first()
    if not faq:
        raise HTTPException(status_code=404, detail="FAQ not found")

    faq.question = req.question
    faq.answer = req.answer
    db.commit()
    db.refresh(faq)
    return faq.to_dict()


@router.delete("/faqs/{faq_id}")
def delete_faq(
    faq_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    faq = db.query(FAQ).filter(
        FAQ.id == faq_id, FAQ.user_id == current_user.id
    ).first()
    if not faq:
        raise HTTPException(status_code=404, detail="FAQ not found")

    db.delete(faq)
    db.commit()
    return {"message": "FAQ deleted"}


@router.get("/priority-keywords", response_model=List[dict])
def get_priority_keywords(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    keywords = db.query(PriorityKeyword).filter(
        PriorityKeyword.user_id == current_user.id
    ).all()
    return [k.to_dict() for k in keywords]


@router.post("/priority-keywords")
def add_priority_keyword(
    req: PriorityKeywordRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    keyword = PriorityKeyword(
        user_id=current_user.id,
        keyword=req.keyword,
        priority_level=req.priority_level,
    )
    db.add(keyword)
    db.commit()
    db.refresh(keyword)
    return keyword.to_dict()


@router.delete("/priority-keywords/{keyword_id}")
def delete_priority_keyword(
    keyword_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    keyword = db.query(PriorityKeyword).filter(
        PriorityKeyword.id == keyword_id, PriorityKeyword.user_id == current_user.id
    ).first()
    if not keyword:
        raise HTTPException(status_code=404, detail="Keyword not found")

    db.delete(keyword)
    db.commit()
    return {"message": "Priority keyword deleted"}


@router.get("/auto-reply-rules", response_model=List[dict])
def get_auto_reply_rules(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rules = db.query(AutoReplyRule).filter(
        AutoReplyRule.user_id == current_user.id
    ).all()
    return [r.to_dict() for r in rules]


@router.post("/auto-reply-rules")
def add_auto_reply_rule(
    req: AutoReplyRuleRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rule = AutoReplyRule(
        user_id=current_user.id,
        rule_text=req.rule_text,
    )
    db.add(rule)
    db.commit()
    db.refresh(rule)
    return rule.to_dict()


@router.delete("/auto-reply-rules/{rule_id}")
def delete_auto_reply_rule(
    rule_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rule = db.query(AutoReplyRule).filter(
        AutoReplyRule.id == rule_id, AutoReplyRule.user_id == current_user.id
    ).first()
    if not rule:
        raise HTTPException(status_code=404, detail="Rule not found")

    db.delete(rule)
    db.commit()
    return {"message": "Auto-reply rule deleted"}
