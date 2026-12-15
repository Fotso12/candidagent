"""Agent Comparateur : exigences + CV -> score, compétences présentes et manquantes."""

from collections.abc import Callable

from langchain_core.language_models.chat_models import BaseChatModel

from candidagent.competences import apparait_dans, normaliser
from candidagent.prompts import charger_prompt
from candidagent.schemas import Analyse
from candidagent.state import EtatCandidature


def verifier_analyse(stack: list[str], analyse: Analyse, cv: str) -> tuple[list[str], list[str]]:
    """Garde-fou : le modèle propose, la règle ne peut que rétrograder.

    Une compétence de l'offre n'est « présente » que si le modèle l'a classée
    présente ET qu'elle apparaît dans le texte du CV. Tout le reste de l'offre,
    y compris ce que le modèle a oublié, part dans les compétences manquantes.
    """
    proposees = {normaliser(c) for c in analyse.presentes}
    presentes = [c for c in stack if normaliser(c) in proposees and apparait_dans(c, cv)]
    manquantes = [c for c in stack if c not in presentes]
    return presentes, manquantes


def calculer_score(presentes: list[str], manquantes: list[str]) -> float:
    total = len(presentes) + len(manquantes)
    return round(10 * len(presentes) / total, 1) if total else 0.0


def creer_comparateur(llm: BaseChatModel) -> Callable[[EtatCandidature], dict]:
    modele = llm.with_structured_output(Analyse)

    def comparateur(state: EtatCandidature) -> dict:
        stack = state["exigences"].stack
        prompt = charger_prompt("comparateur").format(
            stack="\n".join(f"- {c}" for c in stack) or "(aucune)", cv=state["cv"]
        )
        analyse = modele.invoke(prompt)
        presentes, manquantes = verifier_analyse(stack, analyse, state["cv"])
        return {
            "presentes": presentes,
            "manquantes": manquantes,
            "score": calculer_score(presentes, manquantes),
        }

    return comparateur
