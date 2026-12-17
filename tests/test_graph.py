"""Parcours complets du graphe avec un faux modèle : aucun appel réseau."""

import uuid

from langgraph.types import Command

from candidagent.graph import construire_graphe
from candidagent.schemas import Analyse, Exigences, Relecture
from tests.conftest import LETTRE_HONNETE, LETTRE_PIEGEE, relecture_ok
from tests.fakes import FauxModele


def _config():
    return {"configurable": {"thread_id": str(uuid.uuid4())}}


def _noeuds_executes(modele: FauxModele) -> list[str]:
    return [nom for nom, _ in modele.appels]


def test_offre_exclue_s_arrete(cv, offre):
    exigences = Exigences(intitule="Stage", stack=["Python"], anglais_exige=True)
    modele = FauxModele({Exigences: [exigences]}, lettres=["ne doit pas servir"])
    graphe = construire_graphe(modele)

    resultat = graphe.invoke({"offre": offre, "cv": cv, "tours": 0}, _config())

    assert resultat["decision"] == "ecartee"
    assert resultat["exclusion"] == "Anglais courant exigé"
    assert "__interrupt__" not in resultat
    assert _noeuds_executes(modele) == ["Exigences"]  # ni comparateur, ni rédacteur


def test_parcours_complet_avec_validation(cv, offre, exigences, analyse):
    modele = FauxModele(
        {Exigences: [exigences], Analyse: [analyse], Relecture: [relecture_ok()]},
        lettres=[LETTRE_HONNETE],
    )
    graphe = construire_graphe(modele)
    config = _config()

    resultat = graphe.invoke({"offre": offre, "cv": cv, "tours": 0}, config)

    # Le graphe s'arrête pour la validation humaine.
    assert "__interrupt__" in resultat
    assert resultat["__interrupt__"][0].value["lettre"] == LETTRE_HONNETE
    assert resultat["score"] == 6.7
    assert resultat["presentes"] == ["Python", "Docker"]
    assert resultat["manquantes"] == ["LangGraph"]

    # Reprise sur le même thread_id avec « ok ».
    final = graphe.invoke(Command(resume="ok"), config)
    assert final["decision"] == "validee"
    assert "__interrupt__" not in final


def test_boucle_de_correction_puis_validation(cv, offre, exigences, analyse):
    # 1er brouillon piégé, puis une version honnête.
    modele = FauxModele(
        {Exigences: [exigences], Analyse: [analyse], Relecture: [relecture_ok()]},
        lettres=[LETTRE_PIEGEE, LETTRE_HONNETE],
    )
    graphe = construire_graphe(modele)

    resultat = graphe.invoke({"offre": offre, "cv": cv, "tours": 0}, _config())

    assert _noeuds_executes(modele).count("lettre") == 2
    assert resultat["lettre"] == LETTRE_HONNETE
    assert resultat["problemes"] == []
    assert "__interrupt__" in resultat
    # Le rédacteur a reçu la phrase rejetée pour sa deuxième version.
    deuxieme_prompt = [p for nom, p in modele.appels if nom == "lettre"][1]
    assert "Je maîtrise LangGraph" in deuxieme_prompt


def test_boucle_bornee_a_deux_retours(cv, offre, exigences, analyse):
    # Le rédacteur s'obstine : après 2 retours, la lettre part quand même en validation.
    modele = FauxModele(
        {Exigences: [exigences], Analyse: [analyse], Relecture: [relecture_ok()]},
        lettres=[LETTRE_PIEGEE],
    )
    graphe = construire_graphe(modele)

    resultat = graphe.invoke({"offre": offre, "cv": cv, "tours": 0}, _config())

    assert _noeuds_executes(modele).count("lettre") == 3  # 1 brouillon + 2 corrections
    assert resultat["problemes"]  # affichés à l'humain
    assert resultat["__interrupt__"][0].value["problemes"] == resultat["problemes"]


def test_consigne_humaine_renvoie_au_redacteur(cv, offre, exigences, analyse):
    modele = FauxModele(
        {Exigences: [exigences], Analyse: [analyse], Relecture: [relecture_ok()]},
        lettres=[LETTRE_HONNETE, LETTRE_HONNETE + "\nPS : version courte."],
    )
    graphe = construire_graphe(modele)
    config = _config()

    graphe.invoke({"offre": offre, "cv": cv, "tours": 0}, config)
    resultat = graphe.invoke(Command(resume="Raccourcis le deuxième paragraphe."), config)

    # Nouvelle pause de validation avec la lettre réécrite.
    assert "__interrupt__" in resultat
    assert resultat["lettre"].endswith("version courte.")
    prompt_correction = [p for nom, p in modele.appels if nom == "lettre"][1]
    assert "Raccourcis le deuxième paragraphe." in prompt_correction

    final = graphe.invoke(Command(resume="ok"), config)
    assert final["decision"] == "validee"
