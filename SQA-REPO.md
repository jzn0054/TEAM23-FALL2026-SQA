
# SQA Project Report

## Task Completion
 - [x] Created a [fuzz.py](https://github.com/jzn0054/TEAM23-FALL2026-SQA/blob/223f837994dac0a9a8fed8042e9d2440d4a33063/fuzz.py) file that automatically fuzz 10 Python methods and reported any bugs found.
 - [x] Integrated forensics by modifying 10 python methods.
 - [x] Integrated continuous integration with GitHub Actions.

## Fuzz Testing
The [fuzz.py](https://github.com/jzn0054/TEAM23-FALL2026-SQA/blob/223f837994dac0a9a8fed8042e9d2440d4a33063/fuzz.py) file tests 10 methods using the [parser.py](https://github.com/jzn0054/TEAM23-FALL2026-SQA/blob/223f837994dac0a9a8fed8042e9d2440d4a33063/parser.py) file.

Using random inputs, it ran 500 tests, with 402 passed test and 98 failed test.

Four  bugs were found:
-   Incorrect depth values in `getKeyRecursively`.
-   Integer and string key errors in `getSingleDict4MultiDocs`.
-   Empty list errors in `getSingleDict4MultiDocs`.
-   Non-string key errors in `find_json_path_keys`.
    

## Forensics

The [forensics.py](https://github.com/jzn0054/TEAM23-FALL2026-SQA/blob/223f837994dac0a9a8fed8042e9d2440d4a33063/forensics.py) file records the method names, the execution times, the argument types, the return types, and the errors.

## Continuous Integration

GitHub Actions was set up in [.github/workflows/python.build.yml](https://github.com/jzn0054/TEAM23-FALL2026-SQA/blob/223f837994dac0a9a8fed8042e9d2440d4a33063/.github/workflows/python.build.yml) to automatically install the dependencies, check the syntax, and run tests. The workflow did run successfully.

## How to Replicate

Running the following commands in the project folder:

```
pip install ruamel.yaml==0.18.17
python -m unittest -v TEST_PARSING
python fuzz.py --seed 5710 --rounds 50
```

The logs and screenshots are located in the [evidence](https://github.com/jzn0054/TEAM23-FALL2026-SQA/tree/223f837994dac0a9a8fed8042e9d2440d4a33063/evidence) folder. The workflow can be ran from the Actions tab on GitHub.

## Lessons Learned

While doing this project I learned how fuzz testing can help find bugs using different inputs. I have also learned how forensic logging can help track what happen inside of a program. Finally, I have also learned how GitHub Actions can automatically test the code when changes are made and committed.
