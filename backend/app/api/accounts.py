import asyncio
from uuid import UUID, uuid4
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Account, ScrapingJob, User
from app.schemas import (
    AccountCreate,
    AccountUpdate,
    AccountOut,
    AccountLoginStatusResponse,
    SubscriptionStatus,
)
from app.encryption import encrypt, decrypt
from app.api.auth import get_current_active_user
from app.api.deps import get_owned_account
from app.worker.scraper import run_full_sync, scrape_projects, scrape_subscription_status, test_credentials, CATEGORIES
from app.worker.scraper.helpers import with_authenticated_page
from app.worker.pool import get_account_lock, is_login_in_progress

router = APIRouter()


@router.get("", response_model=list[AccountOut])
async def list_accounts(db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    return db.query(Account).filter(Account.user_id == current_user.id).all()


@router.post("", response_model=AccountOut)
async def create_account(data: AccountCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    existing = db.query(Account).filter(
        Account.username == data.username,
        Account.platform == data.platform,
        Account.user_id == current_user.id,
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Conta já existe para este usuário e plataforma")
    account = Account(
        user_id=current_user.id,
        platform=data.platform,
        username=data.username,
        password_encrypted=encrypt(data.password),
    )
    db.add(account)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Conta já existe para este usuário e plataforma")
    db.refresh(account)
    return account


@router.get("/{id}", response_model=AccountOut)
async def get_account(id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    return get_owned_account(db, current_user, id)


@router.get("/{id}/login-status", response_model=AccountLoginStatusResponse)
async def get_login_status(id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    account = get_owned_account(db, current_user, id)
    return AccountLoginStatusResponse(is_logging_in=is_login_in_progress(str(account.id)))


@router.put("/{id}", response_model=AccountOut)
async def update_account(id: UUID, data: AccountUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    account = get_owned_account(db, current_user, id)
    if data.platform is not None:
        account.platform = data.platform
    if data.username is not None:
        account.username = data.username
    if data.password is not None:
        account.password_encrypted = encrypt(data.password)
    if data.is_active is not None:
        account.is_active = data.is_active
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Conta já existe para este usuário e plataforma")
    db.refresh(account)
    return account


@router.post("/test-login")
async def test_account_login(data: AccountCreate):
    result = await test_credentials(data.platform, data.username, encrypt(data.password))
    return result


@router.delete("/{id}")
async def delete_account(id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    account = get_owned_account(db, current_user, id)
    db.delete(account)
    db.commit()
    return {"ok": True}


@router.post("/{id}/test-credentials")
async def test_account_credentials(id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    account = get_owned_account(db, current_user, id)
    return await test_credentials(account.platform, account.username, account.password_encrypted)


@router.post("/{id}/sync")
async def sync_account(id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    account = get_owned_account(db, current_user, id)
    job = ScrapingJob(
        id=uuid4(),
        account_id=account.id,
        job_type="full_sync",
        status="queued",
    )
    db.add(job)
    db.commit()
    db.refresh(job)

    async def _sync_with_lock():
        lock = get_account_lock(str(account.id))
        async with lock:
            await run_full_sync(
                str(job.id),
                str(account.id),
                account.username,
                account.password_encrypted,
                account.session_cookies,
            )

    asyncio.create_task(_sync_with_lock())
    return {"status": "queued", "account_id": str(id), "job_id": str(job.id)}


@router.get("/{id}/projects")
async def get_account_projects(
    id: UUID,
    category: str | None = None,
    page: int = 1,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    get_owned_account(db, current_user, id)
    if category and category not in CATEGORIES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid category. Available: {list(CATEGORIES.keys())}",
        )
    async with with_authenticated_page(id, db) as page_obj:
        projects = await scrape_projects(page_obj, category_slug=category, page_num=page)
        return {
            "account_id": str(id),
            "category": category,
            "page": page,
            "count": len(projects),
            "projects": projects,
        }


@router.get("/categories/available")
def list_categories():
    return CATEGORIES


@router.get("/{id}/subscription", response_model=SubscriptionStatus)
async def get_account_subscription(id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    get_owned_account(db, current_user, id)
    async with with_authenticated_page(id, db) as page_obj:
        result = await scrape_subscription_status(page_obj)
        return SubscriptionStatus(
            has_subscription=result["has_subscription"],
            plan_name=result.get("plan_name"),
        )
