from datetime import datetime

from app.log_parser import LogParser


class DateTimeParser:

    def parse_timestamp(self,timestamp):
        try:
                request_time = datetime.strptime(
                    timestamp,
                    "%d/%b/%Y:%H:%M:%S %z",
                )
                hour = request_time.strftime("%Y-%m-%d %H:00")
        except ValueError:
            return False

        return hour