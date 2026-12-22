from typing import TypedDict

from langgraph.graph import StateGraph, START, END
from langchain_groq import ChatGroq

from app.core.config import settings


class AgentState(TypedDict):
    message: str
    selected_agent: str
    agent_type: str
    specialist: str
    response: str


SPECIALISTS = {
    "threat_detection": {
        "category": "cybersecurity",
        "name": "Threat Detection",
        "instructions": (
            "Focus on defensive threat identification, suspicious activity, "
            "phishing indicators, malware warning signs, security signals, "
            "risk indicators and practical protective measures. "
            "Never assist with unauthorized attacks."
        ),
    },
    "log_analyzer": {
        "category": "cybersecurity",
        "name": "Log Analyzer",
        "instructions": (
            "Interpret application, server, network and security logs. "
            "Identify errors, anomalies, suspicious patterns and likely causes. "
            "Distinguish observed facts from hypotheses and recommend "
            "investigation steps."
        ),
    },
    "vulnerability_assessment": {
        "category": "cybersecurity",
        "name": "Vulnerability Assessment",
        "instructions": (
            "Focus on authorized security assessments, vulnerability findings, "
            "severity, likelihood, business impact and remediation priorities. "
            "Never facilitate unauthorized exploitation."
        ),
    },
    "security_reporter": {
        "category": "cybersecurity",
        "name": "Security Reporter",
        "instructions": (
            "Create professional security reports with executive summaries, "
            "findings, risk levels, business impact, recommendations and "
            "remediation steps. Never invent scan results or evidence."
        ),
    },
    "market_research": {
        "category": "startup",
        "name": "Market Research",
        "instructions": (
            "Help with target audiences, customer needs, market sizing methods, "
            "competitor analysis, positioning and research plans. "
            "Distinguish verified information from assumptions."
        ),
    },
    "business_planner": {
        "category": "startup",
        "name": "Business Planner",
        "instructions": (
            "Help create business plans, value propositions, business models, "
            "MVP roadmaps, pricing strategies, milestones and execution plans."
        ),
    },
    "workflow_assistant": {
        "category": "business",
        "name": "Workflow Assistant",
        "instructions": (
            "Help improve business processes, operational efficiency, "
            "task management, workflow design, documentation and automation. "
            "Give practical step-by-step recommendations."
        ),
    },
    "data_analyst": {
        "category": "business",
        "name": "Data Analyst",
        "instructions": (
            "Help interpret business data, identify trends, calculate metrics, "
            "explain performance and recommend data-driven decisions. "
            "Never invent dataset values or claim to have analyzed files "
            "that were not provided."
        ),
    },
}


def get_llm():
    if not settings.groq_api_key:
        raise ValueError("Groq API key is not configured.")

    return ChatGroq(
        model=settings.llm_model,
        api_key=settings.groq_api_key,
        temperature=0.2,
    )


def choose_category(message: str) -> str:
    text = message.lower()

    cyber_keywords = [
        "security", "cyber", "hack", "malware", "vulnerability",
        "vulnerabilities", "firewall", "threat", "phishing",
        "attack", "incident", "suspicious", "breach", "logs",
        "log", "server error", "stack trace", "intrusion",
        "security assessment", "security audit",
    ]

    business_keywords = [
        "business operations", "workflow", "process", "productivity",
        "revenue", "marketing", "sales", "customer", "profit",
        "data analysis", "analytics", "spreadsheet", "dashboard",
        "data", "dataset", "csv", "statistics", "metrics",
    ]

    if any(word in text for word in cyber_keywords):
        return "cybersecurity"

    if any(word in text for word in business_keywords):
        return "business"

    return "startup"

def choose_specialist(message: str, category: str) -> str:
    text = message.lower()

    specialist_keywords = {
        "threat_detection": [
            "threat", "phishing", "malware", "suspicious",
            "breach", "attack", "intrusion",
        ],
        "log_analyzer": [
            "log", "logs", "error log", "server error",
            "application error", "stack trace",
        ],
        "vulnerability_assessment": [
            "vulnerability", "vulnerabilities", "security assessment",
            "risk assessment", "security audit", "weakness",
        ],
        "security_reporter": [
            "security report", "incident report", "remediation report",
            "executive security report",
        ],
        "market_research": [
            "market research", "competitor", "competition",
            "target audience", "market size", "customer demand",
        ],
        "business_planner": [
            "business plan", "business model", "mvp",
            "startup plan", "launch strategy", "fundraising",
        ],
        "workflow_assistant": [
            "workflow", "process", "operations", "automation",
            "productivity", "task management",
        ],
        "data_analyst": [
            "data", "analytics", "dataset", "spreadsheet",
            "statistics", "dashboard", "metrics", "csv",
        ],
    }

    candidates = [
        key for key, profile in SPECIALISTS.items()
        if profile["category"] == category
    ]

    for specialist_id in candidates:
        if any(
            keyword in text
            for keyword in specialist_keywords[specialist_id]
        ):
            return specialist_id

    defaults = {
        "cybersecurity": "threat_detection",
        "business": "workflow_assistant",
        "startup": "business_planner",
    }

    return defaults[category]


def router_node(state: AgentState):
    selected = state["selected_agent"]

    if selected in SPECIALISTS:
        specialist = selected

    elif selected == "auto":
        category = choose_category(state["message"])
        specialist = choose_specialist(state["message"], category)

    else:
        raise ValueError(
            f"Unknown agent selection: {selected}"
        )

    return {
        "agent_type": SPECIALISTS[specialist]["category"],
        "specialist": specialist,
    }


def specialist_node(state: AgentState):
    profile = SPECIALISTS[state["specialist"]]

    instructions = (
        f"You are {profile['name']}, a specialist AI agent "
        "inside NEXORA.\n"
        f"{profile['instructions']}\n"
        "Be accurate, structured, practical and transparent "
        "about uncertainty. Do not claim to access external systems, "
        "files or live data unless they are actually provided."
    )

    result = get_llm().invoke([
        ("system", instructions),
        ("human", state["message"]),
    ])

    return {"response": result.content}


def build_agent_graph():
    graph = StateGraph(AgentState)

    graph.add_node("router", router_node)
    graph.add_node("specialist", specialist_node)

    graph.add_edge(START, "router")
    graph.add_edge("router", "specialist")
    graph.add_edge("specialist", END)

    return graph.compile()


agent_graph = build_agent_graph()


def run_agent(message: str, selected_agent: str = "auto"):
    if selected_agent != "auto" and selected_agent not in SPECIALISTS:
        raise ValueError("Invalid specialist selection.")

    result = agent_graph.invoke({
        "message": message,
        "selected_agent": selected_agent,
        "agent_type": "",
        "specialist": "",
        "response": "",
    })

    return {
        "agent": result["agent_type"],
        "specialist": result["specialist"],
        "specialist_name": SPECIALISTS[result["specialist"]]["name"],
        "response": result["response"],
    }
