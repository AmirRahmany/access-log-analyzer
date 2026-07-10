import sys

from app.log_operation import LogCommand
from app.log_reader import LogReader


def show_usage():
    print("Usage:")
    print(
        "python log_analyzer_cli.py "
        "<log-file> report [empty(raw report)|json|pretty]"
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

    log_reader = LogReader()

    match command:
        case LogCommand.REPORT:
            result = log_reader.read_log_file(
                log_file_name,
                LogCommand.REPORT,
            )

            if result is None:
                raise SystemExit(1)

            match format_name:
                case "pretty":
                    print(result.generate_pretty_report())

                case "json":
                    print(result.generate_report_json())
                case "":
                    print(result.build_base_report())
                case _:
                    print(f"Unknown report format: {format_name}")
                    print("Supported formats: json, pretty")
                    raise SystemExit(1)

        case LogCommand.PARSE:
            print("Parse command is not handled here yet.")

        case _:
            print(f"Unsupported command: {command.value}")
            raise SystemExit(1)


if __name__ == "__main__":
    main()
