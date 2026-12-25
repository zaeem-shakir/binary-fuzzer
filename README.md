# Black-Box Binary Fuzzer (CSV and JSON)

A mutation-based fuzzer that feeds malformed input to Linux binaries and records any input that makes them crash. It works out each sample input's format automatically, mutates it in ways that suit that format, and saves the crashing payloads for triage.

Built as a team project for COMP6447 System and Software Security Assessment at UNSW in 2025.

## My contribution

- **CSV fuzzer** (`csvFuzzer.py`): parses the sample CSV, then grows rows and columns, bit-flips field values, sends empty payloads and strips newlines to find memory corruption and parsing bugs.
- **Crash-detection harness**: `test_payload()` runs each binary with pwntools and detects crashes from the signal that kills the process, such as SIGSEGV or SIGABRT, and logs the crashing payload to `fuzzer_output/bad_<binary>.txt`.
- **Driver and packaging**: `main.py` detects each input's format with python-magic and content checks (JSON, CSV, XML, JPEG, plaintext) and sends it to the right fuzzer. I also wrote the `Dockerfile` and `run_fuzzer.sh`.

A teammate wrote the JSON fuzzer (`scramble_json.py`). It is included here with the team's agreement.

## How it works

```
example_inputs/<name>.txt ─► detect format ─► format-specific mutator ─► run binaries/<name>
                                                                              │
                                              crash (signal) ◄────────────────┘
                                                    │
                                        fuzzer_output/bad_<name>.txt
```

| Fuzzer | Mutation strategies | Bugs it targets |
|---|---|---|
| CSV | Row and column expansion, random bit flips in fields, empty payload, missing newline | Buffer overflows from too many rows or columns, bad field parsing, newline handling |
| JSON | Recursive, type-aware mutation: huge or negative numbers, inf/nan, very long strings, random bytes, base64 blobs, added or removed keys and list items | Integer overflows, buffer overflows, type confusion, missing-field handling |

`fuzzer_output/` holds example crashing inputs the fuzzer found against the course targets.

## Running it

Put the target binaries in `binaries/` and one sample input per binary, with the same name, in `example_inputs/`. Then run:

```bash
./run_fuzzer.sh        # builds the Docker image and runs the fuzzer
```

To run it without Docker: `pip install -r requirements.txt && python3 main.py`

The course's target binaries aren't included in this repo. `tests/` holds small vulnerable C programs we wrote to test the fuzzer (a CSV array overflow, a JSON integer bug, a plaintext buffer overflow and an XML format string bug), with matching inputs. Compile them with `gcc` and copy them into `binaries/` to try it.

## What I'd improve

- Generate new values during CSV expansion, rather than copying the first row or column
- Add generation-based inputs and run fuzzing jobs concurrently
- Add mutators for XML, JPEG and plaintext, which are detected but not fuzzed yet
- Use coverage feedback to guide which mutations to keep

More detail is in [docs/writeup.md](docs/writeup.md) and [docs/JSON_fuzzer_summary.pdf](docs/JSON_fuzzer_summary.pdf).

**Tech:** Python · pwntools · python-magic · Docker · C
