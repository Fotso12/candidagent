"""Choix du modèle selon LLM_PROVIDER, sans appel réseau."""

import pytest

from candidagent.llm import get_llm


def test_groq_par_defaut(monkeypatch):
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    monkeypatch.setenv("GROQ_API_KEY", "cle-de-test")
    assert type(get_llm()).__name__ == "ChatGroq"


def test_groq_sans_cle(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "groq")
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="GROQ_API_KEY"):
        get_llm()


def test_ollama(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "ollama")
    assert type(get_llm()).__name__ == "ChatOllama"


def test_fournisseur_inconnu(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "autre")
    with pytest.raises(ValueError, match="groq, ollama ou mistral"):
        get_llm()
