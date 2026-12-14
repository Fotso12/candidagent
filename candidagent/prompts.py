"""Chargement des prompts, rangés un par fichier dans candidagent/prompts/."""

from functools import cache
from importlib.resources import files


@cache
def charger_prompt(nom: str) -> str:
    return files("candidagent").joinpath("prompts", f"{nom}.txt").read_text(encoding="utf-8")
