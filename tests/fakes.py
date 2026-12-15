"""Faux modèle : renvoie des réponses fixes, sans réseau ni vrai LLM."""

from collections import defaultdict, deque

from langchain_core.messages import AIMessage
from pydantic import BaseModel


class _Structure:
    def __init__(self, parent: "FauxModele", schema: type[BaseModel]):
        self.parent = parent
        self.schema = schema

    def invoke(self, prompt):
        self.parent.appels.append((self.schema.__name__, prompt))
        file = self.parent.reponses[self.schema]
        reponse = file.popleft() if len(file) > 1 else file[0]
        assert isinstance(reponse, self.schema)
        return reponse


class FauxModele:
    """Remplace le modèle de chat.

    - with_structured_output(Schema).invoke(...) renvoie les objets fournis pour ce schéma ;
    - invoke(...) renvoie les lettres fournies, l'une après l'autre (la dernière se répète).
    """

    def __init__(self, structures: dict[type[BaseModel], list[BaseModel]], lettres: list[str]):
        self.reponses = defaultdict(deque, {k: deque(v) for k, v in structures.items()})
        self.lettres = deque(lettres)
        self.appels: list[tuple[str, str]] = []

    def with_structured_output(self, schema):
        return _Structure(self, schema)

    def invoke(self, prompt):
        self.appels.append(("lettre", prompt))
        texte = self.lettres.popleft() if len(self.lettres) > 1 else self.lettres[0]
        return AIMessage(content=texte)
