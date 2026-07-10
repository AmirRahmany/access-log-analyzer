import json

from app.log_statistics import LogStatistics


class LogReporter:
    def __init__(self, analysis: LogStatistics):
        self.analysis = analysis

    def compute_error_rate_for(self, error_counts):
        if self.analysis.total_requests == 0:
            return 0.0

        return error_counts / self.analysis.total_requests

    def build_top_endpoints_report(self, limit=10):
        top_endpoints = []

        for endpoint, request_count in self.analysis.endpoint_counts.most_common(limit):
            top_endpoints.append(
                {
                    "endpoint": endpoint,
                    "request_count": request_count,
                }
            )

        return top_endpoints

    def build_base_report(self):
        four_xx_count = self.analysis.four_xx_counts.total()
        five_xx_count = self.analysis.five_xx_counts.total()

        report = {
            "total_requests": self.analysis.total_requests,
            "malformed_lines": self.analysis.malformed_lines,
            "unique_ip_count": len(self.analysis.unique_ips),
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

    def generate_report_json(self):
        return json.dumps(
            self.build_base_report(),
            indent=4,
        )

    def generate_pretty_report(self):
        four_xx_count = self.analysis.four_xx_counts.total()
        five_xx_count = self.analysis.five_xx_counts.total()

        four_xx_rate = self.compute_error_rate_for(
            four_xx_count
        )

        five_xx_rate = self.compute_error_rate_for(
            five_xx_count
        )

        lines = [
            "Base Log Report",
            "===================",
            f"Total requests: {self.analysis.total_requests}",
            f"Malformed lines: {self.analysis.malformed_lines}",
            f"Unique IPs: {len(self.analysis.unique_ips)}",
            f"4xx responses: {four_xx_count}",
            f"4xx error rate: {four_xx_rate:.2%}",
            f"5xx responses: {five_xx_count}",
            f"5xx error rate: {five_xx_rate:.2%}",
            "",
            "Top 10 endpoints:",
            self.get_top_endpoints_as_string(10),
        ]

        return "\n".join(lines)

    def get_top_endpoints_as_string(self, limit=10):
        top_endpoints = self.get_top_endpoints(limit)

        lines = []

        for position, (endpoint, count) in enumerate(top_endpoints, start=1):
            lines.append(f"{position}. {endpoint}: {count} requests")

        return "\n".join(lines)

    def get_top_endpoints(self, limit=10):
        return self.analysis.endpoint_counts.most_common(limit)
