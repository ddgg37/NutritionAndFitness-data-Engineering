import pdfplumber
import pandas as pd
from pathlib import Path
import logging

#Setting the logger in INFO level
LOG_LEVEL = logging.DEBUG
logging.basicConfig(level=LOG_LEVEL, format='%(levelname)s - %(message)s')
logger = logging.getLogger()

PDF_PATH = Path("data/raw/1_2024-adult-compendium_1_2024.pdf")
CSV_PATH = Path("data/processed/compendium_activities.csv")

def extract_text(pdf_path):
    """Extract text from every page of the PDF."""
    logger.info("Extracting text from PDF")

    rows = []

    with pdfplumber.open(pdf_path) as pdf:
        for page_number, page in enumerate(pdf.pages, start=1):
            logger.info("Extracting text from PDF")

            text = page.extract_text()

            if text:
                for line in text.splitlines():
                    rows.append({
                        "source_page": page_number,
                        "text": line.strip()
                    })

    if not rows:
        raise ValueError(
            "No text found. The PDF may contain scanned images."
        )

    return pd.DataFrame(rows)


def main():
    """Extract PDF text and export it to CSV."""
    logger.info("Starting in main function")
    logger.debug("Importing PDF from %s", PDF_PATH)


    df = extract_text(PDF_PATH)

    CSV_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(CSV_PATH, index=False, encoding="utf-8")

    print(f"Exported {len(df)} rows to {CSV_PATH}")


if __name__ == "__main__":
    main()