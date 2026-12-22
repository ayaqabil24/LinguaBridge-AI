from app import nlp
import pytest
from launch import wait
from unittest.mock import Mock


def test_network_failure():
    p = Mock()
    p.poll.return_value = 1
    with pytest.raises(RuntimeError):
        wait("http://127.0.0.1:1", p)


def test_preprocess():
    r = nlp.analyze("Merci    pour votre excellente aide", None, "priorite")
    assert r["original"].startswith("Merci    ") and r["priorite"] == "Faible"


def test_no_translation():
    assert nlp.translate("Exemple", "fr", None) is None


@pytest.mark.parametrize("dst", list(nlp.LANG))
def test_destinations(dst):
    src, t = (
        ("fr", "Le colis arrivera demain matin.")
        if dst == "en"
        else ("en", "The package will arrive tomorrow morning.")
    )
    assert nlp.translate(t, src, dst) not in (None, "", t)
