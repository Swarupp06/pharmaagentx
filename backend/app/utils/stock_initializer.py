"""Stock initializer ?" No longer hardcodes medicines. Handled by Excel Loader."""
import logging
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)

def initialize_stock(db: Session):
    """
    Deprecated: The system now relies entirely on data/medicines.xlsx 
    as the canonical source of truth for stock and medicine metadata.
    """
    logger.info("initialize_stock called, but is now a no-op. Excel is the Source of Truth.")
    pass
