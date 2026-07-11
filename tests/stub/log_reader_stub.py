from collections import Counter
from dataclasses import field

from app.log_statistics import LogStatistics
from app.log_reporter import LogReporter


class LogReporterStub:
    def __init__(self):
        self.reporter = None
        self.statistics = None

    def build_with_no_requests(self):
        analysis = LogStatistics(
        total_requests= 0,
        malformed_lines= 0,
        unique_ips= set(),
        endpoint_counts= Counter(),
        four_xx_counts= Counter(),
        five_xx_counts= Counter(),
        requests_per_hour= Counter(),
        )
        self.reporter = LogReporter(analysis)
        return self

    def build_with_requests(self):
        analysis =  self.init_log_analysis()
        self.reporter = LogReporter(analysis)
        return self

    def init_log_analysis(self):
        self.statistics = LogStatistics(
            total_requests=100,
            malformed_lines=5,
            unique_ips={
                "203.0.113.10",
                "203.0.113.20",
                "203.0.113.30",
            },
            endpoint_counts=Counter({
                "/products": 40,
                "/login": 30,
                "/": 20,
                "/cart": 10,
            }),
            four_xx_counts=Counter({
                404: 3,
                403: 1,
            }),
            five_xx_counts=Counter({
                500: 1,
                503: 1,
            }),
            requests_per_hour=Counter({
            "2026-06-01 00:00": 10,
            "2026-06-01 01:00": 20,
            "2026-06-01 02:00": 5,
        })
        )
        return self.statistics

    def build_report(self):
        return self.reporter.build_base_report()

    def generate_report_json(self):
        return self.reporter.generate_report_json()

    def generate_pretty_report(self):
        return self.reporter.generate_pretty_report()

    def build_base_report(self):
        return self.reporter.build_base_report()

    def build_log_with(self, endpoints):
        analysis = self.init_log_analysis()
        self.reporter = LogReporter(analysis)
        self.statistics.endpoint_counts = endpoints
        return self

    def build_hourly_series(self):
        return self.reporter.build_hourly_series()

    def generate_hourly_table(self):
        return self.reporter.generate_hourly_table()

    def generate_hourly_histogram(self):
        return self.reporter.generate_hourly_histogram()

    def build_log_with_hourly(self, hourly_counts):
        analysis = self.init_log_analysis()
        self.statistics.requests_per_hour = hourly_counts
        self.reporter = LogReporter(analysis)
        return self