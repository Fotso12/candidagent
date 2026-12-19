# CandidAgent

[![CI](https://github.com/Fotso12/candidagent/actions/workflows/ci.yml/badge.svg)](https://github.com/Fotso12/candidagent/actions/workflows/ci.yml)

**En une phrase :** CandidAgent est un petit système multi-agents LangGraph qui lit une offre de stage, la compare à un CV et rédige une lettre de motivation, avec un agent relecteur qui renvoie la lettre au rédacteur dès qu'une phrase n'est pas justifiée par le CV, car un assistant de candidature qui invente des compétences est pire qu'inutile.

## Schéma du graphe

```mermaid
flowchart TD
    START([Offre + CV]) --> E[Extracteur<br/>exigences structurées]
    E -->|exclusion| X([Offre écartée])
    E -->|recevable| C[Comparateur<br/>score, présentes, manquantes]
    C --> R[Rédacteur<br/>brouillon de lettre]
    R --> L[Relecteur<br/>phrases non justifiées]
    L -->|invention détectée<br/>2 retours au plus| R
    L -->|lettre propre| V{{Validation humaine<br/>interrupt}}
    V -->|consigne de correction| R
    V -->|ok| FIN([Lettre validée])
```

| Agent | Entrée | Sortie | Règle |
| --- | --- | --- | --- |
| Extracteur | texte de l'offre | `Exigences` (stack, durée, début, lieu, critères d'exclusion) | sortie Pydantic, pas de texte libre |
| Comparateur | exigences + CV | score sur 10, compétences présentes et manquantes | une compétence n'est présente que si elle apparaît dans le CV |
| Rédacteur | analyse + CV + offre | brouillon de lettre | n'utilise que des faits du CV |
| Relecteur | brouillon + CV | liste des phrases non justifiées | si la liste n'est pas vide, retour au rédacteur |

Une offre est écartée d'office si elle exige un anglais courant, une nationalité, une habilitation, si c'est une alternance ou si elle dure moins de 4 mois.

## Lancer le projet

```bash
cp .env.example .env   # choisir LLM_PROVIDER=groq, ollama ou mistral
```

| `LLM_PROVIDER` | Ce qu'il faut | Remarque |
| --- | --- | --- |
| `groq` (défaut) | une clé gratuite sur [console.groq.com/keys](https://console.groq.com/keys) dans `GROQ_API_KEY` | rien à installer, convient à un PC modeste |
| `ollama` | Ollama et un modèle téléchargé | gratuit et hors ligne, mais demande une machine puissante |
| `mistral` | une clé API Mistral dans `MISTRAL_API_KEY` | |

### Avec Docker Compose

```bash
# Groq ou Mistral (API distante)
docker compose up
# Interface : http://localhost:8501

# Ou avec un modèle local Ollama (LLM_PROVIDER=ollama dans .env)
docker compose --profile ollama up -d
docker compose exec ollama ollama pull llama3.1:8b
```

### Sans Docker

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
streamlit run app/streamlit_app.py
# ou en ligne de commande :
candidagent --offre data/offres/01_genai_toulouse.md --cv data/cv_exemple.md
```

| Variable | Rôle | Défaut |
| --- | --- | --- |
| `LLM_PROVIDER` | `groq`, `ollama` ou `mistral` | `groq` |
| `GROQ_API_KEY` / `GROQ_MODEL` | clé et modèle Groq | vide, `openai/gpt-oss-120b` |
| `OLLAMA_MODEL` / `OLLAMA_BASE_URL` | modèle et adresse d'Ollama | `llama3.1:8b`, `http://localhost:11434` |
| `MISTRAL_API_KEY` / `MISTRAL_MODEL` | clé et modèle Mistral | vide, `mistral-small-latest` |

## Exemple

Les fichiers de `data/` sont des exemples rédigés pour la démonstration (un CV fictif et quatre offres) :

| Offre | Résultat attendu |
| --- | --- |
| `01_genai_toulouse.md` | analyse, lettre, puis validation |
| `02_data_lyon_anglais.md` | **Offre écartée** : anglais courant exigé |
| `03_alternance_paris.md` | **Offre écartée** : alternance |
| `04_backend_toulouse.md` | analyse, lettre, puis validation |

Sur l'offre GenAI, le comparateur classe par exemple Python, RAG, Docker et Git comme présents, LangGraph comme manquant. Le rédacteur ne peut alors parler de LangGraph que comme d'une compétence à apprendre. Une phrase du type « Je maîtrise LangGraph » est rejetée par le relecteur et la lettre repart au rédacteur.

<!-- Capture d'écran de l'interface Streamlit à ajouter : docs/capture.png -->

## Choix techniques

- **Sorties Pydantic** (`with_structured_output`) : l'extracteur, le comparateur et le relecteur renvoient des objets typés. Les décisions du graphe reposent sur des champs (`anglais_exige`, `duree_mois`, `justifiee`...) et non sur du texte à interpréter.
- **Le modèle propose, les règles tranchent** : une compétence n'est déclarée présente que si elle apparaît réellement dans le texte du CV, et toute phrase de la lettre qui cite une compétence manquante est signalée, même si le modèle relecteur l'a laissée passer. Seule exception : une phrase qui exprime l'envie d'apprendre.
- **Boucle bornée** : le compteur `tours` limite les retours relecteur → rédacteur à deux. Au-delà, la lettre part en validation avec les phrases problématiques affichées : c'est l'humain qui tranche, le graphe ne tourne jamais en rond.
- **`interrupt()` + checkpointer** : le nœud de validation met le graphe en pause (`InMemorySaver`), puis il reprend sur le même `thread_id` avec `Command(resume="ok")` ou avec une consigne de correction qui renvoie au rédacteur. Aucune lettre ne sort sans validation.
- **Prompts versionnés** : un fichier texte par agent dans `candidagent/prompts/`.

## Tests

```bash
pytest -q
```

Les tests n'appellent jamais un vrai modèle. `tests/fakes.py` fournit un `FauxModele` qui imite l'interface du modèle (`invoke`, `with_structured_output`) et renvoie des réponses fixes, comme un mock Mockito :

- `test_routes.py` : les décisions du graphe (exclusions, boucle bornée, validation), sans modèle ;
- `test_relecteur.py` : une lettre piégée qui cite une compétence absente du CV est rejetée et renvoyée au rédacteur ;
- `test_graph.py` : parcours complets (offre écartée, boucle de correction, interruption puis reprise, consigne humaine) ;
- `test_app.py` : l'interface Streamlit pilotée sans navigateur.
- `test_llm.py` : le choix du modèle selon `LLM_PROVIDER`.

GitHub Actions lance `ruff` et `pytest` à chaque push.

## Limites

- Pas de recherche d'offres : l'offre est collée à la main.
- Pas d'envoi automatique : la lettre est un brouillon à valider, copier et relire.
- La détection des compétences repose sur leur présence écrite dans le CV : une compétence réelle mais non écrite sera classée manquante, ce qui est voulu.
- `InMemorySaver` perd les conversations au redémarrage ; un checkpointer SQLite ou Postgres serait nécessaire en production.
- La qualité de l'extraction dépend du modèle choisi ; un petit modèle local peut mal lire une offre complexe.
- L'offre gratuite de Groq a des limites de requêtes par minute : une erreur 429 se règle en patientant un peu ou en changeant de `GROQ_MODEL`.

## Structure

```text
candidagent/
├── candidagent/
│   ├── state.py          # le TypedDict partagé
│   ├── schemas.py        # Exigences, Analyse, Relecture
│   ├── llm.py            # Groq, Ollama ou Mistral selon LLM_PROVIDER
│   ├── competences.py    # règles déterministes (présence dans le CV)
│   ├── agents/           # extracteur, comparateur, redacteur, relecteur
│   ├── prompts/          # un fichier texte par agent
│   ├── routes.py         # fonctions des arêtes conditionnelles
│   ├── graph.py          # StateGraph, validation humaine
│   └── cli.py            # lancement en ligne de commande
├── app/streamlit_app.py
├── data/                 # CV et offres d'exemple
└── tests/
```
