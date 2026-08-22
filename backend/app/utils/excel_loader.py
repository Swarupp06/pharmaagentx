"""Excel loader ?" ingests medicines.xlsx into the DB as the Source of Truth."""
import os
import logging
import pandas as pd
from sqlalchemy.orm import Session
from app.models.medicine import Medicine

logger = logging.getLogger(__name__)

MEDICINES_FILE = "data/medicines.xlsx"
EXPECTED_COLUMNS = {
    "name", "generic_name", "brand", "category", "requires_prescription", 
    "dosage_form", "strength", "unit", "price_per_unit", "stock_quantity", 
    "reorder_level", "max_stock", "controlled_substance", "common_allergies", "description"
}

def load_medicines_from_excel(db: Session):
    if not os.path.exists(MEDICINES_FILE):
        logger.warning(f"Excel file not found: {MEDICINES_FILE}. Skipping ingestion.")
        return

    try:
        df = pd.read_excel(MEDICINES_FILE, engine="openpyxl")
        
        # Validate columns
        actual_columns = set(df.columns)
        missing = EXPECTED_COLUMNS - actual_columns
        if missing:
            raise ValueError(f"Missing required columns in Excel: {missing}")

        # Check duplicates
        if df["name"].duplicated().any():
            raise ValueError("Duplicate medicine names found in Excel.")

        inserted = 0
        for _, row in df.iterrows():
            name = str(row["name"]).strip()
            
            exists = db.query(Medicine).filter(Medicine.name.ilike(name)).first()
            if exists:
                continue

            def safe_str(val):
                return str(val).strip() if pd.notnull(val) else None

            med = Medicine(
                name=name,
                generic_name=safe_str(row["generic_name"]),
                brand=safe_str(row["brand"]),
                category=safe_str(row["category"]),
                prescription_required=bool(row["requires_prescription"]),
                dosage_form=safe_str(row["dosage_form"]),
                strength=safe_str(row["strength"]),
                unit=safe_str(row["unit"]),
                price=float(row["price_per_unit"]),
                stock=int(row["stock_quantity"]),
                reorder_level=int(row["reorder_level"]),
                max_stock=int(row["max_stock"]),
                controlled_substance=bool(row["controlled_substance"]),
                common_allergies=safe_str(row["common_allergies"]),
                description=safe_str(row["description"])
            )
            db.add(med)
            inserted += 1

        db.commit()
        logger.info(f"Excel ingestion: {inserted} medicines loaded from {MEDICINES_FILE}.")
    except Exception as exc:
        db.rollback()
        logger.error(f"Excel ingestion failed: {exc}")
        raise exc
