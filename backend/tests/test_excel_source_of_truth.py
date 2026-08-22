import pytest
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base
from app.models.medicine import Medicine
from app.utils.excel_loader import load_medicines_from_excel
from app.agents.policy_agent import PolicyAgent
from app.agents.inventory_agent import InventoryAgent
from app.agents.base_agent import AgentContext, ExtractedMedicine

# Setup in-memory DB for tests
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="function")
def db_session():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

def test_excel_loader_populates_db(db_session):
    # Tests requirements 1, 2, 3, 4, 5, 6, 7, 8
    load_medicines_from_excel(db_session)
    count = db_session.query(Medicine).count()
    assert count == 5, f"Expected 5 medicines, got {count}"
    
    # Check specific mappings for Paracetamol
    para = db_session.query(Medicine).filter(Medicine.name == "Paracetamol").first()
    assert para is not None
    assert para.stock == 300
    assert para.prescription_required is False
    assert para.controlled_substance is False

    # Check Amoxicillin mappings
    amox = db_session.query(Medicine).filter(Medicine.name == "Amoxicillin").first()
    assert amox is not None
    assert amox.stock == 150
    assert amox.prescription_required is True
    assert amox.common_allergies == "penicillin"

def test_inventory_agent_rejects_insufficient_stock(db_session):
    load_medicines_from_excel(db_session)
    agent = InventoryAgent(db=db_session)
    
    context = AgentContext(user_id=1, session_id="test", raw_message="")
    context.intent = "order"
    context.policy_approved = True
    context.extracted_medicines = [ExtractedMedicine(name="Paracetamol", quantity=400, dosage="")] # Only 300 in stock

    
    context = agent.run(context)
    assert context.inventory_approved is False
    assert "Insufficient stock" in context.inventory_notes[0]

def test_inventory_agent_deducts_stock(db_session):
    load_medicines_from_excel(db_session)
    agent = InventoryAgent(db=db_session)
    
    para = db_session.query(Medicine).filter(Medicine.name == "Paracetamol").first()
    initial_stock = para.stock
    
    context = AgentContext(user_id=1, session_id="test", raw_message="")
    context.intent = "order"
    context.policy_approved = True
    context.extracted_medicines = [ExtractedMedicine(name="Paracetamol", quantity=3, dosage="")]
    
    context = agent.run(context)
    assert context.inventory_approved is True
    
    # Refresh object
    db_session.refresh(para)
    assert para.stock == initial_stock - 3
    assert para.stock >= 0

def test_policy_agent_checks_allergies(db_session):
    from app.models.medical_record import MedicalRecord
    load_medicines_from_excel(db_session)
    agent = PolicyAgent(db=db_session)
    
    # Create medical record with penicillin allergy
    record = MedicalRecord(user_id=1, allergy_text="penicillin")
    db_session.add(record)
    db_session.commit()
    
    context = AgentContext(user_id=1, session_id="test", raw_message="")
    context.intent = "order"
    # Amoxicillin has penicillin allergy in excel
    context.extracted_medicines = [ExtractedMedicine(name="Amoxicillin", quantity=1, dosage="")]
    
    context = agent.run(context)
    assert context.policy_approved is False
    assert context.allergy_conflict is True
    assert any("allergy" in r for r in context.policy_reasons)
