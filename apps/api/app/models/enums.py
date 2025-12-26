from enum import Enum


class CaseType(str, Enum):
    BILL = "BILL"
    RENEWAL = "RENEWAL"
    RETURN = "RETURN"
    DISPUTE = "DISPUTE"
    APPOINTMENT = "APPOINTMENT"
    WARRANTY = "WARRANTY"
    OTHER = "OTHER"


class CaseStatus(str, Enum):
    OPEN = "OPEN"
    IN_PROGRESS = "IN_PROGRESS"
    WAITING = "WAITING"
    DONE = "DONE"
    CANCELED = "CANCELED"


class Priority(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class StateStatus(str, Enum):
    ACTIVE = "ACTIVE"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class TaskStatus(str, Enum):
    TODO = "TODO"
    DOING = "DOING"
    DONE = "DONE"
    BLOCKED = "BLOCKED"


class EventKind(str, Enum):
    CREATED = "CREATED"
    UPDATED = "UPDATED"
    EMAIL_IMPORTED = "EMAIL_IMPORTED"
    DOC_IMPORTED = "DOC_IMPORTED"
    TASK_CREATED = "TASK_CREATED"
    STATE_CHANGED = "STATE_CHANGED"
    REMINDER_SENT = "REMINDER_SENT"

