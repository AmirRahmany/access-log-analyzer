import argparse
import os
import sys

from app.log_command import LogCommand
from app.log_reader import LogReader
from app.log_reporter import LogReporter

def main():
    parser = argparse.ArgumentParser(
        description="Log Analyzer CLI Tool",
        formatter_class=argparse.RawTextHelpFormatter
    )

    parser.add_argument(
        "-f", "--file",
        required=True,
        help="Path to the access log file"
    )

    parser.add_argument(
        "-t", "--type",
        choices=["report", "rph"],
        required=True,
        help="Type of analysis:\n"
             "  report - Show the base log analysis report\n"
             "  rph    - Show requests grouped by hour"
    )

    parser.add_argument(
        "--format",
        choices=["pretty", "json", "raw", "table", "histogram", "hist", "text"],
        default=None,
        help="Output format:\n"
             "  For report: pretty, json, raw (default)\n"
             "  For rph:    table (default), histogram, hist, text, json"
    )

    args = parser.parse_args()

    if not os.path.exists(args.file):
        print(f"Error: File not found at '{args.file}'", file=sys.stderr)
        sys.exit(1)

    output_format = args.format.lower() if args.format else ""
    validated_command = LogCommand(args.type.lower())

    reader = LogReader()
    data = reader.read_log_file(args.file, validated_command)
    reporter = LogReporter(data)

    match validated_command:
        case LogCommand.RPH:
            handle_rph_command(reporter, output_format)
        case LogCommand.REPORT:
            handle_report_command(reporter, output_format)
        case _:
            print(f"Unsupported command: {validated_command.value}")
            sys.exit(1)


def handle_rph_command(reporter, format_param):
    match format_param:
        case "table":
            print(reporter.generate_hourly_table())
        case "histogram" | "hist":
            print(reporter.generate_hourly_histogram())
        case "text" | "json":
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


if __name__ == "__main__":
    main()
