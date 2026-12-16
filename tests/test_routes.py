"""Décisions du graphe, testées sans aucun appel au modèle."""

import pytest

from candidagent.agents.comparateur import calculer_score, verifier_analyse
from candidagent.agents.extracteur import detecter_exclusion
from candidagent.routes import MAX_TOURS, route_apres_extraction, route_apres_relecture
from candidagent.schemas import Analyse, Exigences


def _exigences(**kw) -> Exigences:
    return Exigences(intitule="Stage", **kw)


@pytest.mark.parametrize(
    "champs, motif",
    [
        ({"anglais_exige": True}, "Anglais"),
        ({"nationalite_exigee": True}, "Nationalité"),
        ({"habilitation_exigee": True}, "Habilitation"),
        ({"alternance": True}, "Alternance"),
        ({"duree_mois": 2}, "Durée trop courte"),
    ],
)
def test_exclusions_detectees(champs, motif):
    assert motif in detecter_exclusion(_exigences(**champs))


@pytest.mark.parametrize("champs", [{}, {"duree_mois": 4}, {"duree_mois": 6}, {"duree_mois": None}])
def test_offre_recevable(champs):
    assert detecter_exclusion(_exigences(**champs)) is None


def test_route_offre_exclue():
    assert route_apres_extraction({"exclusion": "Anglais courant exigé"}) == "ecartee"
    assert route_apres_extraction({"exclusion": None}) == "comparateur"


def test_comparateur_ne_peut_pas_inventer_une_competence():
    # Le modèle prétend que LangGraph est présent : le CV ne le contient pas.
    cv = "Compétences : Python, Java, Spring Boot."
    analyse = Analyse(presentes=["Python", "LangGraph"], manquantes=[])
    presentes, manquantes = verifier_analyse(["Python", "LangGraph", "Docker"], analyse, cv)
    assert presentes == ["Python"]
    assert manquantes == ["LangGraph", "Docker"]
    assert calculer_score(presentes, manquantes) == 3.3


def test_route_relecture_sans_probleme():
    assert route_apres_relecture({"problemes": [], "tours": 0}) == "validation"


@pytest.mark.parametrize("tours", range(1, MAX_TOURS + 1))
def test_route_relecture_retour_redacteur(tours):
    assert route_apres_relecture({"problemes": ["phrase"], "tours": tours}) == "redacteur"


def test_route_relecture_boucle_bornee():
    etat = {"problemes": ["phrase"], "tours": MAX_TOURS + 1}
    assert route_apres_relecture(etat) == "validation"
