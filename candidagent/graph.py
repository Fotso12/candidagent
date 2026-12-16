"""Construction et compilation du StateGraph de CandidAgent."""

from langchain_core.language_models.chat_models import BaseChatModel
from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph

from candidagent.agents.comparateur import creer_comparateur
from candidagent.agents.extracteur import creer_extracteur
from candidagent.agents.redacteur import creer_redacteur
from candidagent.agents.relecteur import creer_relecteur
from candidagent.routes import route_apres_extraction, route_apres_relecture
from candidagent.state import EtatCandidature


def ecartee(state: EtatCandidature) -> dict:
    """Nœud terminal pour une offre exclue."""
    return {"decision": "ecartee"}


def construire_graphe(llm: BaseChatModel) -> CompiledStateGraph:
    graphe = StateGraph(EtatCandidature)

    graphe.add_node("extracteur", creer_extracteur(llm))
    graphe.add_node("ecartee", ecartee)
    graphe.add_node("comparateur", creer_comparateur(llm))
    graphe.add_node("redacteur", creer_redacteur(llm))
    graphe.add_node("relecteur", creer_relecteur(llm))

    graphe.add_edge(START, "extracteur")
    graphe.add_conditional_edges("extracteur", route_apres_extraction, ["ecartee", "comparateur"])
    graphe.add_edge("ecartee", END)
    graphe.add_edge("comparateur", "redacteur")
    graphe.add_edge("redacteur", "relecteur")
    # La validation humaine arrive au jour 4 : pour l'instant la lettre sort directement.
    graphe.add_conditional_edges(
        "relecteur", route_apres_relecture, {"redacteur": "redacteur", "validation": END}
    )

    return graphe.compile()


if __name__ == "__main__":
    # Essai à la main :
    #   python -m candidagent.graph data/offres/01_genai_toulouse.md data/cv_exemple.md
    import sys
    from pathlib import Path

    from dotenv import load_dotenv

    from candidagent.llm import get_llm

    load_dotenv()
    offre, cv = (Path(p).read_text(encoding="utf-8") for p in sys.argv[1:3])
    resultat = construire_graphe(get_llm()).invoke({"offre": offre, "cv": cv, "tours": 0})
    if resultat.get("decision") == "ecartee":
        print(f"Offre écartée : {resultat['exclusion']}")
    else:
        print(f"Score : {resultat['score']}/10")
        print(f"Présentes : {', '.join(resultat['presentes']) or 'aucune'}")
        print(f"Manquantes : {', '.join(resultat['manquantes']) or 'aucune'}")
        if resultat["problemes"]:
            print("Phrases encore non justifiées :")
            for phrase in resultat["problemes"]:
                print(f"  - {phrase}")
        print("\n--- Lettre ---\n" + resultat["lettre"])
