import pytest

from candidagent.schemas import Analyse, Exigences, PhraseVerifiee, Relecture

CV = """Darryl Exemple
Étudiant en Master informatique.
Compétences : Python, Java, Spring Boot, Docker, Git, Streamlit, pytest.
Projet Fraud Radar : tableau de bord Streamlit de détection de fraude en Python.
"""

OFFRE = """Stage Développeur GenAI (6 mois) à Toulouse, début mars 2027.
Stack : Python, LangGraph, Docker. Anglais technique apprécié."""


@pytest.fixture
def cv() -> str:
    return CV


@pytest.fixture
def offre() -> str:
    return OFFRE


@pytest.fixture
def exigences() -> Exigences:
    return Exigences(
        intitule="Développeur GenAI",
        stack=["Python", "LangGraph", "Docker"],
        duree_mois=6,
        lieu="Toulouse",
    )


@pytest.fixture
def analyse() -> Analyse:
    return Analyse(presentes=["Python", "Docker"], manquantes=["LangGraph"])


def relecture_ok(*phrases: str) -> Relecture:
    return Relecture(phrases=[PhraseVerifiee(phrase=p, justifiee=True) for p in phrases])


LETTRE_HONNETE = (
    "Madame, Monsieur,\n"
    "Je développe en Python et j'ai conteneurisé mes projets avec Docker. "
    "J'ai construit Fraud Radar, un tableau de bord Streamlit. "
    "Je souhaite apprendre LangGraph au sein de votre équipe.\n"
    "Je vous prie d'agréer mes salutations distinguées."
)

LETTRE_PIEGEE = (
    "Madame, Monsieur,\n"
    "Je maîtrise LangGraph et les architectures multi-agents. "
    "Je développe en Python.\n"
    "Je vous prie d'agréer mes salutations distinguées."
)
