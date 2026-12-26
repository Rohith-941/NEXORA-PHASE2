
from sqlalchemy.orm import Session

from app.models.agent import Agent
from app.schemas.agent import AgentCreate


SEED_AGENTS = [
    ("Threat Detection", "Cybersecurity", "Reviews defensive security signals and flags anomalies.", "active"),
    ("Log Analyzer", "Cybersecurity", "Summarizes application and infrastructure logs.", "active"),
    ("Vulnerability Assessment", "Cybersecurity", "Organizes authorized scan results by risk.", "active"),
    ("Security Reporter", "Cybersecurity", "Creates remediation-focused security reports.", "active"),
    ("Market Research", "Startup Intelligence", "Structures market research and competitor information.", "active"),
    ("Business Planner", "Startup Intelligence", "Turns validated ideas into business plan drafts.", "active"),
    ("Workflow Assistant", "Business Operations", "Coordinates routine operational tasks.", "active"),
    ("Data Analyst", "Business Operations", "Analyzes uploaded business datasets.", "active"),
]


def seed_agents(db: Session) -> None:
    for name, category, description, status in SEED_AGENTS:
        agent = db.query(Agent).filter(Agent.name == name).first()

        if agent is None:
            agent = Agent(
                name=name,
                category=category,
                description=description,
                status=status,
            )
            db.add(agent)
        else:
            agent.status = "active"

    db.commit()


def list_agents(db: Session):
    return db.query(Agent).order_by(Agent.id.asc()).all()


def create_agent(db: Session, payload: AgentCreate):
    agent = Agent(
        name=payload.name.strip(),
        category=payload.category.strip(),
        description=payload.description.strip(),
        status="idle",
    )
    db.add(agent)
    db.commit()
    db.refresh(agent)
    return agent


def update_agent_status(db: Session, agent_id: int, new_status: str):
    agent = db.query(Agent).filter(Agent.id == agent_id).first()

    if agent is None:
        return None

    agent.status = new_status
    db.commit()
    db.refresh(agent)
    return agent


def delete_agent(db: Session, agent_id: int) -> bool:
    agent = db.query(Agent).filter(Agent.id == agent_id).first()

    if agent is None:
        return False

    db.delete(agent)
    db.commit()
    return True
