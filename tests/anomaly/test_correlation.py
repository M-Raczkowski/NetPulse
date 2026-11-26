from backend.anomaly.correlation import incident_scope


def test_one_agent_is_local():
    assert incident_scope(["agent-1"]) == "local"


def test_same_agent_with_several_alerts_is_local():
    assert incident_scope(["agent-1", "agent-1", "agent-1"]) == "local"


def test_two_agents_are_shared():
    assert incident_scope(["agent-1", "agent-2"]) == "shared"


def test_three_agents_with_repeated_alerts_are_shared():
    assert incident_scope(["agent-1", "agent-2", "agent-2", "agent-3"]) == "shared"


def test_no_agents_is_local():
    assert incident_scope([]) == "local"
