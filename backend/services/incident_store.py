from collections import defaultdict
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.anomaly.correlation import incident_scope
from backend.models.alert import Alert
from backend.models.incident import Incident


async def find_open_incident(db: AsyncSession, target: str) -> Incident | None:
    stmt = select(Incident).where(Incident.target == target, Incident.closed_at.is_(None))
    result = await db.execute(stmt)
    return result.scalars().first()


async def assign_incident(db: AsyncSession, alert: Alert) -> Incident:
    incident = await find_open_incident(db, alert.target)
    if incident is None:
        incident = Incident(target=alert.target, scope="local", opened_at=alert.opened_at)
        db.add(incident)
        await db.flush()
    alert.incident_id = incident.id
    result = await db.execute(select(Alert.agent_id).where(Alert.incident_id == incident.id))
    incident.scope = incident_scope(list(result.scalars().all()))
    return incident


async def close_incident_if_done(db: AsyncSession, incident_id: int | None) -> None:
    if incident_id is None:
        return
    stmt = select(Alert.id).where(Alert.incident_id == incident_id, Alert.closed_at.is_(None)).limit(1)
    result = await db.execute(stmt)
    if result.first() is not None:
        return
    incident = await db.get(Incident, incident_id)
    if incident is not None and incident.closed_at is None:
        incident.closed_at = datetime.now(timezone.utc)


async def list_incidents(db: AsyncSession, target: str | None = None, is_open: bool | None = None,
                         limit: int = 100) -> list[dict]:
    stmt = select(Incident)
    if target:
        stmt = stmt.where(Incident.target == target)
    if is_open is not None:
        stmt = stmt.where(Incident.closed_at.is_(None) if is_open else Incident.closed_at.is_not(None))
    stmt = stmt.order_by(Incident.opened_at.desc()).limit(limit)
    incidents = (await db.execute(stmt)).scalars().all()
    agents, metrics, counts = defaultdict(set), defaultdict(set), defaultdict(int)
    if incidents:
        rows = await db.execute(select(Alert.incident_id, Alert.agent_id, Alert.metric)
                                .where(Alert.incident_id.in_([incident.id for incident in incidents])))
        for incident_id, agent_id, metric in rows:
            agents[incident_id].add(agent_id)
            metrics[incident_id].add(metric)
            counts[incident_id] += 1
    return [{"id": incident.id, "target": incident.target, "scope": incident.scope,
             "opened_at": incident.opened_at, "closed_at": incident.closed_at,
             "agents": sorted(agents[incident.id]), "metrics": sorted(metrics[incident.id]),
             "alert_count": counts[incident.id]}
            for incident in incidents]
