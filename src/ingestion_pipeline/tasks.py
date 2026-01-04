import os

import pdfplumber
import pytesseract
from PIL import Image
import logging
from io import BytesIO
from pathlib import Path
from typing import Dict
from src.agents.invoice_analyzer_agent import invoice_analyzer_agent
import re
from src.vectorstore.db_client import AsyncWeaviateDB

logger = logging.getLogger(__name__)


def clean_raw_text(raw_text: str) -> str:
    # Clean up OCR artifacts and formatting
    text = re.sub(r"[_]{2,}", " ", raw_text)  # Remove long underscores
    text = re.sub(r"([A-Za-z])[_]+([A-Za-z])", r"\1\2", text)  # Fix letters split by underscores
    text = re.sub(r"\s{2,}", " ", text)  # Collapse multiple spaces
    text = text.replace("\n", " ")  # convert newlines to space
    return text.strip()

def load_pdf_invoice(invoice_path) :

    # Open the PDF from the local file system
    with open(invoice_path, "rb") as f:
        pdf_bytes = BytesIO(f.read())

    full_text = ""
    with pdfplumber.open(pdf_bytes) as pdf:
        for page_number, page in enumerate(pdf.pages, start=1):
            page_text = page.extract_text() or ""

            if not page_text:
                for image in page.images:
                    im = Image.open(BytesIO(image['data']))
                    ocr_text = pytesseract.image_to_string(im)
                    page_text += ocr_text

            full_text += page_text + "\n"

    cleaned_text = clean_raw_text(full_text)

    return cleaned_text

def load_image_invoice(image_path):
    im = Image.open(image_path)
    ocr_text = pytesseract.image_to_string(im)
    cleaned_text = clean_raw_text(ocr_text)

    return cleaned_text



async def load_invoices(data_dir: Path):
    logger.info("Loading Invoices...")

    documents = os.listdir(data_dir)
    invoices = []
    for doc in documents:
        logger.info(f"Processing Invoice {doc}")
        source_path = Path(data_dir / doc)
        filename = source_path.stem

        raw_invoice = None

        if doc.endswith(".pdf"):
            raw_invoice = load_pdf_invoice(source_path)

        elif doc.endswith(tuple(["png", "jpg", "jpeg"])):
            raw_invoice = load_image_invoice(source_path)


        if raw_invoice:
            invoice = await invoice_analyzer_agent(raw_invoice=raw_invoice)
            if invoice:
                print(invoice)
                invoice.update({'doc_id' : filename, 'page_number' : 1, 'content': raw_invoice})
                invoices.append(invoice)

    return invoices




async def ingest_all_data(
    data_dir: str | Path,
    weaviate_client: AsyncWeaviateDB
) -> Dict[str, int]:
    data_dir = Path(data_dir)
    
    if not data_dir.exists():
        raise FileNotFoundError(f"Data directory not found: {data_dir}")
    
    stats = {
        "invoices": 0,
    }
    
    # 1. Load and insert PDF documents
    try:
        chunks = await load_invoices(data_dir)
        
        if chunks:
            logger.info(f"Inserting {len(chunks)} invoices chunks...")
            await weaviate_client.insert_invoices(chunks)
            stats["invoices"] = len(chunks)
            logger.info(f"Inserted {len(chunks)} invoices chunks")
    except Exception as e:
        logger.error(f"Error ingesting invoices: {e}")

    
    logger.info(f"Ingestion complete: {stats}")
    return stats


async def run_ingestion_pipeline(data_dir: str | Path = None):
    if data_dir is None:
        data_dir = "./data"
    
    data_dir = Path(data_dir)
    
    logger.info("="*60)
    logger.info("STARTING INGESTION PIPELINE")
    logger.info("="*60)
    logger.info(f"Data directory: {data_dir}")

    
    client = await AsyncWeaviateDB.get_instance()

    try:
        # Ingest all data
        stats = await ingest_all_data(data_dir, client)

        # Display results
        logger.info("\n" + "="*60)
        logger.info("INGESTION SUMMARY")
        logger.info("="*60)
        logger.info(f"Invoices : {stats['invoices']}")
        logger.info(f"Total items:     {sum(stats.values())}")
        logger.info("="*60)


        collection_stats = await client.get_collection_stats("Invoices")
        logger.info(f"Invoices: {collection_stats['object_count']} objects")
        
    except Exception as e:
        logger.error(f"Pipeline failed: {e}")
        raise
    
    logger.info("Ingestion pipeline completed successfully!")




