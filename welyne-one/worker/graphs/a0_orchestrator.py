"""
A0 — Orchestrateur People AI (spec §6/A0).

Graphe superviseur qui route le travail entre les agents, possède la machine à
états des candidatures, impose les portes humaines, les retries et l'audit.

Phase 0 : squelette du graphe + machine à états + garde-fou de transitions
illégales. Les noeuds des agents (A1-A9) seront branchés progressivement à
partir de la Phase 1 (A3 en premier — c'est la fondation).
"""
from __future__ import annotations

from typing import Literal, TypedDict

from langgraph.graph import END, StateGraph

# Transitions légales de la machine à états (spec §2.1) — dupliqué ici en miroir
# de app.models.enums.LEGAL_TRANSITIONS pour que le worker n'ait pas de dépendance
# dure sur le package `api`. À terme : extraire dans un package partagé `shared/`.
LEGAL_TRANSITIONS: dict[str, set[str]] = {
    "RECEIVED": {"PARSED", "NEEDS_ATTENTION"},
    "PARSED": {"SCORED", "NEEDS_ATTENTION"},
    "SCORED": {"SHORTLISTED", "POOL", "DECLINE_PENDING"},
    "SHORTLISTED": {"PRESCREENING"},
    "PRESCREENING": {"PRESCREENED", "PRESCREEN_INCOMPLETE"},
    "PRESCREENED": {"INTERVIEW_SCHEDULED"},
    "INTERVIEW_SCHEDULED": {"INTERVIEWED"},
    "INTERVIEWED": {"OFFER", "DECLINE_PENDING"},
    "OFFER": {"HIRED", "DECLINE_PENDING"},
    "HIRED": {"ONBOARDING"},
    "DECLINE_PENDING": {"DECLINED"},  # nécessite une validation recruteur (interrupt)
}

# Portes sensibles : nécessitent interrupt() + clic recruteur avant de continuer (spec §6/A0)
HUMAN_GATES: set[tuple[str, str]] = {
    ("DECLINE_PENDING", "DECLINED"),  # envoi de tout rejet
    ("SCORED", "SHORTLISTED"),  # publication externe d'une offre — géré côté A1
}


class IllegalTransitionError(Exception):
    pass


class ApplicationState(TypedDict):
    application_id: str
    status: str
    attempt: int  # pour l'idempotence (application_id, step, attempt) — spec §6/A0
    needs_human_gate: bool


def transition(state: ApplicationState, target: str) -> ApplicationState:
    """Applique une transition si légale, sinon route vers NEEDS_ATTENTION (spec §2.1)."""
    current = state["status"]
    allowed = LEGAL_TRANSITIONS.get(current, set())

    if target not in allowed:
        raise IllegalTransitionError(f"{current} -> {target} n'est pas une transition légale")

    needs_gate = (current, target) in HUMAN_GATES
    return {**state, "status": target, "needs_human_gate": needs_gate}


def route_after_scoring(state: ApplicationState) -> Literal["shortlist", "pool", "decline", "end"]:
    """Exemple de routage conditionnel — sera complété avec le vrai noeud A4 en Phase 1."""
    if state["status"] == "SHORTLISTED":
        return "shortlist"
    if state["status"] == "POOL":
        return "pool"
    if state["status"] == "DECLINE_PENDING":
        return "decline"
    return "end"


def build_orchestrator_graph() -> StateGraph:
    """
    Construit le graphe A0. Phase 0 : uniquement les noeuds de contrôle
    (garde-fou de transitions). Les vrais noeuds agents (parse_cv, score, etc.)
    sont branchés en Phase 1+, chacun dans son propre module `worker/graphs/aN_*.py`.
    """
    graph = StateGraph(ApplicationState)

    graph.add_node("noop", lambda state: state)  # placeholder — remplacé par les agents réels
    graph.set_entry_point("noop")
    graph.add_edge("noop", END)

    return graph


# NOTE Phase 1 : compiler avec un checkpointer Postgres, ex.
#   from langgraph.checkpoint.postgres import PostgresSaver
#   checkpointer = PostgresSaver.from_conn_string(DATABASE_URL_SYNC)
#   app_graph = build_orchestrator_graph().compile(checkpointer=checkpointer)
# C'est ce qui permet le CA de tuer le worker en plein lot de 50 CV et de reprendre
# sans doublon (spec §6/A0).
