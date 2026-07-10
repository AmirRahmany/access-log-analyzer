from collections import Counter

from app.log_reader import LogReader


class LogReaderStub:
    def __init__(self):
        self.reader = LogReader()
        self.init()

    def init(self):
        self.reader.total_request = 100
        self.reader.number_of_malformed_lines = 5

        self.reader.unique_ips = {
            "203.0.113.10",
            "203.0.113.20",
            "203.0.113.30",
        }

        self.reader.endpoint_counts = Counter({
            "/products": 40,
            "/login": 30,
            "/": 20,
            "/cart": 10,
        })

        self.reader.four_hundred_code_counts = Counter({
            404: 3,
            403: 1,
        })

        self.reader.five_hundred_code_counts = Counter({
            500: 1,
            503: 1,
        })

    def build_report(self):
        return self.reader.build_base_report()

    def generate_report_json(self):
        return self.reader.generate_report_json()

    def generate_pretty_report(self):
        return self.reader.generate_pretty_report()

    def build_base_report(self):
        return self.reader.build_base_report()

    def build_log_with(self,endpoints):
        self.reader.endpoint_counts = endpoints

