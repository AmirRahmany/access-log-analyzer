import json
from collections import Counter

from app.log_command import LogCommand

from app.log_analysis import LogAnalysis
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

    def read_log_file(self, file_name, operation=None, field=None, limit=None):
        parsed_log = None
        try:
            with open(file_name, 'r', encoding='utf8', errors='replace') as log_file:
                for line_number, line in enumerate(log_file, start=1):
                    if operation in [LogCommand.PARSE, LogCommand.REPORT]:
                        parsed_log = self.parser.parse_line(line)
                    if parsed_log is None:
                        self.malformed_lines += 1
                        continue

                    if field is not None:
                        print(getattr(parsed_log, field))

                    if operation == LogCommand.REPORT:
                        self.collecting_log_statics(parsed_log)

            return LogAnalysis(
                total_requests=self.total_request,
                malformed_lines=self.malformed_lines,
                unique_ips=self.unique_ips,
                endpoint_counts=self.endpoint_counts,
                four_hundred_code_counts=self.four_xx_counts,
                five_hundred_code_counts=self.five_xx_counts,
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

    def track_unique_visitor(self, parsed_log):
        self.unique_ips.add(parsed_log.ip)

    def track_endpoint_traffic(self, parsed_log):
        endpoint = parsed_log.path.split("?")[0]
        self.endpoint_counts[endpoint] += 1

    def increment_total_request(self):
        self.total_request += 1

    def generate_report_json(self):
        return json.dumps(
            self.build_base_report(),
            indent=4,
        )

    def build_base_report(self):
        four_xx_count = self.four_xx_counts.total()
        five_xx_count = self.five_xx_counts.total()

        report = {
            "total_requests": self.total_request,
            "malformed_lines": self.malformed_lines,
            "unique_ip_count": len(self.unique_ips),
            "top_endpoints": self.build_top_endpoints_report(10),
            "errors": {
                "4xx": {
                    "count": four_xx_count,
                    "rate": round(
                        self.compute_error_rate_for(four_xx_count),
                        4,
                    ),
                },
                "5xx": {
                    "count": five_xx_count,
                    "rate": round(
                        self.compute_error_rate_for(five_xx_count),
                        4,
                    ),
                },
            },
        }

        return report

    def generate_pretty_report(self):
        four_xx_count = self.four_xx_counts.total()
        five_xx_count = self.five_xx_counts.total()

        four_xx_rate = self.compute_error_rate_for(
            four_xx_count
        )

        five_xx_rate = self.compute_error_rate_for(
            five_xx_count
        )

        lines = [
            "Base Log Report",
            "===================",
            f"Total requests: {self.total_request}",
            f"Malformed lines: {self.malformed_lines}",
            f"Unique IPs: {len(self.unique_ips)}",
            f"4xx responses: {four_xx_count}",
            f"4xx error rate: {four_xx_rate:.2%}",
            f"5xx responses: {five_xx_count}",
            f"5xx error rate: {five_xx_rate:.2%}",
            "",
            "Top 10 endpoints:",
            self.get_top_endpoints_as_string(10),
        ]

        return "\n".join(lines)

    def build_top_endpoints_report(self, limit=10):
        top_endpoints = []

        for endpoint, request_count in self.endpoint_counts.most_common(limit):
            top_endpoints.append(
                {
                    "endpoint": endpoint,
                    "request_count": request_count,
                }
            )

        return top_endpoints

    def track_4xx_response(self, status_code: int):
        if 400 <= status_code < 500:
            self.four_xx_counts[status_code] += 1

    def track_5xx_response(self, status_code: int):
        if 500 <= status_code < 600:
            self.five_xx_counts[status_code] += 1

    def compute_error_rate_for(self, error_counts):
        if self.total_request == 0:
            return 0.0

        return error_counts / self.total_request

    def get_top_endpoints(self, limit=10):
        return self.endpoint_counts.most_common(limit)

    def get_top_endpoints_as_string(self, limit=10):
        top_endpoints = self.get_top_endpoints(limit)

        lines = []

        for position, (endpoint, count) in enumerate(top_endpoints, start=1):
            lines.append(f"{position}. {endpoint}: {count} requests")

        return "\n".join(lines)
