"""Excel loader – ingests medicines.xlsx into the DB."""
import os
import logging
import random
import pandas as pd
from sqlalchemy.orm import Session
from app.models.medicine import Medicine

logger = logging.getLogger(__name__)

MEDICINES_FILE = "data/medicines.xlsx"


def load_medicines_from_excel(db: Session):
    """
    Read medicines.xlsx and upsert into the medicines table.
    Skips medicines that already exist by name.
    """
    if not os.path.exists(MEDICINES_FILE):
        logger.warning(f"Excel file not found: {MEDICINES_FILE}. Skipping ingestion.")
        return

    try:
        df = pd.read_excel(MEDICINES_FILE, engine="openpyxl")
        df.columns = [str(c).strip().lower().replace(" ", "_") for c in df.columns]

        inserted = 0
        for _, row in df.iterrows():
            name = str(row.get("product_name", row.get("name", ""))).strip()
            if not name or name == "nan":
                continue
                
            exists = db.query(Medicine).filter(Medicine.name.ilike(name)).first()
            if exists:
                continue

            product_id = str(row.get("product_id", "")).strip()
            pzn = str(row.get("pzn", "")).strip()
            price = float(row.get("price_rec", row.get("price", 0.0)))
            pkg_size = str(row.get("package_size", "")).strip()
            desc = str(row.get("descriptions", row.get("description", ""))).strip()

            med = Medicine(
                product_id_original=product_id if product_id and product_id != "nan" else None,
                name=name,
                pzn=pzn if pzn and pzn != "nan" else None,
                price=price,
                package_size=pkg_size if pkg_size and pkg_size != "nan" else None,
                description=desc if desc and desc != "nan" else None,
                stock=random.randint(50, 200),  # Not in Excel → added by system
                prescription_required=False     # Will be populated later from order history
            )
            db.add(med)
            inserted += 1

        db.commit()
        logger.info(f"✅ Excel ingestion: {inserted} medicines loaded from {MEDICINES_FILE}.")
    except Exception as exc:
        db.rollback()
        logger.error(f"Excel ingestion failed: {exc}")
