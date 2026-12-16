"""Agent Rédacteur : analyse + CV + offre -> brouillon de lettre."""

from collections.abc import Callable

from langchain_core.language_models.chat_models import BaseChatModel

from candidagent.prompts import charger_prompt
from candidagent.state import EtatCandidature


def _bloc_corrections(state: EtatCandidature) -> str:
    lignes: list[str] = []
    if state.get("problemes"):
        lignes.append(
            "Le relecteur a rejeté ces phrases du brouillon précédent, "
            "car le CV ne les justifie pas. "
            "Supprime-les ou reformule-les avec des faits du CV :"
        )
        lignes += [f"- {p}" for p in state["problemes"]]
    if state.get("consigne"):
        lignes.append(f"Consigne du candidat pour cette nouvelle version : {state['consigne']}")
    if state.get("lettre") and lignes:
        lignes.append(f'Brouillon précédent :\n"""\n{state["lettre"]}\n"""')
    return "\n".join(lignes)


def creer_redacteur(llm: BaseChatModel) -> Callable[[EtatCandidature], dict]:
    def redacteur(state: EtatCandidature) -> dict:
        prompt = charger_prompt("redacteur").format(
            offre=state["offre"],
            cv=state["cv"],
            presentes=", ".join(state.get("presentes", [])) or "(aucune)",
            manquantes=", ".join(state.get("manquantes", [])) or "(aucune)",
            corrections=_bloc_corrections(state),
        )
        reponse = llm.invoke(prompt)
        return {"lettre": str(reponse.content).strip(), "consigne": None}

    return redacteur
