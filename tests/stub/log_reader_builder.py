from collections import Counter
from app.log_statistics import LogStatistics
from app.log_reporter import LogReporter

class LogReporterBuilder:
    def __init__(self):
        self.statistics = None

    def build_with_no_requests(self) -> LogReporter:
        analysis = LogStatistics(
            total_requests=0,
            malformed_lines=0,
            unique_ips=set(),
            endpoint_counts=Counter(),
            four_xx_counts=Counter(),
            five_xx_counts=Counter(),
            requests_per_hour=Counter(),
        )
        return LogReporter(analysis)

    def _init_base_statistics(self) -> LogStatistics:
        return LogStatistics(
            total_requests=100,
            malformed_lines=5,
            unique_ips={"203.0.113.10", "203.0.113.20", "203.0.113.30"},
            endpoint_counts=Counter({
                "/products": 40,
                "/login": 30,
                "/": 20,
                "/cart": 10,
            }),
            four_xx_counts=Counter({404: 3, 403: 1}),
            five_xx_counts=Counter({500: 1, 503: 1}),
            requests_per_hour=Counter({
                "2026-06-01 00:00": 10,
                "2026-06-01 01:00": 20,
                "2026-06-01 02:00": 5,
            })
        )

    def build_with_requests(self) -> LogReporter:
        return LogReporter(self._init_base_statistics())

    def build_log_with_endpoints(self, endpoints: Counter) -> LogReporter:
        stats = self._init_base_statistics()
        stats.endpoint_counts = endpoints
        return LogReporter(stats)

    def build_log_with_hourly(self, hourly_counts: Counter) -> LogReporter:
        stats = self._init_base_statistics()
        stats.requests_per_hour = hourly_counts
        return LogReporter(stats)