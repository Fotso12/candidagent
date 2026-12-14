# CandidAgent

Système multi-agents LangGraph (Python) qui lit une offre de stage, la compare à un CV et rédige une lettre de motivation sans jamais inventer de compétence.

> Projet en cours de construction.

## Avancement

- [x] Socle : configuration, choix du modèle (Ollama ou Mistral), état partagé, schémas Pydantic
- [x] Agent Extracteur : offre → exigences structurées et critères d'exclusion
- [ ] Agent Comparateur et premier graphe
- [ ] Agents Rédacteur et Relecteur, boucle de correction
- [ ] Validation humaine et interface Streamlit
- [ ] Docker, CI et documentation complète

## Essayer l'extracteur

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env   # LLM_PROVIDER=ollama ou mistral
python -m candidagent.agents.extracteur data/offres/*.md
```

Les fichiers de `data/` sont des exemples rédigés pour la démonstration (un CV fictif et quatre offres).
