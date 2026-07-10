import re
from typing import Final

from app.log_entry import LogEntry


def is_line_empty(clean_line) -> bool:
    return clean_line == ""


class LogParser:

    LOG_PATTERN: Final = re.compile(
        r'^(?P<ip>\S+) \S+ \S+ '
        r'\[(?P<timestamp>[^\]]+)\] '
        r'"(?P<method>\S+) (?P<path>\S+) (?P<protocol>[^"]+)" '
        r'(?P<status>\d{3}) (?P<size>\S+) '
        r'"(?P<referrer>[^"]*)" '
        r'"(?P<user_agent>[^"]*)"$'
    )

    def parse_line(self, line):
        clean_line = line.strip()
        if is_line_empty(clean_line): return None

        match = self.LOG_PATTERN.fullmatch(clean_line)

        if match is None: return None

        data = match.groupdict()

        return LogEntry(
            ip=data["ip"],
            timestamp=data["timestamp"],
            method=data["method"],
            path=data["path"],
            protocol=data["protocol"],
            status=int(data["status"]),
            size=data["size"],
            referrer=data["referrer"],
            user_agent=data["user_agent"],
        )
