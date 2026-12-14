"""Choix du modèle de langage selon la variable d'environnement LLM_PROVIDER.

Groq et Mistral sont des API distantes (rien à installer en local), Ollama fait tourner
un modèle sur la machine.
"""

import os

from langchain_core.language_models.chat_models import BaseChatModel


def get_llm() -> BaseChatModel:
    """Renvoie un modèle de chat Groq (par défaut), Ollama ou Mistral."""
    provider = os.getenv("LLM_PROVIDER", "groq").strip().lower()

    if provider == "groq":
        from langchain_groq import ChatGroq

        if not os.getenv("GROQ_API_KEY"):
            raise RuntimeError("GROQ_API_KEY est vide : renseigne-la dans .env")
        return ChatGroq(
            model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
            temperature=0,
        )

    if provider == "ollama":
        from langchain_ollama import ChatOllama

        return ChatOllama(
            model=os.getenv("OLLAMA_MODEL", "llama3.1:8b"),
            base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
            temperature=0,
        )

    if provider == "mistral":
        from langchain_mistralai import ChatMistralAI

        if not os.getenv("MISTRAL_API_KEY"):
            raise RuntimeError("MISTRAL_API_KEY est vide : renseigne-la dans .env")
        return ChatMistralAI(
            model=os.getenv("MISTRAL_MODEL", "mistral-small-latest"),
            temperature=0,
        )

    raise ValueError(f"LLM_PROVIDER inconnu : {provider!r} (attendu : groq, ollama ou mistral)")
