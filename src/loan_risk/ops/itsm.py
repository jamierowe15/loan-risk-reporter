# SPDX-License-Identifier: MIT
"""ITIL incident / problem / change records in a ServiceNow-compatible shape.

* Priority comes from the standard ITIL impact x urgency matrix.
* Records serialise to the field names of ServiceNow's incident/problem/change_request tables,
  so the same payload could be POSTed to /api/now/table/incident.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from typing import Literal

Level = Literal[1, 2, 3]

# ITIL priority matrix: (impact, urgency) -> priority 1 (Critical) .. 5 (Planning)
PRIORITY = {
    (1, 1): 1,
    (1, 2): 2,
    (1, 3): 3,
    (2, 1): 2,
    (2, 2): 3,
    (2, 3): 4,
    (3, 1): 3,
    (3, 2): 4,
    (3, 3): 5,
}
PRIORITY_LABEL = {
    1: "1 - Critical",
    2: "2 - High",
    3: "3 - Moderate",
    4: "4 - Low",
    5: "5 - Planning",
}
RESPONSE_SLA_MIN = {1: 15, 2: 30, 3: 240, 4: 480, 5: 1440}


def priority(impact: Level, urgency: Level) -> int:
    return PRIORITY[(impact, urgency)]


@dataclass
class Incident:
    short_description: str
    description: str
    impact: Level
    urgency: Level
    cmdb_ci: str = "loan-risk-reporter"
    assignment_group: str = "Production Support"
    category: str = "Software"
    state: str = "New"
    opened_at: str = field(default_factory=lambda: datetime.now(UTC).isoformat(timespec="seconds"))
    work_notes: list[str] = field(default_factory=list)

    @property
    def priority(self) -> int:
        return priority(self.impact, self.urgency)

    def to_servicenow(self) -> dict[str, object]:
        d = asdict(self)
        d["priority"] = PRIORITY_LABEL[self.priority]
        d["response_sla_minutes"] = RESPONSE_SLA_MIN[self.priority]
        d["work_notes"] = "\n".join(self.work_notes)
        return d

    def to_markdown(self) -> str:
        return (
            f"**Priority:** {PRIORITY_LABEL[self.priority]} "
            f"(impact {self.impact} x urgency {self.urgency}) · "
            f"**Response SLA:** {RESPONSE_SLA_MIN[self.priority]} min\n\n"
            f"**CI:** `{self.cmdb_ci}` · **Group:** {self.assignment_group}\n\n"
            f"{self.description}\n"
        )


@dataclass
class ChangeRequest:
    short_description: str
    type: Literal["standard", "normal", "emergency"]
    risk: Literal["low", "moderate", "high"]
    implementation_plan: str
    backout_plan: str
    test_plan: str
    cmdb_ci: str = "loan-risk-reporter"

    def gate(self) -> list[str]:
        """Release gating: a change cannot be scheduled while any of these are missing."""
        problems = []
        for name in ("implementation_plan", "backout_plan", "test_plan"):
            if len(getattr(self, name).strip()) < 20:
                problems.append(f"{name} is missing or too thin")
        if self.type == "emergency" and self.risk == "low":
            problems.append("emergency changes cannot be classed low risk")
        return problems
