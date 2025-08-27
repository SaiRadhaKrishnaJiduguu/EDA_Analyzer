# utils/logger_config.py

import sys
import os
import logging
from logging import Logger
from pathlib import Path

PROJECT_ROOT_PATH = Path(__file__).parent.parent

class LogFilter(logging.Filter):
    """
    Log filter to get module path
    """
    def filter(self, record: logging.LogRecord) -> bool:
        file_path = record.pathname
        record.pathname = os.path.relpath(file_path, PROJECT_ROOT_PATH)
        return True

def get_logger() -> Logger:
    """
    Returns logger to log into terminal
    """
    logger = logging.getLogger('kcs_analyzer')
    logging_level = logging.INFO
    env_logging_level = os.getenv('KCS_ANALYZER_LOGGING_LEVEL')
    if env_logging_level:
        env_logging_level = env_logging_level.upper().strip()
    if env_logging_level in ['DEBUG', 'WARNING', 'ERROR']:
        if env_logging_level == 'DEBUG':
            logging_level = logging.DEBUG
        elif env_logging_level == 'WARNING':
            logging_level = logging.WARNING
        else:
            logging_level = logging.ERROR
    logger.setLevel(logging_level)
    if not logger.hasHandlers():
        handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter('%(asctime)s %(levelname)s %(pathname)s:%(lineno)d - %(message)s')
        handler.addFilter(LogFilter())
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    return logger

log = get_logger()