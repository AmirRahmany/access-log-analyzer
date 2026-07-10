import unittest

import pytest

from app.log_parser import LogParser


class TestLogParser(unittest.TestCase):

    def setUp(self):
        self.parser = LogParser()

    def test_read_a_valid_log_line_without_any_error(self):
        log_line = self.read_a_valid_log_line()

        result = self.parser.parse_line(log_line)

        self.assertIsNotNone(result)

    def test_parse_a_valid_log_line_correctly(self):
        log_line = self.read_a_valid_log_line()

        result = self.parser.parse_line(log_line)
        self.assertIsNotNone(result)
        self.assertEqual(result['ip'], '50.181.96.78')
        self.assertEqual(result['timestamp'], '01/Jun/2026:00:00:00 +0000')
        self.assertEqual(result['method'], 'GET')
        self.assertEqual(result["protocol"], "HTTP/1.1")
        self.assertEqual(result["path"], "/products")
        self.assertEqual(result['status'], '200')
        self.assertEqual(result['size'], '9496')
        self.assertEqual(result["referrer"], "-")
        self.assertEqual(result['user_agent'], 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)')

    def test_does_not_anything_when_log_line_is_empty(self):
        result = self.parser.parse_line("")
        self.assertIsNone(result)

    def test_does_not_parse_incomplete_line(self):
        line = '203.0.113.42 - - [01/Jun/2026:09:14:22 +0000]'

        result = self.parser.parse_line(line)

        self.assertIsNone(result)

    def test_does_not_parse_whitespace_line(self):
        result = self.parser.parse_line("    ")

        self.assertIsNone(result)

    def read_a_valid_log_line(self) -> str:
        log_line = ('50.181.96.78 - - [01/Jun/2026:00:00:00 +0000]'
                    ' "GET /products HTTP/1.1" 200 9496 "-"'
                    ' "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"')
        return log_line


if __name__ == '__main__':
    unittest.main()
