"""
Logging configuration for Binance Trading Bot.
Configures file and console logging to track API requests, responses, and errors.
"""

import logging
import sys
from pathlib import Path

# Log directory and default log file path
LOG_DIR = Path("logs")
LOG_FILE = LOG_DIR / "trading.log"


def setup_logger(name: str = "trading_bot", level: int = logging.INFO) -> logging.Logger:
    """
    Set up and return a configured Logger instance.
    Logs are written to 'logs/trading.log' and standard output.
    """
    # Create logs directory if it does not exist
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger(name)
    logger.setLevel(level)

    # Avoid duplicate handlers if setup_logger is called multiple times
    if logger.handlers:
        return logger

    # Log line format
    formatter = logging.Formatter(
        "[%(asctime)s] [%(levelname)s] [%(name)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # File Handler
    file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    # Console Handler (higher threshold, or stdout)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    return logger


# Default logger instance
logger = setup_logger()
