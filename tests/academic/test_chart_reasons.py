from src.academic.features import chart_reasons


def test_chart_reasons_use_real_values_and_skip_lowering_drivers():
    f = {"assessments_due_count": 3, "assessments_submitted_count": 1, "days_since_last_activity": 42,
         "mean_assessment_score": 55}
    drivers = [{"feature": "mean_assessment_score", "direction": "lowers", "share": 0.4},
               {"feature": "assessment_submission_rate", "direction": "raises", "share": 0.3},
               {"feature": "weighted_score_accumulated", "direction": "raises", "share": 0.25},
               {"feature": "days_since_last_activity", "direction": "raises", "share": 0.2}]
    assert chart_reasons(f, drivers) == ["2 of 3 assignments not submitted", "last active 42 days ago"]


def test_chart_reasons_singular_forms():
    f = {"active_days": 1, "recent_clicks_window": 1}
    drivers = [{"feature": "active_days", "direction": "raises", "share": 0.5},
               {"feature": "recent_clicks_window", "direction": "raises", "share": 0.4}]
    assert chart_reasons(f, drivers) == ["1 active day online so far", "1 click online in the last 14 days"]
