"""Agent Extracteur : texte de l'offre -> exigences structurées (Pydantic)."""

from collections.abc import Callable

from langchain_core.language_models.chat_models import BaseChatModel

from candidagent.prompts import charger_prompt
from candidagent.schemas import Exigences
from candidagent.state import EtatCandidature

DUREE_MIN_MOIS = 4


def detecter_exclusion(exigences: Exigences) -> str | None:
    """Renvoie le motif d'exclusion de l'offre, ou None si elle est recevable."""
    if exigences.anglais_exige:
        return "Anglais courant exigé"
    if exigences.nationalite_exigee:
        return "Nationalité exigée"
    if exigences.habilitation_exigee:
        return "Habilitation de sécurité exigée"
    if exigences.alternance:
        return "Alternance, pas un stage"
    if exigences.duree_mois is not None and exigences.duree_mois < DUREE_MIN_MOIS:
        return f"Durée trop courte ({exigences.duree_mois} mois, minimum {DUREE_MIN_MOIS})"
    return None


def creer_extracteur(llm: BaseChatModel) -> Callable[[EtatCandidature], dict]:
    modele = llm.with_structured_output(Exigences)

    def extracteur(state: EtatCandidature) -> dict:
        prompt = charger_prompt("extracteur").format(offre=state["offre"])
        exigences = modele.invoke(prompt)
        return {"exigences": exigences, "exclusion": detecter_exclusion(exigences)}

    return extracteur


if __name__ == "__main__":
    # Test à la main : python -m candidagent.agents.extracteur data/offres/01_genai_toulouse.md
    import sys
    from pathlib import Path

    from dotenv import load_dotenv

    from candidagent.llm import get_llm

    load_dotenv()
    extraire = creer_extracteur(get_llm())
    for chemin in sys.argv[1:]:
        sortie = extraire({"offre": Path(chemin).read_text(encoding="utf-8")})
        print(f"\n== {chemin}")
        print(sortie["exigences"].model_dump_json(indent=2))
        print(f"Exclusion : {sortie['exclusion'] or 'aucune'}")
