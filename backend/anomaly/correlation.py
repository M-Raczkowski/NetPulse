def incident_scope(agent_ids: list[str]) -> str:
    return "shared" if len(set(agent_ids)) >= 2 else "local"
