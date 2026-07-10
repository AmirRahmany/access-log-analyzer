import sys

from app.log_reader import LogReader

LOG_PATTERN = (
    r'^(?P<ip>\S+) \S+ \S+ '
    r'\[(?P<timestamp>[^\]]+)\] '
    r'"(?P<method>\S+) (?P<path>\S+) (?P<protocol>[^"]+)" '
    r'(?P<status>\d{3}) (?P<size>\S+) '
    r'"(?P<referrer>[^"]*)" '
    r'"(?P<user_agent>[^"]*)"$'
)

if len(sys.argv) < 2:
    raise SystemExit("Error: Please enter the log file path.")

log_file_name = sys.argv[1]

log_reader = LogReader()
log_reader.read_log_file(log_file_name)
