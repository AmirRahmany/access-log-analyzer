from app.log_parser import LogParser


class LogReader:
    number_of_malformed_lines = 0

    def __init__(self):
        self.parser = LogParser()


    def read_log_file(self,file_name):
        try:
            with open(file_name, 'r', encoding='utf8', errors='replace') as log_file:
                for line_number, line in enumerate(log_file, start=1):
                    parsed_log = self.parser.parse_line(line)
                    if parsed_log is None:
                        self.number_of_malformed_lines += 1
                        continue
                    print(parsed_log)

        except FileNotFoundError:
            print(f"File not found: {file_name}")
        except PermissionError:
            print(f"Permission error: {file_name}")
        except IsADirectoryError:
            print(f"Path is a directory, not a file: {file_name}")
