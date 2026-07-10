import sys

from app.log_command import LogCommand
from app.log_reader import LogReader
from app.log_reporter import LogReporter


def show_usage():
    # متن راهنما برای خلوت شدن تابع main به یک رشته (String) واحد تبدیل شد
    print("""Usage:
python log_analyzer_cli.py <log-file> report [raw|json|pretty]
python log_analyzer_cli.py <log-file> rph [table|histogram|text]

Examples:
python log_analyzer_cli.py app/access.log report
python log_analyzer_cli.py app/access.log report json
python log_analyzer_cli.py app/access.log report pretty
python log_analyzer_cli.py app/access.log rph
python log_analyzer_cli.py app/access.log rph table
python log_analyzer_cli.py app/access.log rph histogram

Commands:
  report   Show the base log analysis report
  rph      Show requests grouped by hour

Report formats:
  raw      Show the raw Python report
  json     Show the report as JSON
  pretty   Show a readable text report

RPH formats:
  table       Show requests per hour as a table
  histogram   Show requests per hour as a text histogram
  text        Show requests per hour as a text report
  json        Show requests per hour as a JSON report""")



def main():
    show_help_if_user_enter_incorrect_command()

    log_file_name = sys.argv[1]
    command_text = sys.argv[2].lower()

    parameter = get_nth_parameter_if_exist(nth=3)

    validated_command = validate_input_command(command_text)

    reader = LogReader()

    data = reader.read_log_file(log_file_name, validated_command)
    reporter = LogReporter(data)

    match validated_command:
        case LogCommand.RPH:
            handle_rph_command(reporter, parameter)
        case LogCommand.REPORT:
            handle_report_command(reporter, parameter)
        case _:
            print(f"Unsupported command: {validated_command.value}")
            sys.exit(1)


def show_help_if_user_enter_incorrect_command():
    if len(sys.argv) < 3:
        show_usage()
        sys.exit(1)


def handle_rph_command(reporter, format_param):
    match format_param:
        case "table":
            print(reporter.generate_hourly_table())
        case "histogram" | "hist":
            print(reporter.generate_hourly_histogram())
        case "text":
            print(reporter.generate_hourly_report_json())
        case "":
            print(reporter.generate_hourly_report_pretty())
        case _:
            print(f"Unknown RPH format: {format_param}")
            sys.exit(1)

def handle_report_command(reporter, format_param):
    match format_param:
        case "pretty":
            print(reporter.generate_pretty_report())
        case "json":
            print(reporter.generate_report_json())
        case "raw" | "":
            print(reporter.build_base_report())
        case _:
            print(f"Unknown report format: {format_param}")
            sys.exit(1)

def validate_input_command(command_text: str) -> LogCommand:
    try:
        command = LogCommand(command_text)
    except ValueError:
        print(f"Unknown command: {command_text}")
        show_usage()
        sys.exit(1)
    return command


def get_nth_parameter_if_exist(nth:int) -> str:
    return sys.argv[nth].lower() if len(sys.argv) > nth else ""


if __name__ == "__main__":
    main()
