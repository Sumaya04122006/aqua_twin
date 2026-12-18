from pathlib import Path
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).parent.parent / "app.py")

def test_every_page_renders_and_state_persists():
    at = AppTest.from_file(APP, default_timeout=120).run()
    for page in at.sidebar.radio[0].options:
        at.sidebar.radio[0].set_value(page).run()
        assert not at.exception, page
    at.number_input(key="area").set_value(20.0).run()
    at.sidebar.radio[0].set_value("Command Center").run()
    assert "20" in at.markdown[2].value or any("20 ha" in m.value for m in at.markdown)

def test_invalid_inputs_do_not_crash():
    at = AppTest.from_file(APP, default_timeout=120).run()
    at.sidebar.radio[0].set_value("Optimiser").run()
    at.session_state["max_eff"] = 40
    at.session_state["min_eff"] = 90
    at.run()
    assert not at.exception


def test_page_only_controls_keep_their_value_across_pages():
    at = AppTest.from_file(APP, default_timeout=120).run()
    at.sidebar.radio[0].set_value("Optimiser").run()
    at.slider(key="w_target_cut").set_value(55).run()
    at.sidebar.radio[0].set_value("Command Center").run()
    at.sidebar.radio[0].set_value("Optimiser").run()
    assert at.slider(key="w_target_cut").value == 55 and not at.exception


def test_reports_survive_invalid_optimiser_limits():
    at = AppTest.from_file(APP, default_timeout=120).run()
    at.session_state["max_eff"] = 40
    at.session_state["min_eff"] = 90
    at.sidebar.radio[0].set_value("Reports & Data").run()
    assert not at.exception


def test_monthly_toggle_keeps_manual_et0():
    at = AppTest.from_file(APP, default_timeout=120).run()
    at.toggle(key="monthly").set_value(False).run()
    at.number_input(key="et0").set_value(9.5).run()
    at.toggle(key="monthly").set_value(True).run()
    at.toggle(key="monthly").set_value(False).run()
    assert at.number_input(key="et0").value == 9.5 and not at.exception


def test_deleting_every_scenario_does_not_crash():
    at = AppTest.from_file(APP, default_timeout=120).run()
    at.sidebar.radio[0].set_value("Scenario Lab").run()
    at.session_state["removed"] = list(at.session_state["removed"]) + ["Baseline", "Improved efficiency",
                                                                       "Alternative water", "Combined strategy"]
    at.run()
    assert not at.exception
