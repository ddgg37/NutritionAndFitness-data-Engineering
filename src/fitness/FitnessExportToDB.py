import pdfplumber
import pandas as pd
import re #regular expression
import logging
from config.LoggingConfig import LoggingConfig
from src.duckdbUtilities.DuckdbExporter import DuckdbExporter
from config.settings import (FITNESS_PDF_PATH, FITNESS_DUCKDB_PATH_STAGING)

LoggingConfig.setupLogging(logging.INFO)
logger = logging.getLogger(__name__)

# Suppress debug messages from PDF-related libraries
logging.getLogger("pdfminer").setLevel(logging.WARNING)
logging.getLogger("pdfplumber").setLevel(logging.WARNING)

def extract_activities():
    """Extract activities and separate them into structured fields."""
    logger.info("Extracting activities from PDF")

    activities = []
    current_activity = None

    # Match a maor heading, five-digit activity code, MET value and description.
    activity_pattern = re.compile(
        r"^\s*(.+?)\s+(\d{5})\s+(\d+(?:\.\d+)?)\s+(.+?)\s*$"
    )
    logger.debug("After regex")

    with pdfplumber.open(FITNESS_PDF_PATH) as pdf:
        logger.debug("Inside pdfplumber")
    
        for page_number, page in enumerate(pdf.pages, start=1):    
            text = page.extract_text()

            if text:
                logger.debug("Page %d preview:\n%.1000s", page_number, text)

            if not text:
                continue

            for line in text.splitlines():
                match = activity_pattern.match(line)
                
                if match:
                    #if it matches the regex rule
                    # Save the previous activity if current_activity is not empty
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
                    # Join description text that continues onto
                    # another line.
                    continuation = line.strip()

                    if continuation:
                        current_activity[
                            "Activity Description"
                        ] += " " + continuation

    # Save the final activity.
    if current_activity is not None:
        activities.append(current_activity)

    if not activities:
        raise ValueError(
            "No activities found. Check the PDF text format."
        )

    return pd.DataFrame(activities)


def main():
    """Extract PDF text and export it to CSV."""
    
    logger.info("Starting in main function")
    logger.debug("Importing PDF from %s", FITNESS_PDF_PATH)

    df = extract_activities()

    #CSV_PATH.parent.mkdir(parents=True, exist_ok=True)
    #df.to_csv(CSV_PATH, index=False, encoding="utf-8")
    DuckdbExporter.saveFitnessDataToDuckDB(df, FITNESS_DUCKDB_PATH_STAGING)


    print(f"Exported {len(df)} rows to {FITNESS_DUCKDB_PATH_STAGING}")


if __name__ == "__main__":
    main()