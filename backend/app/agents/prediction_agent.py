"""
Pharma Agent - Prediction Agent
"""
from datetime import datetime, timedelta
import logging
from app.agents.base_agent import BaseAgent, AgentContext
from app.models.user import User
from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.refill_prediction import RefillPrediction
from app.services.email_service import EmailService
from app.services.whatsapp_service import WhatsAppService

logger = logging.getLogger(__name__)


class PredictionAgent(BaseAgent):
    """
    Standalone periodic agent. Analyzes patient purchasing history to compute
    and insert/update RefillPredictions. Not part of the chat pipeline.
    """
    
    def __init__(self, db):
        super().__init__(name="prediction_agent", db=db)
        # Note: We override 'run' below or use 'execute' differently since Context is different
        
    def execute(self, context: AgentContext) -> AgentContext:
        """Not used standard way because it runs globally, but kept for interface compliance."""
        pass
        
    def run_for_all_patients(self):
        """Called by APScheduler."""
        logger.info("▶️ PredictionAgent assessing all users...")
        
        users = self.db.query(User).filter(User.auto_refill_enabled == True).all()
        for user in users:
            self._analyze_patient(user)
            
        self.db.commit()
        logger.info("✅ PredictionAgent completed run.")

    def _analyze_patient(self, user: User):
        # 1. Fetch historical orders
        orders = self.db.query(Order).filter(
            Order.user_id == user.id,
            Order.status == "approved"
        ).order_by(Order.order_date.desc()).all()
        
        if not orders:
            return
            
        # 2. Extract items map: medicine_id -> list of OrderItems
        med_history = {}
        for order in orders:
            for item in order.items:
                if item.medicine_id not in med_history:
                    med_history[item.medicine_id] = []
                med_history[item.medicine_id].append((order.order_date, item))

        today = datetime.utcnow()
        
        # 3. Calculate Refill Dates
        for med_id, histories in med_history.items():
            # Get latest purchase
            histories.sort(key=lambda x: x[0], reverse=True)
            latest_date, latest_item = histories[0]
            
            # Map Excel frequency to days
            # e.g. "Once daily", "Twice daily", "Weekly"
            freq = str(latest_item.dosage_frequency or "").lower()
            qty = latest_item.quantity
            days_supply = 30.0 # default fallback
            
            if "once daily" in freq:
                days_supply = qty
            elif "twice daily" in freq:
                days_supply = qty / 2.0
            elif "weekly" in freq:
                days_supply = qty * 7.0
            elif "monthly" in freq:
                days_supply = qty * 30.0
                
            est_refill_date = latest_date + timedelta(days=days_supply)
            
            # Upsert prediction
            prediction = self.db.query(RefillPrediction).filter(
                RefillPrediction.user_id == user.id,
                RefillPrediction.medicine_id == med_id
            ).first()
            
            if not prediction:
                prediction = RefillPrediction(
                    user_id=user.id,
                    medicine_id=med_id
                )
                self.db.add(prediction)
                
            prediction.last_purchase_date = latest_date
            prediction.estimated_refill_date = est_refill_date
            prediction.days_supply = days_supply
            
            # If refill date is within next 7 days, trigger alert
            days_until_refill = (est_refill_date - today).days
            if 0 < days_until_refill <= 7 and not prediction.alert_generated:
                EmailService.send_refill_reminder(user.email, med_id, days_until_refill)
                WhatsAppService.send_refill_reminder(user.phone, med_id, days_until_refill)
                prediction.alert_generated = True

