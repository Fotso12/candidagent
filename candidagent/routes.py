"""Fonctions des arêtes conditionnelles. Pures : elles lisent l'état, sans appeler le modèle."""

from typing import Literal

from candidagent.state import EtatCandidature


def route_apres_extraction(state: EtatCandidature) -> Literal["ecartee", "comparateur"]:
    """Décision 1 : l'offre tombe-t-elle sous une exclusion ?"""
    return "ecartee" if state.get("exclusion") else "comparateur"
