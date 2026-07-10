import json
from datetime import timedelta, datetime

from app.log_statistics import LogStatistics


class LogReporter:
    def __init__(self, analysis: LogStatistics):
        self.statistics = analysis

    def compute_error_rate_for(self, error_counts):
        if self.statistics.total_requests == 0:
            return 0.0

        return error_counts / self.statistics.total_requests

    def build_top_endpoints_report(self, limit=10):
        top_endpoints = []

        for endpoint, request_count in self.statistics.endpoint_counts.most_common(limit):
            top_endpoints.append(
                {
                    "endpoint": endpoint,
                    "request_count": request_count,
                }
            )

        return top_endpoints

    def build_base_report(self):
        four_xx_count = self.statistics.four_xx_counts.total()
        five_xx_count = self.statistics.five_xx_counts.total()

        report = {
            "total_requests": self.statistics.total_requests,
            "malformed_lines": self.statistics.malformed_lines,
            "unique_ip_count": len(self.statistics.unique_ips),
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
        four_xx_count = self.statistics.four_xx_counts.total()
        five_xx_count = self.statistics.five_xx_counts.total()

        four_xx_rate = self.compute_error_rate_for(
            four_xx_count
        )

        five_xx_rate = self.compute_error_rate_for(
            five_xx_count
        )

        lines = [
            "Base Log Report",
            "===================",
            f"Total requests: {self.statistics.total_requests}",
            f"Malformed lines: {self.statistics.malformed_lines}",
            f"Unique IPs: {len(self.statistics.unique_ips)}",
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
        return self.statistics.endpoint_counts.most_common(limit)

    def build_requests_per_hour_report(self):
        result = []

        for hour, request_count in sorted(
                self.statistics.requests_per_hour.items()
        ):
            result.append(
                {
                    "hour": hour,
                    "request_count": request_count,
                }
            )

        return result

    def build_hourly_report(self):
        hourly_report = []

        for hour, request_count in sorted(
                self.statistics.requests_per_hour.items()
        ):
            hourly_report.append(
                {
                    "hour": hour,
                    "request_count": request_count,
                }
            )

        return hourly_report

    def generate_hourly_report_pretty(self):
        lines = [
            "Hourly Request Report",
            "=====================",
        ]

        for hour, request_count in sorted(
                self.statistics.requests_per_hour.items()
        ):
            lines.append(
                f"{hour}: {request_count} requests"
            )

        return "\n".join(lines)

    def generate_hourly_report_json(self):
        return json.dumps(
            self.build_hourly_report(),
            indent=4,
        )

    def build_hourly_series(self):
        hourly_counts = self.statistics.requests_per_hour
        if not hourly_counts:
            return []

        hour_format = "%Y-%m-%d %H:00"

        first_hour_str = min(hourly_counts.keys())
        last_hour_str = max(hourly_counts.keys())

        current_hour = datetime.strptime(first_hour_str, hour_format)
        last_hour = datetime.strptime(last_hour_str, hour_format)

        hourly_series = []
        while current_hour <= last_hour:
            hour_label = current_hour.strftime(hour_format)
            request_count = hourly_counts.get(hour_label, 0)

            hourly_series.append((hour_label, request_count))
            current_hour += timedelta(hours=1)

        return hourly_series

    def generate_hourly_table(self):
        hourly_series = self.build_hourly_series()
        if not hourly_series:
            return "No hourly traffic data available."

        counts = [count for _, count in hourly_series]
        peak_count = max(counts)
        lowest_count = min(counts)

        lines = [
            "Hourly Traffic Report",
            "=====================",
            "",
            f"{'Hour':<17} | {'Requests':>8}",
            f"{'-' * 17}-+-{'-' * 8}",
        ]

        peak_hours = []
        lowest_hours = []

        for hour, count in hourly_series:
            marker = ""
            if count == peak_count:
                peak_hours.append(hour)
                marker = "  <-- PEAK"
            elif count == lowest_count:
                lowest_hours.append(hour)
                marker = "  <-- LOW"

            lines.append(f"{hour:<17} | {count:>8}{marker}")

        lines.append("")
        lines.append(f"Peak traffic: {', '.join(peak_hours)} ({peak_count} requests)")
        lines.append(f"Lowest traffic: {', '.join(lowest_hours)} ({lowest_count} requests)")

        return "\n".join(lines)

    def generate_hourly_histogram(self):
        hourly_series = self.build_hourly_series()
        if not hourly_series:
            return "No hourly traffic data available."

        counts = [count for _, count in hourly_series]
        peak_count = max(counts)
        lowest_count = min(counts)

        lines = [
            "Hourly Traffic Histogram",
            "========================",
            "",
        ]

        peak_hours = []
        lowest_hours = []

        for hour, count in hourly_series:
            if peak_count == 0 or count == 0:
                bar_length = 0
            else:
                bar_length = max(1, int(count / peak_count * 40))

            bar = "#" * bar_length

            # مشخص کردن برچسب ستاره دار برای هیستوگرام
            marker = ""
            if count == peak_count:
                peak_hours.append(hour)
                marker = " PEAK"
            elif count == lowest_count:
                lowest_hours.append(hour)
                marker = " LOW"

            lines.append(f"{hour} | {bar:<40} {count:>6}{marker}")

        lines.append("")
        lines.append(f"Peak traffic: {', '.join(peak_hours)} ({peak_count} requests)")
        lines.append(f"Lowest traffic: {', '.join(lowest_hours)} ({lowest_count} requests)")

        return "\n".join(lines)