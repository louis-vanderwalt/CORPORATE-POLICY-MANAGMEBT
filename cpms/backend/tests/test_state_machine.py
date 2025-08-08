from app.services.state_machine import can_transition

def test_transitions():
    assert can_transition("Draft", "Under Review")
    assert not can_transition("Draft", "Published")
    assert can_transition("Active", "Review Due")
    assert not can_transition("Retired / Archived", "Active")