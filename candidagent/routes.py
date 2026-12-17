"""Fonctions des arêtes conditionnelles. Pures : elles lisent l'état, sans appeler le modèle."""

from typing import Literal

from candidagent.state import EtatCandidature

MAX_TOURS = 2  # nombre maximal de retours du relecteur vers le rédacteur


def route_apres_extraction(state: EtatCandidature) -> Literal["ecartee", "comparateur"]:
    """Décision 1 : l'offre tombe-t-elle sous une exclusion ?"""
    return "ecartee" if state.get("exclusion") else "comparateur"


def route_apres_relecture(state: EtatCandidature) -> Literal["redacteur", "validation"]:
    """Décision 2 : une invention a-t-elle été détectée ?

    Retour au rédacteur tant qu'il reste des phrases non justifiées, au plus MAX_TOURS fois.
    Au-delà, la lettre part en validation avec ses problèmes affichés : l'humain tranche.
    """
    if state.get("problemes") and state.get("tours", 0) <= MAX_TOURS:
        return "redacteur"
    return "validation"


def route_apres_validation(state: EtatCandidature) -> Literal["redacteur", "__end__"]:
    """Validation humaine : « ok » termine, une consigne renvoie au rédacteur."""
    return "redacteur" if state.get("decision") == "correction" else "__end__"
