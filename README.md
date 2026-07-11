# Log Analyzer CLI

A modular, memory-efficient command-line tool built entirely with the Python Standard Library to parse, analyze, and report on `access.log` files.

---

## Usage

The tool uses a flag-based interface for clear execution. 

**Required Flag:**
* `-f` or `--file`: Path to your log file.

**Analysis Type (`-t` or `--type`):**
* `report`: Generates a base analysis (total requests, unique IPs, error rates, top endpoints).
* `rph`: Generates a Requests Per Hour distribution.

**Output Format (`--format`):**
* For `report`: `pretty` (default), `json`, `raw`.
* For `rph`: `table` (default), `hist`, `text`, `json`.

### Examples

**Run Base Report:**
```bash
python log_analyzer_cli_tool.py -f data/access.log -t report --format pretty
python log_analyzer_cli_tool.py -f data/access.log -t report --format json
````
**Run Requests Per Hour:**
```bash
python log_analyzer_cli_tool.py -f data/access.log -t rph --format table
python log_analyzer_cli_tool.py -f data/access.log -t rph --format hist
```
---
##  Architectural Design

The core philosophy of this project is **Separation of Concerns**. 
To ensure the codebase is modular, maintainable, and easily testable, responsibilities are strictly divided into isolated layers:

* **`LogParser`**: Only responsible for validating strings and extracting fields using Regex.
* **`LogReader`**: Strictly manages file streaming (I/O) and orchestrates the parsing process.
* **`LogReporter`**: Purely a presentation layer. It takes raw data metrics and formats them (JSON, text, histograms,table).

#### Because these layers are decoupled, the presentation and parsing logic can be extensively unit-tested in isolation using mock data, without ever touching the disk.
---
## Problems Faced & Resolutions
### 1. Distinguishing Operations from Parameters in the CLI
* **The Problem:** In the beginning, I handled command-line inputs manually by reading indexes from sys.argv.
 It became incredibly difficult to distinguish between an operation command `(like rph)` and an optional output parameter `(like hist or json)`.
 Managing this required writing long, complex `if/else` conditional statements and manual validation functions.
* **The Solution:** After researching and consulting with AI, I discovered Python's built-in `argparse` library. 
  I refactored the entry point to use this library, which entirely eliminated the manual validation spaghetti code.
  By introducing explicit flags `(-t for the operation type and --format for the parameter)`, the CLI became robust, scalable, and self-documenting.

### 2. Handling Requests Per Hour Efficiently
* **The Problem:** Saving millions of log objects in memory just to group them by hour will quickly crash the application (Out of Memory). Also, if a specific hour has zero traffic, it naturally won't show up in the data, leaving ugly gaps in our final timeline.
* **The Solution:** I process the file line-by-line and count the data immediately without saving the log objects. A `DateTimeParser` turns the raw timestamp into a simple string (like `YYYY-MM-DD HH:00`). 
Then, a `collections.Counter` adds `1` to that specific hour, and the log line is immediately thrown away to keep memory usage low and flat. 
Finally, to fix the timeline gaps, the `LogReporter` loops from the very first hour to the last hour and explicitly fills any missing hours with `0` requests.
