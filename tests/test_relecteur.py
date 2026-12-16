"""Une lettre piégée (compétence absente du CV) doit être rejetée et renvoyée au rédacteur."""

from candidagent.agents.comparateur import verifier_analyse
from candidagent.agents.relecteur import creer_relecteur, phrases_citant_manquantes
from candidagent.routes import route_apres_relecture
from candidagent.schemas import Analyse, PhraseVerifiee, Relecture
from tests.conftest import LETTRE_HONNETE, LETTRE_PIEGEE, relecture_ok
from tests.fakes import FauxModele


def test_garde_fou_detecte_competence_inventee():
    problemes = phrases_citant_manquantes(LETTRE_PIEGEE, ["LangGraph"])
    assert problemes == ["Je maîtrise LangGraph et les architectures multi-agents."]


def test_garde_fou_accepte_envie_d_apprendre():
    assert phrases_citant_manquantes(LETTRE_HONNETE, ["LangGraph"]) == []


def test_lettre_piegee_rejetee_meme_si_le_modele_la_laisse_passer(cv):
    # Le modèle se trompe et dit que tout est justifié : le garde-fou doit quand même bloquer.
    modele = FauxModele({Relecture: [relecture_ok("Je maîtrise LangGraph")]}, lettres=[""])
    relecteur = creer_relecteur(modele)
    etat = {"cv": cv, "lettre": LETTRE_PIEGEE, "manquantes": ["LangGraph"], "tours": 0}

    sortie = relecteur(etat)

    assert sortie["problemes"]
    assert sortie["tours"] == 1
    assert route_apres_relecture({**etat, **sortie}) == "redacteur"


def test_phrase_rejetee_par_le_modele(cv):
    rejet = Relecture(
        phrases=[
            PhraseVerifiee(phrase="J'ai 5 ans d'expérience.", justifiee=False, raison="absent")
        ]
    )
    relecteur = creer_relecteur(FauxModele({Relecture: [rejet]}, lettres=[""]))
    sortie = relecteur({"cv": cv, "lettre": "J'ai 5 ans d'expérience.", "manquantes": []})
    assert sortie["problemes"] == ["J'ai 5 ans d'expérience."]


def test_lettre_honnete_acceptee(cv):
    relecteur = creer_relecteur(FauxModele({Relecture: [relecture_ok()]}, lettres=[""]))
    etat = {"cv": cv, "lettre": LETTRE_HONNETE, "manquantes": ["LangGraph"], "tours": 0}
    sortie = relecteur(etat)
    assert sortie == {"problemes": [], "tours": 0}
    assert route_apres_relecture({**etat, **sortie}) == "validation"


def test_comparateur_ne_peut_pas_inventer_une_competence(cv):
    # Le modèle prétend que LangGraph est présent : le CV ne le contient pas.
    analyse = Analyse(presentes=["Python", "LangGraph"], manquantes=[])
    presentes, manquantes = verifier_analyse(["Python", "LangGraph", "Docker"], analyse, cv)
    assert presentes == ["Python"]
    assert manquantes == ["LangGraph", "Docker"]
