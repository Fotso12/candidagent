# CandidAgent

Système multi-agents LangGraph (Python) qui lit une offre de stage, la compare à un CV et rédige une lettre de motivation sans jamais inventer de compétence.

> Projet en cours de construction.

## Avancement

- [x] Socle : configuration, choix du modèle (Groq, Ollama ou Mistral), état partagé, schémas Pydantic
- [x] Agent Extracteur : offre → exigences structurées et critères d'exclusion
- [x] Agent Comparateur et premier graphe (décision « offre écartée »)
- [x] Agents Rédacteur et Relecteur, boucle de correction bornée à 2 retours
- [x] Validation humaine (interrupt puis reprise) et interface Streamlit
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

## Lancer CandidAgent

```bash
pip install -e ".[dev]"
streamlit run app/streamlit_app.py      # interface : http://localhost:8501
# ou en ligne de commande :
candidagent --offre data/offres/01_genai_toulouse.md --cv data/cv_exemple.md
candidagent --offre data/offres/02_data_lyon_anglais.md --cv data/cv_exemple.md   # offre écartée
```

Le graphe s'arrête avant toute lettre finale (`interrupt()`) : réponds « ok » pour valider, ou écris une consigne de correction, et il repart vers le rédacteur sur le même `thread_id` (`Command(resume=...)`).

## Tests

```bash
pytest -q
```

Les tests n'appellent jamais un vrai modèle : `tests/fakes.py` fournit un faux modèle qui renvoie des réponses fixes. `tests/test_relecteur.py` vérifie qu'une lettre piégée, qui cite une compétence absente du CV, est rejetée et renvoyée au rédacteur.

Les fichiers de `data/` sont des exemples rédigés pour la démonstration (un CV fictif et quatre offres).
