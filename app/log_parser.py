import re
from typing import Final

def is_line_empty(clean_line) -> bool:
    return clean_line == ""

class LogParser:
    LOG_PATTERN: Final = re.compile(
        r'^(?P<ip>\S+) \S+ \S+ '
        r'\[(?P<timestamp>[^\]]+)\] '
        r'"(?P<method>\S+) (?P<path>\S+) (?P<protocol>[^"]+)" '
        r'(?P<status>\d{3}) (?P<size>\S+) '
        r'"(?P<referrer>[^"]*)" '
        r'"(?P<user_agent>[^"]+)"$'
    )

    def parse_line(self, line):
        clean_line = line.strip()
        if is_line_empty(clean_line): return None

        match = self.LOG_PATTERN.fullmatch(clean_line)

        if match is None: return None

        return match.groupdict()

