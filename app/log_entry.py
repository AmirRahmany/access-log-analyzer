from dataclasses import dataclass


@dataclass
class LogEntry:
    ip: str
    timestamp: str
    method: str
    path: str
    protocol: str
    status: int
    size: str
    referrer: str
    user_agent: str

