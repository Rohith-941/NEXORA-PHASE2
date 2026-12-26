
import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.agent import Agent
from app.models.user import User
from app.schemas.agent import AgentCreate, AgentOut, AgentStatusUpdate
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.agent_service import (
    create_agent,
    delete_agent,
    list_agents,
    update_agent_status,
)
from app.services.orchestrator import (
    SPECIALISTS,
    choose_category,
    choose_specialist,
    run_agent,
)
from app.api.auth_routes import get_current_user, require_admin

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api")


@router.get("/health")
def health():
    return {
        "status": "ok",
        "service": "NEXORA API",
        "version": "1.1.0",
    }


@router.get("/agents", response_model=list[AgentOut])
def agents(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return list_agents(db)


@router.post(
    "/agents",
    response_model=AgentOut,
    status_code=status.HTTP_201_CREATED,
)
def add_agent(
    payload: AgentCreate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    existing = next(
        (
            agent
            for agent in list_agents(db)
            if agent.name.lower() == payload.name.strip().lower()
        ),
        None,
    )

    if existing:
        raise HTTPException(
            status_code=409,
            detail="An agent with this name already exists.",
        )

    return create_agent(db, payload)


@router.patch(
    "/agents/{agent_id}/status",
    response_model=AgentOut,
)
def set_agent_status(
    agent_id: int,
    payload: AgentStatusUpdate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    agent = update_agent_status(db, agent_id, payload.status)

    if agent is None:
        raise HTTPException(
            status_code=404,
            detail="Agent not found.",
        )

    return agent


@router.delete(
    "/agents/{agent_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_agent(
    agent_id: int,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    if not delete_agent(db, agent_id):
        raise HTTPException(
            status_code=404,
            detail="Agent not found.",
        )

    return None


@router.post("/chat", response_model=ChatResponse)
def chat(
    payload: ChatRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        selected = payload.agent

        if selected == "auto":
            category = choose_category(payload.message)
            specialist_id = choose_specialist(
                payload.message,
                category,
            )
        elif selected in ("cybersecurity", "startup", "business"):
            specialist_id = choose_specialist(
                payload.message,
                selected,
            )
        else:
            specialist_id = selected
        if specialist_id not in SPECIALISTS:
            raise HTTPException(
                status_code=400,
                detail="Invalid AI specialist selection.",
            )

        specialist_name = SPECIALISTS[specialist_id]["name"]

        registered_agent = (
            db.query(Agent)
            .filter(Agent.name == specialist_name)
            .first()
        )

        if registered_agent is None:
            raise HTTPException(
                status_code=404,
                detail=f"{specialist_name} is not registered.",
            )

        if registered_agent.status != "active":
            raise HTTPException(
                status_code=403,
                detail=f"{specialist_name} is currently inactive.",
            )

        result = run_agent(
            payload.message,
            specialist_id,
        )

        return ChatResponse(**result)

    except HTTPException:
        raise

    except Exception:
        logger.exception("NEXORA chat request failed")

        raise HTTPException(
            status_code=503,
            detail="AI service is temporarily unavailable. Check backend logs.",
        )

