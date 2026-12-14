"""L'état partagé qui circule dans le graphe."""

from typing import Literal, TypedDict

from candidagent.schemas import Exigences

Decision = Literal["ecartee", "validee", "correction"]


class EtatCandidature(TypedDict, total=False):
    # Entrées
    offre: str
    cv: str
    # Extracteur
    exigences: Exigences
    exclusion: str | None
    # Comparateur
    score: float
    presentes: list[str]
    manquantes: list[str]
    # Rédacteur
    lettre: str
    # Relecteur
    problemes: list[str]
    tours: int
    # Validation humaine
    decision: Decision
    consigne: str | None
