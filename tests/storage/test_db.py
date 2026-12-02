"""SQLite check-in store tests (in memory and on disk)."""

from src.checkin.report import build_report
from src.checkin.session import CheckinEngine
from src.storage.db import CheckinStore

DRIVERS = [{"feature": "active_days", "direction": "raises", "share": 0.3}]


def _finished_state():
    engine = CheckinEngine(None, max_questions=6)
    state = engine.start(student_key="AAA-2014J-7", checkpoint="week_4", drivers=DRIVERS, features={"active_days": 3})
    while state.status == "active":
        engine.answer(state, "I log in on weekends when my shifts allow it.")
    return state


def test_state_and_report_round_trip(tmp_path):
    store = CheckinStore(tmp_path / "checkins.db")
    state = _finished_state()
    store.save_state(state)
    assert store.get_state(state.id).to_dict() == state.to_dict()

    assert store.list_checkins("AAA-2014J-7")[0]["has_report"] is False
    report = build_report(state)
    store.save_report(state.id, report)
    assert store.get_report(state.id) == report
    listed = store.list_checkins("AAA-2014J-7")[0]
    assert listed["has_report"] and listed["urgent"] is False and listed["status"] == "completed"
    store.close()


def test_updates_overwrite_and_unknown_ids_return_none():
    store = CheckinStore(":memory:")
    engine = CheckinEngine(None)
    state = engine.start(student_key="k", checkpoint="week_8", drivers=DRIVERS, features={})
    store.save_state(state)
    engine.answer(state, "I study after dinner most days.")
    store.save_state(state)
    assert len(store.get_state(state.id).turns) == len(state.turns)
    assert len(store.list_checkins()) == 1
    assert store.get_state("missing") is None and store.get_report("missing") is None
