import argparse
import copy
import random
import string
import tempfile
from pathlib import Path
import parser
import forensics


# Run a test on one of the parser methods
def run_test(name, data, value, word, temp_folder, counts, failures, examples, log):

    counts[name] = counts.get(name, 0) + 1
    parser.key_jsonpath_mapping.clear()

    test_data = copy.deepcopy(data)

    try:

        # Test 1
        if name == "checkIfWeirdYAML":
            result = parser.checkIfWeirdYAML(test_data)
            passed = isinstance(result, bool)

        # Test 2
        elif name == "checkIfValidHelm":
            result = parser.checkIfValidHelm(test_data)
            passed = isinstance(result, bool)

        # Test 3
        elif name == "keyMiner":
            result = parser.keyMiner(test_data, value)
            passed = result == ["branch", "target", value]

        # Test 4
        elif name == "getKeyRecursively":
            result = []
            parser.getKeyRecursively(test_data, result)

            expected = {
                "branch": 0,
                "target": 1,
                "other": 0,
                "leaf": 1
            }

            passed = dict(result) == expected

        # Test 5
        elif name == "getValsFromKey":
            result = []
            parser.getValsFromKey(test_data, "target", result)
            passed = result == [value]

        # Test 6
        elif name == "checkParseError":
            path = Path(temp_folder) / "case.yaml"
            path.write_text(test_data, encoding="utf-8")

            result = parser.checkParseError(path)
            expected = "[broken" not in test_data
            passed = result == expected

        # Test 7
        elif name == "loadMultiYAML":
            path = Path(temp_folder) / "case.yaml"
            path.write_text(test_data, encoding="utf-8")

            result = parser.loadMultiYAML(path)
            passed = isinstance(result, list)

        # Test 8
        elif name == "find_json_path_keys":
            result = parser.find_json_path_keys(test_data)
            passed = isinstance(result, list)

        # Test 9
        elif name == "update_json_paths":
            result = parser.update_json_paths(test_data)
            expected = ["." + word, "." + word]
            passed = result == expected

        # Test 10
        elif name == "getSingleDict4MultiDocs":
            result = parser.getSingleDict4MultiDocs(test_data)
            passed = isinstance(result, dict)

        else:
            raise ValueError("Unknown test method")

        # Check if the test passed
        if not passed:
            raise AssertionError("property violated")

        log.write(f"PASS {name} input={data!r}\n")

    except Exception as error:

        error_type = type(error).__name__
        error_message = str(error)

        key = (name, error_type, error_message)

        # Keep track of how many times each error occurs
        if key in failures:
            failures[key] += 1
        else:
            failures[key] = 1
            examples[key] = repr(data)

        log.write(
            f"FAIL {name} input={data!r} "
            f"{error_type}: {error_message}\n"
        )


# Generate random inputs and run the tests
def run(seed, rounds, strict=False):

    rng = random.Random(seed)

    # Create the evidence folder
    evidence = Path("evidence")
    evidence.mkdir(exist_ok=True)

    # Set up forensic logging
    forensics.configure(evidence / "forensics.log")

    counts = {}
    failures = {}
    examples = {}

    with tempfile.TemporaryDirectory() as temp_folder:

        with open(
            evidence / "fuzzing.log",
            "w",
            encoding="utf-8"
        ) as log:

            for i in range(rounds):

                # Generate a random word
                word = "".join(
                    rng.choices(
                        string.ascii_letters,
                        k=rng.randrange(1, 12)
                    )
                )

                # Generate a random value
                value = rng.choice([
                    None,
                    False,
                    0,
                    rng.randint(-1000, 1000),
                    word,
                    "\u2603"
                ])

                # Generate a random file path
                folder = rng.choice([
                    "",
                    ".github/workflows/",
                    "charts/",
                    "service/"
                ])

                extension = rng.choice([
                    ".yaml",
                    "values.yaml",
                    ""
                ])

                path = folder + word + extension

                # Create a nested dictionary
                data = {
                    "branch": {
                        "target": value
                    },
                    "other": {
                        "leaf": word
                    }
                }

                # Generate different YAML inputs
                yaml_text = rng.choice([
                    "kind: Pod\napiVersion: v1\n",
                    "[]\n",
                    "null\n",
                    "[broken\n",
                    f"{word}: {rng.randint(0, 999)}\n"
                ])

                # Generate dictionaries with different key types
                obj = rng.choice([
                    {word: value},
                    {None: value},
                    {1.5: value},
                    {"outer": {"inner": value}}
                ])

                # Generate JSON paths
                paths = [
                    f"[{rng.randrange(10)}].{word}",
                    "." + word
                ]

                # Generate multiple documents
                docs = rng.choice([
                    [[], {word: value}],
                    [{word: value}],
                    [{1: value}, {1: word}],
                    [{"a": value}, {"a": word}]
                ])

                # List of methods and their test inputs
                tests = [
                    ("checkIfWeirdYAML", path),
                    ("checkIfValidHelm", path),
                    ("keyMiner", data),
                    ("getKeyRecursively", data),
                    ("getValsFromKey", data),
                    ("checkParseError", yaml_text),
                    ("loadMultiYAML", yaml_text),
                    ("find_json_path_keys", obj),
                    ("update_json_paths", paths),
                    ("getSingleDict4MultiDocs", docs)
                ]

                # Run each of the ten tests
                for name, test_data in tests:
                    run_test(
                        name,
                        test_data,
                        value,
                        word,
                        temp_folder,
                        counts,
                        failures,
                        examples,
                        log
                    )

            # Calculate the final results
            total_tests = sum(counts.values())
            failed_tests = sum(failures.values())
            passed_tests = total_tests - failed_tests

            # Save the results to the log file
            log.write("\nFuzz Testing Results\n")
            log.write(f"Seed: {seed}\n")
            log.write(f"Rounds: {rounds}\n")
            log.write(f"Methods tested: {len(counts)}\n")
            log.write(f"Total tests: {total_tests}\n")
            log.write(f"Passed: {passed_tests}\n")
            log.write(f"Failed: {failed_tests}\n")

            log.write("\nTests per method:\n")

            for name in counts:
                log.write(f"{name}: {counts[name]}\n")

            log.write("\nErrors found:\n")

            for key in failures:
                name, error_type, message = key

                log.write(f"\nMethod: {name}\n")
                log.write(f"Error: {error_type}: {message}\n")
                log.write(f"Occurrences: {failures[key]}\n")
                log.write(f"Example input: {examples[key]}\n")

    # Display the final results
    print("\nFuzz Testing Results")
    print("--------------------")
    print("Seed:", seed)
    print("Rounds per method:", rounds)
    print("Methods tested:", len(counts))
    print("Total tests:", total_tests)
    print("Passed:", passed_tests)
    print("Failed:", failed_tests)

    print("\nErrors found:")

    if failed_tests == 0:
        print("No errors found.")

    for key in failures:
        name, error_type, message = key

        print("\nMethod:", name)
        print("Error:", error_type + ": " + message)
        print("Occurrences:", failures[key])
        print("Example input:", examples[key])

    print("\nFuzz testing complete.")
    print("Results saved to evidence/fuzzing.log")
    print("Forensics saved to evidence/forensics.log")

    if strict and failed_tests > 0:
        return 1

    return 0


# Get command line arguments
if __name__ == "__main__":

    arguments = argparse.ArgumentParser()

    arguments.add_argument(
        "--seed",
        type=int,
        default=5710
    )

    arguments.add_argument(
        "--rounds",
        type=int,
        default=50,
        choices=range(1, 1001),
        metavar="1..1000"
    )

    arguments.add_argument(
        "--strict",
        action="store_true"
    )

    args = arguments.parse_args()

    exit(run(args.seed, args.rounds, args.strict))
