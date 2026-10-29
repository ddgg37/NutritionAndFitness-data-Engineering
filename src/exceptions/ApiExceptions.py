# src/exceptions/api_exceptions.py
import logging
import requests

logger = logging.getLogger(__name__)

class ApiException:
    """This is a centralised class for Exceptions handling"""    

    @staticmethod
    def handleApiException(exc: Exception, api_name: str) -> None:
        """Log common API errors consistently across the project."""

        if isinstance(exc, requests.exceptions.HTTPError):
            response = exc.response
            status_code = response.status_code if response is not None else None

            if status_code == 429:
                logger.warning("%s: API rate limit exceeded (HTTP 429)", api_name)
            elif status_code in (502, 503, 504):
                logger.error(
                    "%s: Temporary server/gateway error (HTTP %s)",
                    api_name,
                    status_code,
                )
            else:
                logger.error(
                    "%s: HTTP request failed (HTTP %s)",
                    api_name,
                    status_code,
                )

        elif isinstance(exc, requests.exceptions.Timeout):
            logger.error("%s: API request timed out", api_name)

        elif isinstance(exc, requests.exceptions.ConnectionError):
            logger.error("%s: Connection to API failed", api_name)

        elif isinstance(exc, requests.exceptions.RequestException):
            logger.error("%s: Request failed: %s", api_name, exc)

        else:
            logger.exception("%s: Unexpected error", api_name)
