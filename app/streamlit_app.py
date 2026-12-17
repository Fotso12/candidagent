"""Interface Streamlit : coller une offre, charger un CV, lire l'analyse, valider la lettre."""

import uuid
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from langgraph.types import Command

from candidagent.graph import construire_graphe
from candidagent.llm import get_llm

DATA = Path(__file__).resolve().parent.parent / "data"

load_dotenv()
st.set_page_config(page_title="CandidAgent", page_icon="📝", layout="wide")


@st.cache_resource
def graphe():
    # Un seul graphe compilé (et un seul InMemorySaver) pour toute l'application.
    return construire_graphe(get_llm())


def config() -> dict:
    return {"configurable": {"thread_id": st.session_state.thread_id}}


def lancer(offre: str, cv: str) -> None:
    st.session_state.thread_id = str(uuid.uuid4())
    st.session_state.resultat = graphe().invoke({"offre": offre, "cv": cv, "tours": 0}, config())


def reprendre(reponse: str) -> None:
    st.session_state.resultat = graphe().invoke(Command(resume=reponse), config())


st.title("CandidAgent")
st.caption(
    "Analyse une offre de stage, la compare à ton CV et rédige une lettre "
    "sans rien inventer. Rien n'est envoyé : tu valides chaque lettre."
)

col_offre, col_cv = st.columns(2)
with col_offre:
    exemples = sorted((DATA / "offres").glob("*.md"))
    choix = st.selectbox("Offre d'exemple", ["(coller une offre)"] + [p.name for p in exemples])
    defaut = "" if choix.startswith("(") else (DATA / "offres" / choix).read_text(encoding="utf-8")
    offre = st.text_area("Texte de l'offre", value=defaut, height=320)
with col_cv:
    fichier = st.file_uploader("CV (Markdown ou texte)", type=["md", "txt"])
    cv_defaut = (DATA / "cv_exemple.md").read_text(encoding="utf-8")
    cv = st.text_area(
        "Texte du CV",
        value=fichier.read().decode("utf-8") if fichier else cv_defaut,
        height=320,
    )

if st.button("Analyser l'offre", type="primary", disabled=not (offre.strip() and cv.strip())):
    with st.spinner("Les agents travaillent..."):
        lancer(offre, cv)

resultat = st.session_state.get("resultat")
if resultat:
    st.divider()
    if resultat.get("decision") == "ecartee":
        st.error(f"Offre écartée : {resultat['exclusion']}")
    else:
        exigences = resultat.get("exigences")
        if exigences:
            st.subheader(f"{exigences.intitule} · {exigences.lieu or 'lieu non précisé'}")
        m1, m2, m3 = st.columns(3)
        m1.metric("Score d'adéquation", f"{resultat.get('score', 0)}/10")
        m2.metric("Compétences présentes", len(resultat.get("presentes", [])))
        m3.metric("Compétences manquantes", len(resultat.get("manquantes", [])))
        st.write("**Présentes :** " + (", ".join(resultat.get("presentes", [])) or "aucune"))
        st.write("**Manquantes :** " + (", ".join(resultat.get("manquantes", [])) or "aucune"))

        st.subheader("Lettre de motivation")
        if resultat.get("problemes"):
            st.warning("Le relecteur n'a pas pu justifier ces phrases avec le CV :")
            for phrase in resultat["problemes"]:
                st.markdown(f"- {phrase}")
        st.text_area("Brouillon", value=resultat.get("lettre", ""), height=360, disabled=True)

        if "__interrupt__" in resultat:
            st.subheader("Validation")
            consigne = st.text_input("Consigne de correction (laisse vide pour valider)")
            c1, c2 = st.columns(2)
            if c1.button("Valider la lettre", type="primary"):
                reprendre("ok")
                st.rerun()
            if c2.button("Demander une correction", disabled=not consigne.strip()):
                with st.spinner("Réécriture..."):
                    reprendre(consigne)
                st.rerun()
        elif resultat.get("decision") == "validee":
            st.success("Lettre validée. Tu peux la copier ou la télécharger.")
            st.download_button("Télécharger la lettre", resultat["lettre"], "lettre.txt")
