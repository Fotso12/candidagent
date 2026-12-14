"""Modèles Pydantic : les agents renvoient ces objets, jamais du texte libre."""

from pydantic import BaseModel, Field


class Exigences(BaseModel):
    """Exigences structurées extraites d'une offre de stage."""

    intitule: str = Field(description="Intitulé du poste")
    entreprise: str | None = Field(default=None, description="Nom de l'entreprise si indiqué")
    stack: list[str] = Field(
        default_factory=list,
        description="Compétences techniques demandées (langages, frameworks, outils, méthodes)",
    )
    duree_mois: int | None = Field(default=None, description="Durée du stage en mois")
    date_debut: str | None = Field(default=None, description="Date de début telle qu'écrite")
    lieu: str | None = Field(default=None, description="Ville ou lieu du stage")
    anglais_exige: bool = Field(
        default=False, description="Vrai si un anglais courant ou bilingue est obligatoire"
    )
    nationalite_exigee: bool = Field(
        default=False, description="Vrai si une nationalité précise est obligatoire"
    )
    habilitation_exigee: bool = Field(
        default=False,
        description="Vrai si une habilitation de sécurité (secret défense...) est exigée",
    )
    alternance: bool = Field(
        default=False, description="Vrai si le poste est une alternance ou un apprentissage"
    )


class Analyse(BaseModel):
    """Résultat du comparateur."""

    presentes: list[str] = Field(
        default_factory=list, description="Compétences de l'offre qui figurent dans le CV"
    )
    manquantes: list[str] = Field(
        default_factory=list, description="Compétences de l'offre absentes du CV"
    )


class PhraseVerifiee(BaseModel):
    phrase: str = Field(description="La phrase de la lettre, recopiée telle quelle")
    justifiee: bool = Field(description="Vrai si un fait du CV justifie cette phrase")
    raison: str = Field(default="", description="Pourquoi la phrase est ou n'est pas justifiée")


class Relecture(BaseModel):
    """Verdict du relecteur, phrase par phrase."""

    phrases: list[PhraseVerifiee] = Field(default_factory=list)
