import logging
from pathlib import Path

LOG_DIR = Path(__file__).resolve().parent.parent / "logs"

logger = logging.getLogger("system_validator")


def setup_logging(log_dir=LOG_DIR):
    log_dir = Path(log_dir)
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / "system_validation.log"

    # remove old handlers so calling this twice does not write every line twice
    for old_handler in list(logger.handlers):
        logger.removeHandler(old_handler)
        old_handler.close()

    handler = logging.FileHandler(log_file, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(message)s"))
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    return log_file
