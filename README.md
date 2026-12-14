# CandidAgent

Système multi-agents LangGraph (Python) qui lit une offre de stage, la compare à un CV et rédige une lettre de motivation sans jamais inventer de compétence.

> Projet en cours de construction.

## Avancement

- [x] Socle : configuration, choix du modèle (Groq, Ollama ou Mistral), état partagé, schémas Pydantic
- [x] Agent Extracteur : offre → exigences structurées et critères d'exclusion
- [ ] Agent Comparateur et premier graphe
- [ ] Agents Rédacteur et Relecteur, boucle de correction
- [ ] Validation humaine et interface Streamlit
- [ ] Docker, CI et documentation complète

## Essayer l'extracteur

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env   # LLM_PROVIDER=groq, ollama ou mistral
python -m candidagent.agents.extracteur data/offres/*.md
```

### Choix du modèle

| `LLM_PROVIDER` | Ce qu'il faut | Remarque |
| --- | --- | --- |
| `groq` (défaut) | une clé gratuite sur [console.groq.com/keys](https://console.groq.com/keys) dans `GROQ_API_KEY` | rien à installer, convient à un PC modeste |
| `ollama` | [Ollama](https://ollama.com) installé et un modèle téléchargé | gratuit et hors ligne, mais demande une machine puissante |
| `mistral` | une clé API Mistral dans `MISTRAL_API_KEY` | |

Les fichiers de `data/` sont des exemples rédigés pour la démonstration (un CV fictif et quatre offres).
