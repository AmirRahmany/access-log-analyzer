
from collections import Counter
from dataclasses import dataclass


@dataclass
class LogAnalysis:
    total_requests: int
    malformed_lines: int
    unique_ips: set
    endpoint_counts: Counter
    four_hundred_code_counts: Counter
    five_hundred_code_counts: Counter