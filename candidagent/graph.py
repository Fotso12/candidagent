"""Construction et compilation du StateGraph de CandidAgent."""

from langchain_core.language_models.chat_models import BaseChatModel
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph
from langgraph.types import interrupt

from candidagent.agents.comparateur import creer_comparateur
from candidagent.agents.extracteur import creer_extracteur
from candidagent.agents.redacteur import creer_redacteur
from candidagent.agents.relecteur import creer_relecteur
from candidagent.routes import (
    route_apres_extraction,
    route_apres_relecture,
    route_apres_validation,
)
from candidagent.state import EtatCandidature

REPONSES_OK = {"ok", "oui", "valide", "validé", "valider"}


def ecartee(state: EtatCandidature) -> dict:
    """Nœud terminal pour une offre exclue."""
    return {"decision": "ecartee"}


def validation(state: EtatCandidature) -> dict:
    """Met le graphe en pause et attend la réponse du candidat.

    La reprise se fait avec Command(resume="ok") ou Command(resume="<consigne>").
    """
    reponse = interrupt(
        {
            "lettre": state["lettre"],
            "score": state.get("score"),
            "problemes": state.get("problemes", []),
            "question": "Réponds « ok » pour valider, ou écris une consigne de correction.",
        }
    )
    reponse = str(reponse).strip()
    if reponse.lower() in REPONSES_OK:
        return {"decision": "validee"}
    # Nouvelle consigne : on repart vers le rédacteur avec un compteur de tours remis à zéro.
    return {"decision": "correction", "consigne": reponse, "problemes": [], "tours": 0}


def construire_graphe(
    llm: BaseChatModel, checkpointer: BaseCheckpointSaver | None = None
) -> CompiledStateGraph:
    graphe = StateGraph(EtatCandidature)

    graphe.add_node("extracteur", creer_extracteur(llm))
    graphe.add_node("ecartee", ecartee)
    graphe.add_node("comparateur", creer_comparateur(llm))
    graphe.add_node("redacteur", creer_redacteur(llm))
    graphe.add_node("relecteur", creer_relecteur(llm))
    graphe.add_node("validation", validation)

    graphe.add_edge(START, "extracteur")
    graphe.add_conditional_edges("extracteur", route_apres_extraction, ["ecartee", "comparateur"])
    graphe.add_edge("ecartee", END)
    graphe.add_edge("comparateur", "redacteur")
    graphe.add_edge("redacteur", "relecteur")
    graphe.add_conditional_edges("relecteur", route_apres_relecture, ["redacteur", "validation"])
    graphe.add_conditional_edges("validation", route_apres_validation, ["redacteur", END])

    return graphe.compile(checkpointer=checkpointer or InMemorySaver())
