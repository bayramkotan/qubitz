"""Every on-screen concept has a complete card in both languages."""
from qubitz import i18n
from qubitz.content import concepts
from qubitz.core import GATES


def test_cards_complete():
    assert len(concepts.C) >= 30
    for cid in concepts.C:
        for lang in i18n.STRINGS:
            card = concepts.card(cid, lang)
            for key in ("title", "short", *concepts.LEVELS):
                assert card[key].strip(), (cid, lang, key)
            for rid in card["related"]:
                assert rid in concepts.C, (cid, rid)


def test_every_gate_has_a_card_with_a_demo():
    for g in GATES:
        assert concepts.C[g]["action"] == ("gate", g)


def test_terms_link_lesson_words():
    assert concepts.find_by_term("süperpozisyonundadır") == "superposition"
    assert concepts.find_by_term("Bloch küresi") == "bloch"
    assert concepts.find_by_term("Hadamard") == "H"
    assert concepts.find_by_term("measurement") == "measurement"
    assert concepts.find_by_term("xyzzy") is None


def test_lesson_has_expert_notes():
    for lang in ("tr", "en"):
        for i in range(1, 9):
            assert i18n.STRINGS[lang][f"m1.s{i}.expert"]


def test_languages_have_same_keys():
    assert set(i18n.STRINGS["tr"]) == set(i18n.STRINGS["en"])


def test_ui_translations_complete_and_fall_back():
    from qubitz.content import ui_translations as ui
    for key, row in ui.T.items():
        assert key in i18n.STRINGS["en"], key
        assert len(row) == len(ui.LANGS) and all(x.strip() for x in row), key
        en = i18n.STRINGS["en"][key]
        for x in row:  # same {placeholders} as English
            import re
            assert set(re.findall(r"{(\w+)}", x)) == set(re.findall(r"{(\w+)}", en)), (key, x)
    i18n._lang = "de"
    assert i18n.t("act.quit") == "Beenden"
    assert i18n.t("m1.s1.title") == i18n.STRINGS["en"]["m1.s1.title"]   # lessons fall back to English
    assert i18n.is_rtl("ar") and not i18n.is_rtl("de")
    i18n._lang = None
