"""Règles déterministes qui ne dépendent pas du modèle.

Ces fonctions servent de garde-fou : même si le modèle se trompe, une compétence
n'est jamais déclarée « présente » si elle n'apparaît pas dans le CV, et une
lettre qui cite une compétence manquante est toujours signalée.
"""

import re
import unicodedata


def normaliser(texte: str) -> str:
    """Minuscules, sans accents, ponctuation réduite à des espaces."""
    sans_accents = unicodedata.normalize("NFKD", texte)
    sans_accents = "".join(c for c in sans_accents if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9+#.]+", " ", sans_accents.lower()).strip()


def apparait_dans(competence: str, texte: str) -> bool:
    """Vrai si la compétence apparaît comme un mot ou une expression entière du texte.

    Une précision entre parenthèses est ignorée :
    « LangGraph (multi-agents) » cherche « LangGraph ».
    """
    cible = normaliser(re.sub(r"\(.*?\)", " ", competence))
    if not cible:
        return False
    motif = r"(?<![a-z0-9+#])" + re.escape(cible) + r"(?![a-z0-9+#])"
    return re.search(motif, normaliser(texte)) is not None


def decouper_phrases(texte: str) -> list[str]:
    """Découpe une lettre en phrases (assez simple pour une lettre de motivation)."""
    morceaux = re.split(r"(?<=[.!?])\s+|\n+", texte)
    return [m.strip() for m in morceaux if m.strip()]


MARQUEURS_APPRENTISSAGE = (
    "apprendre",
    "decouvrir",
    "me former",
    "monter en competence",
    "pas encore",
    "souhaite approfondir",
)


def exprime_apprentissage(phrase: str) -> bool:
    """Vrai si la phrase parle d'apprendre une compétence et non de la maîtriser."""
    p = normaliser(phrase)
    return any(m in p for m in MARQUEURS_APPRENTISSAGE)
