"""Parcours du graphe avec un faux modèle : aucun appel réseau."""

from candidagent.graph import construire_graphe
from candidagent.schemas import Analyse, Exigences, Relecture
from tests.conftest import LETTRE_HONNETE, LETTRE_PIEGEE, relecture_ok
from tests.fakes import FauxModele


def _lettres_ecrites(modele: FauxModele) -> list[str]:
    return [prompt for nom, prompt in modele.appels if nom == "lettre"]


def test_offre_exclue_s_arrete(cv, offre):
    exigences = Exigences(intitule="Stage", stack=["Python"], anglais_exige=True)
    modele = FauxModele({Exigences: [exigences]}, lettres=["ne doit pas servir"])

    resultat = construire_graphe(modele).invoke({"offre": offre, "cv": cv, "tours": 0})

    assert resultat["decision"] == "ecartee"
    assert resultat["exclusion"] == "Anglais courant exigé"
    assert [nom for nom, _ in modele.appels] == ["Exigences"]  # ni comparateur, ni rédacteur


def test_lettre_honnete_sans_correction(cv, offre, exigences, analyse):
    modele = FauxModele(
        {Exigences: [exigences], Analyse: [analyse], Relecture: [relecture_ok()]},
        lettres=[LETTRE_HONNETE],
    )

    resultat = construire_graphe(modele).invoke({"offre": offre, "cv": cv, "tours": 0})

    assert resultat["presentes"] == ["Python", "Docker"]
    assert resultat["manquantes"] == ["LangGraph"]
    assert resultat["score"] == 6.7
    assert resultat["lettre"] == LETTRE_HONNETE
    assert resultat["problemes"] == []
    assert len(_lettres_ecrites(modele)) == 1


def test_boucle_de_correction(cv, offre, exigences, analyse):
    # 1er brouillon piégé, puis une version honnête.
    modele = FauxModele(
        {Exigences: [exigences], Analyse: [analyse], Relecture: [relecture_ok()]},
        lettres=[LETTRE_PIEGEE, LETTRE_HONNETE],
    )

    resultat = construire_graphe(modele).invoke({"offre": offre, "cv": cv, "tours": 0})

    prompts = _lettres_ecrites(modele)
    assert len(prompts) == 2
    assert resultat["lettre"] == LETTRE_HONNETE
    assert resultat["problemes"] == []
    # Le rédacteur a reçu la phrase rejetée pour sa deuxième version.
    assert "Je maîtrise LangGraph" in prompts[1]


def test_boucle_bornee_a_deux_retours(cv, offre, exigences, analyse):
    # Le rédacteur s'obstine : après 2 retours, le graphe s'arrête quand même.
    modele = FauxModele(
        {Exigences: [exigences], Analyse: [analyse], Relecture: [relecture_ok()]},
        lettres=[LETTRE_PIEGEE],
    )

    resultat = construire_graphe(modele).invoke({"offre": offre, "cv": cv, "tours": 0})

    assert len(_lettres_ecrites(modele)) == 3  # 1 brouillon + 2 corrections
    assert resultat["problemes"]  # restent visibles pour l'humain
    assert resultat["tours"] == 3
