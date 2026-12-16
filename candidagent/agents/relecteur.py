"""Agent Relecteur : brouillon + CV -> liste des phrases non justifiées."""

from collections.abc import Callable

from langchain_core.language_models.chat_models import BaseChatModel

from candidagent.competences import apparait_dans, decouper_phrases, exprime_apprentissage
from candidagent.prompts import charger_prompt
from candidagent.schemas import Relecture
from candidagent.state import EtatCandidature


def phrases_citant_manquantes(lettre: str, manquantes: list[str]) -> list[str]:
    """Garde-fou déterministe : toute phrase qui cite une compétence absente du CV.

    Seule exception : une phrase qui dit vouloir apprendre la compétence.
    """
    return [
        phrase
        for phrase in decouper_phrases(lettre)
        if any(apparait_dans(competence, phrase) for competence in manquantes)
        and not exprime_apprentissage(phrase)
    ]


def creer_relecteur(llm: BaseChatModel) -> Callable[[EtatCandidature], dict]:
    modele = llm.with_structured_output(Relecture)

    def relecteur(state: EtatCandidature) -> dict:
        lettre = state["lettre"]
        prompt = charger_prompt("relecteur").format(cv=state["cv"], lettre=lettre)
        relecture = modele.invoke(prompt)

        problemes = [p.phrase for p in relecture.phrases if not p.justifiee]
        for phrase in phrases_citant_manquantes(lettre, state.get("manquantes", [])):
            if phrase not in problemes:
                problemes.append(phrase)

        tours = state.get("tours", 0)
        return {"problemes": problemes, "tours": tours + 1 if problemes else tours}

    return relecteur
