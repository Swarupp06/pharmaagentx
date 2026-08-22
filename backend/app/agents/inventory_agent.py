"""
Pharma Agent - Inventory Agent
"""
from typing import Dict, Any
from app.agents.base_agent import BaseAgent, AgentContext
from app.models.medicine import Medicine
from app.models.order import Order
from app.models.order_item import OrderItem


class InventoryAgent(BaseAgent):
    """
    Validates stock, deducts inventory, and creates initial order record in DB.
    Only runs if PolicyAgent approved.
    """
    def __init__(self, db):
        super().__init__(name="inventory_agent", db=db)
        
    def execute(self, context: AgentContext) -> AgentContext:
        # Skip if policy failed or not ordering
        if not context.policy_approved or context.intent not in ["order", "refill"]:
            return context
            
        if not context.extracted_medicines:
            context.inventory_approved = False
            context.inventory_notes.append("No medicines extracted to fulfill.")
            return context

        notes = []
        enriched_items = []
        total_amount = 0.0
        
        # 1. Verify stock for all requests
        for med in context.extracted_medicines:
            db_med = self.db.query(Medicine).filter(Medicine.name.ilike(f"%{med.name}%")).first()
            if not db_med:
                continue  # Should be caught by policy, but just in case
                
            if db_med.stock < med.quantity:
                notes.append(f"Insufficient stock for '{db_med.name}': requested {med.quantity}, available {db_med.stock}.")
            else:
                price = getattr(db_med, 'price', getattr(db_med, 'price_per_unit', 0.0))
                enriched_items.append({
                    "medicine_id": db_med.id,
                    "medicine_name": db_med.name,
                    "quantity": med.quantity,
                    "dosage_frequency": med.dosage,
                    "price_at_time": price,
                })
                total_amount += (price * med.quantity)

        # 2. Block if any stock missing
        if len(notes) > 0:
            context.inventory_approved = False
            context.inventory_notes = notes
            return context

        # 3. Deduct stock and Create DB Order
        try:
            # Deduct stock
            for item in enriched_items:
                db_med = self.db.query(Medicine).filter(Medicine.id == item["medicine_id"]).first()
                if db_med:
                    db_med.stock -= item["quantity"]
                    self.db.add(db_med)

            # Create Order
            order = Order(
                user_id=context.user_id,
                status="approved",
                total_amount=total_amount,
                prescription_verified=context.prescription_mentioned
            )
            self.db.add(order)
            self.db.flush() # Needed to get order.id
            
            # Create Order Items
            for item in enriched_items:
                order_item = OrderItem(
                    order_id=order.id,
                    medicine_id=item["medicine_id"],
                    quantity=item["quantity"],
                    dosage_frequency=item["dosage_frequency"],
                    price_at_time=item["price_at_time"]
                )
                self.db.add(order_item)
                
            self.db.commit()
            
            # Pass success up chain
            context.order_id = order.id
            context.enriched_items = enriched_items
            context.inventory_approved = True
            
        except Exception as exc:
            self.db.rollback()
            raise exc

        return context
