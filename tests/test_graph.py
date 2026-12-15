"""Parcours du graphe avec un faux modèle : aucun appel réseau."""

from candidagent.graph import construire_graphe
from candidagent.schemas import Analyse, Exigences
from tests.fakes import FauxModele

CV = "Compétences : Python, Docker, Git."


def test_offre_exclue_s_arrete():
    exigences = Exigences(intitule="Stage", stack=["Python"], anglais_exige=True)
    modele = FauxModele({Exigences: [exigences]}, lettres=[""])

    resultat = construire_graphe(modele).invoke({"offre": "...", "cv": CV, "tours": 0})

    assert resultat["decision"] == "ecartee"
    assert resultat["exclusion"] == "Anglais courant exigé"
    assert [nom for nom, _ in modele.appels] == ["Exigences"]  # le comparateur n'est pas appelé


def test_offre_recevable_est_comparee():
    exigences = Exigences(intitule="Stage", stack=["Python", "LangGraph", "Docker"], duree_mois=6)
    analyse = Analyse(presentes=["Python", "Docker"], manquantes=["LangGraph"])
    modele = FauxModele({Exigences: [exigences], Analyse: [analyse]}, lettres=[""])

    resultat = construire_graphe(modele).invoke({"offre": "...", "cv": CV, "tours": 0})

    assert resultat["presentes"] == ["Python", "Docker"]
    assert resultat["manquantes"] == ["LangGraph"]
    assert resultat["score"] == 6.7
    assert "decision" not in resultat
