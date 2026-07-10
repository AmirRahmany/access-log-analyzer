import json
from collections import Counter

from app.helper.date_time_parser import DateTimeParser
from app.log_command import LogCommand
from datetime import datetime, timedelta
from app.log_statistics import LogStatistics
from app.log_parser import LogParser


class LogReader:
    def __init__(self):
        self.parser = LogParser()
        self.malformed_lines = 0
        self.total_request = 0
        self.endpoint_counts = Counter()
        self.unique_ips = set()
        self.four_xx_counts = Counter()
        self.five_xx_counts = Counter()
        self.requests_per_hour = Counter()

    def read_log_file(self, file_name, operation=None, field=None, limit=None):
        parsed_log = None
        try:
            with open(file_name, 'r', encoding='utf8', errors='replace') as log_file:
                for line_number, line in enumerate(log_file, start=1):
                    parsed_log = self.parser.parse_line(line)

                    if parsed_log is None:
                        self.malformed_lines += 1
                        continue

                    if field is not None:
                        print(getattr(parsed_log, field))

                    if operation in [LogCommand.REPORT, LogCommand.RPH] :
                        self.collecting_log_statics(parsed_log)

            return LogStatistics(
                total_requests=self.total_request,
                malformed_lines=self.malformed_lines,
                unique_ips=self.unique_ips,
                endpoint_counts=self.endpoint_counts,
                four_xx_counts=self.four_xx_counts,
                five_xx_counts=self.five_xx_counts,
                requests_per_hour=self.requests_per_hour
            )
        except FileNotFoundError:
            print(f"File not found: {file_name}")
        except PermissionError:
            print(f"Permission error: {file_name}")
        except IsADirectoryError:
            print(f"Path is a directory, not a file: {file_name}")

    def collecting_log_statics(self, parsed_log) -> None:
        self.increment_total_request()
        self.track_endpoint_traffic(parsed_log)
        self.track_unique_visitor(parsed_log)
        self.track_4xx_response(parsed_log.status)
        self.track_5xx_response(parsed_log.status)
        self.track_request_per_hour(parsed_log.timestamp)

    def track_unique_visitor(self, parsed_log):
        self.unique_ips.add(parsed_log.ip)

    def track_endpoint_traffic(self, parsed_log):
        endpoint = parsed_log.path.split("?")[0]
        self.endpoint_counts[endpoint] += 1

    def increment_total_request(self):
        self.total_request += 1

    def track_4xx_response(self, status_code: int):
        if 400 <= status_code < 500:
            self.four_xx_counts[status_code] += 1

    def track_5xx_response(self, status_code: int):
        if 500 <= status_code < 600:
            self.five_xx_counts[status_code] += 1

    def track_request_per_hour(self, timestamp):
        datetime_parser = DateTimeParser()
        hour_key = datetime_parser.parse_timestamp(timestamp)
        self.requests_per_hour[hour_key] += 1

