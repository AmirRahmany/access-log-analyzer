from collections import Counter
from dataclasses import dataclass


@dataclass
class LogStatistics:
    total_requests: int
    malformed_lines: int
    unique_ips: set
    endpoint_counts: Counter
    four_xx_counts: Counter
    five_xx_counts: Counter
    requests_per_hour: Counter
