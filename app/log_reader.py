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
        self.datetime_parser = DateTimeParser()

    def read_log_file(self, file_name, operation=None):
        stats = {
            "malformed_lines": 0,
            "total_requests": 0,
            "endpoint_counts": Counter(),
            "unique_ips": set(),
            "four_xx_counts": Counter(),
            "five_xx_counts": Counter(),
            "requests_per_hour": Counter()
        }

        try:
            with open(file_name, 'r', encoding='utf8', errors='replace') as log_file:
                for line in log_file:
                    parsed_log = self.parser.parse_line(line)

                    if parsed_log is None:
                        stats["malformed_lines"] += 1
                        continue

                    if operation in [LogCommand.REPORT, LogCommand.RPH]:
                        self.collecting_log_statistics(parsed_log, stats)

            return LogStatistics(
                total_requests=stats["total_requests"],
                malformed_lines=stats["malformed_lines"],
                unique_ips=stats["unique_ips"],
                endpoint_counts=stats["endpoint_counts"],
                four_xx_counts=stats["four_xx_counts"],
                five_xx_counts=stats["five_xx_counts"],
                requests_per_hour=stats["requests_per_hour"]
            )

        except FileNotFoundError:
            print(f"File not found: {file_name}")
        except PermissionError:
            print(f"Permission error: {file_name}")
        except IsADirectoryError:
            print(f"Path is a directory, not a file: {file_name}")

        return None

    def collecting_log_statistics(self, parsed_log, stats: dict) -> None:
        stats["total_requests"] += 1
        self.track_endpoint_traffic(parsed_log, stats["endpoint_counts"])
        self.track_unique_visitor(parsed_log, stats["unique_ips"])
        self.track_4xx_response(parsed_log.status, stats["four_xx_counts"])
        self.track_5xx_response(parsed_log.status, stats["five_xx_counts"])
        self.track_request_per_hour(parsed_log.timestamp, stats["requests_per_hour"])

    def track_unique_visitor(self, parsed_log, unique_ips: set):
        unique_ips.add(parsed_log.ip)

    def track_endpoint_traffic(self, parsed_log, endpoint_counts: Counter):
        endpoint = parsed_log.path.split("?")[0]
        endpoint_counts[endpoint] += 1

    def track_4xx_response(self, status_code: int, four_xx_counts: Counter):
        if 400 <= status_code < 500:
            four_xx_counts[status_code] += 1

    def track_5xx_response(self, status_code: int, five_xx_counts: Counter):
        if 500 <= status_code < 600:
            five_xx_counts[status_code] += 1

    def track_request_per_hour(self, timestamp, requests_per_hour: Counter):
        hour_key = self.datetime_parser.parse_timestamp(timestamp)
        requests_per_hour[hour_key] += 1