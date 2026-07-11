import json
import unittest
from collections import Counter

from app.log_reader import LogReader
from app.log_reporter import LogReporter
from app.log_statistics import LogStatistics
from tests.stub.log_reader_stub import LogReporterStub


class LogReporterTests(unittest.TestCase):
    def setUp(self):
        self.reporter = LogReporterStub()

    def test_build_base_report_correctly(self):
        result = self.reporter.build_with_requests().build_report()
        expected = {
            "total_requests": 100,
            "malformed_lines": 5,
            "unique_ip_count": 3,
            "top_endpoints": [
                {
                    "endpoint": "/products",
                    "request_count": 40,
                },
                {
                    "endpoint": "/login",
                    "request_count": 30,
                },
                {
                    "endpoint": "/",
                    "request_count": 20,
                },
                {
                    "endpoint": "/cart",
                    "request_count": 10,
                },
            ],
            "errors": {
                "4xx": {
                    "count": 4,
                    "rate": 0.04,
                },
                "5xx": {
                    "count": 2,
                    "rate": 0.02,
                },
            },
        }

        self.assertEqual(result, expected)

    def test_generate_report_json_returns_valid_json(self):
        result = self.reporter.build_with_requests().generate_report_json()

        parsed_json = json.loads(result)

        self.assertEqual(parsed_json["total_requests"], 100)
        self.assertEqual(parsed_json["malformed_lines"], 5)
        self.assertEqual(parsed_json["unique_ip_count"], 3)

        self.assertEqual(
            parsed_json["errors"]["4xx"]["count"],
            4,
        )

        self.assertEqual(
            parsed_json["errors"]["4xx"]["rate"],
            0.04,
        )

        self.assertEqual(
            parsed_json["errors"]["5xx"]["count"],
            2,
        )

        self.assertEqual(
            parsed_json["errors"]["5xx"]["rate"],
            0.02,
        )

    def test_generate_pretty_report_returns_readable_text(self):
        result = self.reporter.build_with_requests().generate_pretty_report()

        self.assertIn("Base Log Report", result)
        self.assertIn("Total requests: 100", result)
        self.assertIn("Malformed lines: 5", result)
        self.assertIn("Unique IPs: 3", result)

        self.assertIn("4xx responses: 4", result)
        self.assertIn("4xx error rate: 4.00%", result)

        self.assertIn("5xx responses: 2", result)
        self.assertIn("5xx error rate: 2.00%", result)

        self.assertIn("1. /products: 40 requests", result)
        self.assertIn("2. /login: 30 requests", result)

    def test_build_base_report_when_no_requests_exist(self):
        reporter = LogReporterStub().build_with_no_requests()

        result = reporter.build_base_report()
        expected = {
            "total_requests": 0,
            "malformed_lines": 0,
            "unique_ip_count": 0,
            "top_endpoints": [],
            "errors": {
                "4xx": {
                    "count": 0,
                    "rate": 0.0,
                },
                "5xx": {
                    "count": 0,
                    "rate": 0.0,
                },
            },
        }

        self.assertEqual(result, expected)

    def test_report_contains_only_top_ten_endpoints(self):
        reporter = self.reporter.build_log_with(Counter({
            "/endpoint-1": 110,
            "/endpoint-2": 100,
            "/endpoint-3": 90,
            "/endpoint-4": 80,
            "/endpoint-5": 70,
            "/endpoint-6": 60,
            "/endpoint-7": 50,
            "/endpoint-8": 40,
            "/endpoint-9": 30,
            "/endpoint-10": 20,
            "/endpoint-11": 10,
        }))

        result = reporter.build_base_report()

        top_endpoints = result["top_endpoints"]

        self.assertEqual(len(top_endpoints), 10)

        self.assertEqual(
            top_endpoints[0],
            {
                "endpoint": "/endpoint-1",
                "request_count": 110,
            },
        )

        self.assertEqual(
            top_endpoints[-1],
            {
                "endpoint": "/endpoint-10",
                "request_count": 20,
            },
        )

        self.assertNotIn(
            {
                "endpoint": "/endpoint-11",
                "request_count": 10,
            },
            top_endpoints,
        )

    def test_build_hourly_series_returns_sorted_hours(self):
        result = self.reporter.build_with_requests().build_hourly_series()

        expected = [
            ("2026-06-01 00:00", 10),
            ("2026-06-01 01:00", 20),
            ("2026-06-01 02:00", 5),
        ]

        self.assertEqual(expected, result)

    def test_hourly_table_contains_request_counts(self):
        result = self.reporter.build_with_requests().generate_hourly_table()

        self.assertIn("2026-06-01 00:00", result)
        self.assertIn("2026-06-01 01:00", result)
        self.assertIn("2026-06-01 02:00", result)

        self.assertIn("10", result)
        self.assertIn("20", result)
        self.assertIn("5", result)

    def test_hourly_table_shows_peak_traffic(self):
        result = self.reporter.build_with_requests().generate_hourly_table()

        self.assertIn("Peak traffic:", result)
        self.assertIn(
            "2026-06-01 01:00",
            result,
        )
        self.assertIn(
            "20 requests",
            result,
        )

    def test_hourly_table_shows_lowest_traffic(self):
        result = self.reporter.build_with_requests().generate_hourly_table()

        self.assertIn("Lowest traffic:", result)
        self.assertIn(
            "2026-06-01 02:00",
            result,
        )
        self.assertIn(
            "5 requests",
            result,
        )

    def test_hourly_histogram_contains_same_counts_as_table(self):
        histogram = self.reporter.build_with_requests().generate_hourly_histogram()

        self.assertIn("2026-06-01 00:00", histogram)
        self.assertIn("2026-06-01 01:00", histogram)
        self.assertIn("2026-06-01 02:00", histogram)

        self.assertIn("10", histogram)
        self.assertIn("20", histogram)
        self.assertIn("5", histogram)

    def test_hourly_histogram_marks_peak_and_low(self):
        result = self.reporter.build_with_requests().generate_hourly_histogram()

        self.assertIn("PEAK", result)
        self.assertIn("LOW", result)

    def test_hourly_histogram_returns_message_when_empty(self):
        result = self.reporter.build_with_no_requests().generate_hourly_histogram()

        self.assertEqual(
            "No hourly traffic data available.",
            result
        )

    def test_hourly_table_returns_message_when_empty(self):
        result = self.reporter.build_with_no_requests().generate_hourly_table()

        self.assertEqual(
            result,
            "No hourly traffic data available.",
        )

    def test_build_hourly_series_fills_gaps_with_zero(self):
        reporter = self.reporter.build_log_with_hourly(Counter({
            "2026-06-01 00:00": 5,
            "2026-06-01 01:00": 5,
            "2026-06-01 02:00": 5,
            "2026-06-01 05:00": 5,
        }))

        result = reporter.build_hourly_series()

        self.assertEqual(len(result), 6)

        result_dict = dict(result)
        self.assertEqual(result_dict["2026-06-01 03:00"], 0)
        self.assertEqual(result_dict["2026-06-01 04:00"], 0)
        self.assertEqual(result_dict["2026-06-01 05:00"], 5)