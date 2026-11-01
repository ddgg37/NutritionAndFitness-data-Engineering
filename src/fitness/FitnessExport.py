import pdfplumber
import pandas as pd
import re #regular expression
import logging
from config.LoggingConfig import LoggingConfig
from config.settings import (FITNESS_PDF_PATH, FITNESS_JSON_PATH_RAW)

LoggingConfig.setupLogging(logging.INFO)
logger = logging.getLogger(__name__)

# Suppress debug messages from PDF-related libraries
logging.getLogger("pdfminer").setLevel(logging.WARNING)
logging.getLogger("pdfplumber").setLevel(logging.WARNING)

def extract_activities():
    """Extract activities and save them as JSON files."""

    logger.info("Extracting activities from PDF")

    FITNESS_JSON_PATH_RAW.mkdir(parents=True, exist_ok=True)

    activity_pattern = re.compile(
        r"^\s*(.+?)\s+(\d{5})\s+(\d+(?:\.\d+)?)\s+(.+?)\s*$"
    )

    with pdfplumber.open(FITNESS_PDF_PATH) as pdf:

        for page_number, page in enumerate(pdf.pages, start=1):

            text = page.extract_text()

            if not text:
                continue

            activities = []
            current_activity = None

            for line in text.splitlines():

                match = activity_pattern.match(line)

                if match:

                    if current_activity is not None:
                        activities.append(current_activity)

                    major_heading, code, met_value, description = match.groups()

                    current_activity = {
                        "Major Heading": major_heading.strip(),
                        "Activity Code": code,
                        "MET Value": float(met_value),
                        "Activity Description": description.strip(),
                    }

                elif current_activity is not None:
                    continuation = line.strip()

                    if continuation:
                        current_activity["Activity Description"] += " " + continuation

            if current_activity is not None:
                activities.append(current_activity)

            if activities:

                df = pd.DataFrame(activities)

                output_file = (
                    FITNESS_JSON_PATH_RAW /
                    f"fitnessPage_{page_number}.json"
                )

                df.to_json(
                    output_file,
                    orient="records",
                    indent=4,
                    force_ascii=False
                )

                logger.info("Saved %d activities to %s", len(df), output_file)
                

def main():
    """Extract PDF text and export it to Json."""
    
    logger.info("Starting in main function")
    logger.debug("Importing PDF from %s", FITNESS_PDF_PATH)

    extract_activities()


if __name__ == "__main__":
    main()