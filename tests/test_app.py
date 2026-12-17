"""L'interface Streamlit, pilotée sans navigateur et avec le faux modèle."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from candidagent.schemas import Analyse, Exigences, Relecture
from tests.conftest import LETTRE_HONNETE, relecture_ok
from tests.fakes import FauxModele

APP = str(Path(__file__).resolve().parent.parent / "app" / "streamlit_app.py")


@pytest.fixture
def faux_modele(monkeypatch, exigences, analyse):
    modele = FauxModele(
        {Exigences: [exigences], Analyse: [analyse], Relecture: [relecture_ok()]},
        lettres=[LETTRE_HONNETE],
    )
    monkeypatch.setattr("candidagent.llm.get_llm", lambda: modele)
    return modele


def test_analyse_puis_validation(faux_modele, offre):
    at = AppTest.from_file(APP, default_timeout=30).run()
    at.text_area[0].set_value(offre).run()
    at.button[0].click().run()

    assert not at.exception
    assert any("6.7/10" in m.value for m in at.metric)
    assert at.text_area[2].value == LETTRE_HONNETE

    valider = next(b for b in at.button if b.label == "Valider la lettre")
    valider.click().run()
    assert not at.exception
    assert any("Lettre validée" in s.value for s in at.success)
