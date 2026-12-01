import functools
import logging
import time
from pathlib import Path


logger = logging.getLogger("sqa.forensics")
logger.addHandler(logging.NullHandler())


def configure(path="evidence/forensics.log"):
    Path(path).parent.mkdir(parents=True, exist_ok=True)

    for handler in list(logger.handlers):
        logger.removeHandler(handler)
        handler.close()

    handler = logging.FileHandler(
        path,
        mode="w",
        encoding="utf-8"
    )

    formatter = logging.Formatter(
        "%(asctime)sZ %(levelname)s %(message)s"
    )

    formatter.converter = time.gmtime

    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    logger.propagate = False


def trace(func):

    @functools.wraps(func)
    def wrapper(*args, **kwargs):

        if not logger.isEnabledFor(logging.INFO):
            return func(*args, **kwargs)

        function_name = func.__name__
        start_time = time.perf_counter()
        argument_types = []

        for arg in args:
            argument_types.append(type(arg).__name__)

        logger.info(
            f"START {function_name} | "
            f"Arguments: {argument_types} | "
            f"Keyword arguments: {sorted(kwargs)}"
        )

        try:
            result = func(*args, **kwargs)

        except Exception as error:

            duration = (time.perf_counter() - start_time) * 1000

            logger.error(
                f"ERROR {function_name} | "
                f"Error: {type(error).__name__} | "
                f"Time: {duration:.3f} ms"
            )

            raise

        duration = (time.perf_counter() - start_time) * 1000

        logger.info(
            f"END {function_name} | "
            f"Return type: {type(result).__name__} | "
            f"Time: {duration:.3f} ms"
        )

        return result

    return wrapper
