import sys

from app.log_command import LogCommand
from app.log_reader import LogReader
from app.log_reporter import LogReporter


def show_usage():
    print("Usage:")
    print(
        "python log_analyzer_cli.py "
        "<log-file> report [raw|json|pretty]"
    )
    print(
        "python log_analyzer_cli.py "
        "<log-file> rph [table|histogram|text]"
    )

    print()
    print("Examples:")

    print(
        "python log_analyzer_cli.py "
        "app/access.log report"
    )
    print(
        "python log_analyzer_cli.py "
        "app/access.log report json"
    )
    print(
        "python log_analyzer_cli.py "
        "app/access.log report pretty"
    )

    print(
        "python log_analyzer_cli.py "
        "app/access.log rph"
    )
    print(
        "python log_analyzer_cli.py "
        "app/access.log rph table"
    )
    print(
        "python log_analyzer_cli.py "
        "app/access.log rph histogram"
    )

    print()
    print("Commands:")
    print("  report   Show the base log analysis report")
    print("  rph      Show requests grouped by hour")

    print()
    print("Report formats:")
    print("  raw      Show the raw Python report")
    print("  json     Show the report as JSON")
    print("  pretty   Show a readable text report")

    print()
    print("RPH formats:")
    print("  table       Show requests per hour as a table")
    print("  histogram   Show requests per hour as a text histogram")


def main():
    if len(sys.argv) < 3:
        show_usage()
        raise SystemExit(1)

    log_file_name = sys.argv[1]
    command_text = sys.argv[2].lower()

    if len(sys.argv) > 3:
        format_name = sys.argv[3].lower()
    else:
        format_name = ""

    try:
        command = LogCommand(command_text)
    except ValueError:
        print(f"Unknown command: {command_text}")
        show_usage()
        raise SystemExit(1)

    reader = LogReader()

    match command:
        case LogCommand.RPH:
            statistics = reader.read_log_file(
                log_file_name,
                LogCommand.RPH,
            )
            reporter = LogReporter(statistics)

            match format_name:
                case "table":
                    print(reporter.generate_hourly_table())

                case "histogram" | "hist":
                    print(reporter.generate_hourly_histogram())

                case "text":
                    print(reporter.generate_hourly_report_json())
                case "":
                    print(reporter.generate_hourly_report_pretty())
                case _:
                    print(
                        "Unknown RPH format. "
                        "Supported formats: table, histogram"
                    )

        case LogCommand.REPORT:
            analysis = reader.read_log_file(log_file_name, LogCommand.REPORT, )
            reporter = LogReporter(analysis)

            match format_name:
                case "pretty":
                    print(reporter.generate_pretty_report())
                case "json":
                    print(reporter.generate_report_json())
                case "":
                    print(reporter.build_base_report())
                case _:
                    print(f"Unknown report format: {format_name}")
                    raise SystemExit(1)

        case LogCommand.PARSE:
            print("Parse command is not handled here yet.")

        case _:
            print(f"Unsupported command: {command.value}")
            raise SystemExit(1)


if __name__ == "__main__":
    main()
