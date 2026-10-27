import pdfplumber
import pandas as pd
import re #regular expression
from pathlib import Path
import logging

#Setting the logger in INFO level
LOG_LEVEL = logging.INFO
logging.basicConfig(level=LOG_LEVEL, format='%(levelname)s - %(message)s')
logger = logging.getLogger()
# Suppress debug messages from PDF-related libraries
logging.getLogger("pdfminer").setLevel(logging.WARNING)
logging.getLogger("pdfplumber").setLevel(logging.WARNING)

PDF_PATH = Path("../data/raw/1_2024-adult-compendium_1_2024.pdf")
CSV_PATH = Path("../data/processed/compendium_activities.csv")

# Map the first two digits of each activity code
# to the corresponding major heading.
MAJOR_HEADINGS = {
    "01": "Bicycling",
    "02": "Conditioning exercises",
    "03": "Dancing",
    "04": "Fishing and hunting",
    "05": "Home activities",
    "06": "Home repair",
    "07": "Inactivity",
    "08": "Lawn and garden",
    "09": "Miscellaneous",
    "10": "Music playing",
    "11": "Occupation",
    "12": "Running",
    "13": "Self-care",
    "14": "Sexual activity",
    "15": "Sports",
    "16": "Transportation",
    "17": "Walking",
    "18": "Water activities",
    "19": "Winter activities",
    "20": "Religious activities",
    "21": "Volunteer activities",
    "22": "Video games",
}

def extract_activities(pdf_path):
    """Extract activities and separate them into structured fields."""
    logger.info("Extracting activities from PDF")

    activities = []
    current_activity = None

    # Match a maor heading, five-digit activity code, MET value and description.
    activity_pattern = re.compile(
        r"^\s*(.+?)\s+(\d{5})\s+(\d+(?:\.\d+)?)\s+(.+?)\s*$"
    )
    logger.debug("After regex")

    with pdfplumber.open(pdf_path) as pdf:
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
    logger.debug("Importing PDF from %s", PDF_PATH)

    df = extract_activities(PDF_PATH)

    CSV_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(CSV_PATH, index=False, encoding="utf-8")

    print(f"Exported {len(df)} rows to {CSV_PATH}")


if __name__ == "__main__":
    main()