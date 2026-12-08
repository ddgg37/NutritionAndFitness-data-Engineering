import logging
import os

from config.settings import LOG_FILE
from logging.handlers import RotatingFileHandler

class logging_config:
    """This class provides a centralised logging functionality"""

    @staticmethod
    def get_logging_level(env: str) -> int:

        log_level = os.getenv("LOG_LEVEL", "debug")

        #if env.lower() == "dev":
        return logging.DEBUG if log_level == "debug" else logging.INFO

        #return logging.DEBUG


    @staticmethod
    def setup_logging(env):
        logging.basicConfig(
            level=logging_config.get_logging_level(env),
            format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )

        formatter = logging.Formatter(
            "%(asctime)s - %(levelname)s - %(name)s - %(message)s"
        )

        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)

        LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

        # Rotating file handler
        file_handler = RotatingFileHandler(
            LOG_FILE,
            maxBytes=5 * 1024 * 1024,
            backupCount=5,
            encoding="utf-8"
        )    

        file_handler.setFormatter(formatter)

        # Root logger configuration
        logging.basicConfig(
            level=logging_config.get_logging_level(env),
            handlers=[
                console_handler,
                file_handler
            ],
            force=True
        )

        # Reduce third-party library logging
        logging.getLogger("watchdog").setLevel(logging.WARNING)
        logging.getLogger("pdfminer").setLevel(logging.WARNING)
        logging.getLogger("pdfplumber").setLevel(logging.WARNING)
        logging.getLogger("urllib3").setLevel(logging.WARNING)