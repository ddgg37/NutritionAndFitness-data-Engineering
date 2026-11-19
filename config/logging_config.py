import logging

class LoggingConfig:
    """This class provides a centralised logging functionality"""

    @staticmethod
    def get_logging_level(env: str) -> int:
        if env.lower() == "dev":
            return logging.DEBUG

        return logging.INFO


    @staticmethod
    def setupLogging(env):
        logging.basicConfig(
            level=LoggingConfig.get_logging_level(env),
            format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )

    