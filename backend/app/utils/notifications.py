import requests

def trigger_warehouse(order_data):
    try:
        requests.post(
            "http://localhost:8000/webhooks/warehouse",
            json=order_data
        )
    except Exception as e:
        print("Warehouse webhook failed:", e)

def send_email_notification(order_data):
    print(f"📧 Email sent for Order {order_data['order_id']}")

def send_whatsapp_notification(order_data):
    print(f"📱 WhatsApp sent for Order {order_data['order_id']}")