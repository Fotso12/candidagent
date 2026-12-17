"""Lancement en ligne de commande : candidagent --offre data/offres/x.md --cv data/cv_exemple.md"""

import argparse
import uuid
from pathlib import Path

from dotenv import load_dotenv
from langgraph.types import Command

from candidagent.graph import construire_graphe
from candidagent.llm import get_llm


def main() -> None:
    parser = argparse.ArgumentParser(description="CandidAgent en ligne de commande")
    parser.add_argument("--offre", required=True, type=Path, help="fichier texte de l'offre")
    parser.add_argument("--cv", required=True, type=Path, help="fichier texte ou Markdown du CV")
    args = parser.parse_args()

    load_dotenv()
    graphe = construire_graphe(get_llm())
    config = {"configurable": {"thread_id": str(uuid.uuid4())}}
    entree = {
        "offre": args.offre.read_text(encoding="utf-8"),
        "cv": args.cv.read_text(encoding="utf-8"),
        "tours": 0,
    }

    resultat = graphe.invoke(entree, config)
    while "__interrupt__" in resultat:
        demande = resultat["__interrupt__"][0].value
        print(f"\nScore : {demande['score']}/10")
        print(f"Compétences présentes : {', '.join(resultat.get('presentes', []))}")
        print(f"Compétences manquantes : {', '.join(resultat.get('manquantes', []))}")
        if demande["problemes"]:
            print("Phrases encore non justifiées :")
            for p in demande["problemes"]:
                print(f"  - {p}")
        print("\n--- Lettre ---\n" + demande["lettre"] + "\n--------------")
        reponse = input(demande["question"] + "\n> ")
        resultat = graphe.invoke(Command(resume=reponse), config)

    if resultat.get("decision") == "ecartee":
        print(f"Offre écartée : {resultat['exclusion']}")
    else:
        print("\nLettre validée.")


if __name__ == "__main__":
    main()
