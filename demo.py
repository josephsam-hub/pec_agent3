from agent_2_anomaly_detection import AnomalyDetectionAgent
import json

def demo_anomaly_detection():
    """Demonstrate the Anomaly Detection Agent with various scenarios"""
    
    print("ANOMALY DETECTION AGENT - LIVE DEMO")
    print("=" * 60)
    print()
    
    agent = AnomalyDetectionAgent()
    
    # Scenario 1: Normal Transaction
    print("SCENARIO 1: Normal Rural Worker Transaction")
    print("-" * 45)
    
    normal_transaction = {
        "transaction_id": "TXN-NORMAL-001",
        "aadhaar": "12345-XXXX-6789",
        "beneficiary_name": "Ravi Kumar",
        "program_id": "NREGA-2024",
        "transaction_details": {
            "amount": 480,
            "timestamp": "2025-12-28T11:15:00Z",
            "withdrawal_location": {
                "latitude": 25.5941,
                "longitude": 85.1376,
                "city": "Patna",
                "state": "Bihar"
            },
            "atm_id": "SBI-ATM-1234",
            "device_type": "ATM",
            "ip_address": "203.198.120.50"
        },
        "beneficiary_profile": {
            "enrollment_date": "2024-01-15",
            "home_location": {
                "latitude": 25.5941,
                "longitude": 85.1376,
                "city": "Patna",
                "state": "Bihar"
            },
            "program_enrollment": "NREGA",
            "beneficiary_type": "Rural Worker"
        },
        "historical_data": {
            "last_30_days_transactions": [
                {"date": "2025-12-27", "amount": 500, "location": "Patna", "time": "11:30"},
                {"date": "2025-12-26", "amount": 400, "location": "Patna", "time": "10:15"},
                {"date": "2025-12-25", "amount": 450, "location": "Patna", "time": "14:30"},
                {"date": "2025-12-24", "amount": 520, "location": "Patna", "time": "10:45"},
                {"date": "2025-12-23", "amount": 380, "location": "Patna", "time": "15:00"}
            ]
        }
    }
    
    result = agent.analyze_transaction(normal_transaction)
    print(f"Transaction: Rs.{normal_transaction['transaction_details']['amount']} in {normal_transaction['transaction_details']['withdrawal_location']['city']} at 11:15 AM")
    print(f"Anomaly Score: {result['anomaly_score']}")
    print(f"Recommendation: {result['recommendation']}")
    print(f"Status: {'NORMAL' if result['anomaly_score'] < 50 else 'SUSPICIOUS'}")
    print()
    
    # Scenario 2: Suspicious Amount
    print("SCENARIO 2: Suspicious High Amount")
    print("-" * 35)
    
    suspicious_transaction = {
        "transaction_id": "TXN-SUSPICIOUS-002",
        "aadhaar": "98765-XXXX-4321",
        "beneficiary_name": "Priya Sharma",
        "program_id": "NREGA-2024",
        "transaction_details": {
            "amount": 3500,  # Much higher than normal
            "timestamp": "2025-12-28T14:30:00Z",
            "withdrawal_location": {
                "latitude": 25.5941,
                "longitude": 85.1376,
                "city": "Patna",
                "state": "Bihar"
            },
            "atm_id": "HDFC-ATM-5678",
            "device_type": "ATM",
            "ip_address": "203.198.120.51"
        },
        "beneficiary_profile": {
            "enrollment_date": "2024-02-10",
            "home_location": {
                "latitude": 25.5941,
                "longitude": 85.1376,
                "city": "Patna",
                "state": "Bihar"
            },
            "program_enrollment": "NREGA",
            "beneficiary_type": "Rural Worker"
        },
        "historical_data": {
            "last_30_days_transactions": [
                {"date": "2025-12-27", "amount": 600, "location": "Patna", "time": "12:30"},
                {"date": "2025-12-26", "amount": 550, "location": "Patna", "time": "11:15"},
                {"date": "2025-12-25", "amount": 500, "location": "Patna", "time": "13:30"},
                {"date": "2025-12-24", "amount": 650, "location": "Patna", "time": "14:45"},
                {"date": "2025-12-23", "amount": 480, "location": "Patna", "time": "16:00"}
            ]
        }
    }
    
    result = agent.analyze_transaction(suspicious_transaction)
    print(f"Transaction: Rs.{suspicious_transaction['transaction_details']['amount']} in {suspicious_transaction['transaction_details']['withdrawal_location']['city']} at 2:30 PM")
    print(f"Anomaly Score: {result['anomaly_score']}")
    print(f"Recommendation: {result['recommendation']}")
    print(f"Amount Analysis: {result['analysis']['amount_anomaly']['deviation_percent']:.0f}% above normal")
    print(f"Status: {'SUSPICIOUS - Verify with beneficiary' if 50 <= result['anomaly_score'] <= 100 else 'HIGH RISK'}")
    print()
    
    # Scenario 3: Fraud Alert - Multiple Red Flags
    print("SCENARIO 3: FRAUD ALERT - Multiple Red Flags")
    print("-" * 45)
    
    fraud_transaction = {
        "transaction_id": "TXN-FRAUD-003",
        "aadhaar": "11111-XXXX-2222",
        "beneficiary_name": "Amit Singh",
        "program_id": "NREGA-2024",
        "transaction_details": {
            "amount": 9500,  # Extremely high amount
            "timestamp": "2025-12-28T03:45:00Z",  # 3:45 AM - very off hours
            "withdrawal_location": {
                "latitude": 19.0760,  # Mumbai
                "longitude": 72.8777,
                "city": "Mumbai",
                "state": "Maharashtra"
            },
            "atm_id": "AXIS-ATM-9999",
            "device_type": "ATM",
            "ip_address": "203.198.120.99"
        },
        "beneficiary_profile": {
            "enrollment_date": "2024-03-05",
            "home_location": {
                "latitude": 26.9124,  # Lucknow
                "longitude": 80.9739,
                "city": "Lucknow",
                "state": "Uttar Pradesh"
            },
            "program_enrollment": "NREGA",
            "beneficiary_type": "Rural Worker"
        },
        "historical_data": {
            "last_30_days_transactions": [
                {"date": "2025-12-27", "amount": 350, "location": "Lucknow", "time": "10:30"},
                {"date": "2025-12-26", "amount": 400, "location": "Lucknow", "time": "11:15"},
                {"date": "2025-12-25", "amount": 300, "location": "Lucknow", "time": "09:30"},
                {"date": "2025-12-24", "amount": 450, "location": "Lucknow", "time": "14:45"},
                {"date": "2025-12-23", "amount": 380, "location": "Lucknow", "time": "12:00"}
            ]
        }
    }
    
    result = agent.analyze_transaction(fraud_transaction)
    print(f"Transaction: Rs.{fraud_transaction['transaction_details']['amount']} in {fraud_transaction['transaction_details']['withdrawal_location']['city']} at 3:45 AM")
    print(f"Home Location: {fraud_transaction['beneficiary_profile']['home_location']['city']}")
    print(f"Distance: {result['analysis']['location_anomaly']['distance_km']} km from home")
    print(f"Anomaly Score: {result['anomaly_score']} (Threshold: {agent.anomaly_threshold})")
    print(f"Confidence: {result['confidence']}")
    print(f"Recommendation: {result['recommendation']}")
    print(f"Priority: {result['action_priority']}")
    print()
    print("RED FLAGS DETECTED:")
    for alert in result['alerts']:
        print(f"  - {alert}")
    print()
    print("NEXT STEPS:")
    for i, step in enumerate(result['next_steps'], 1):
        print(f"  {i}. {step}")
    print()
    
    # Summary
    print("DETECTION SUMMARY")
    print("-" * 20)
    print(f"Amount Anomaly:     {result['analysis']['amount_anomaly']['points']} points ({result['analysis']['amount_anomaly']['severity']})")
    print(f"Location Anomaly:   {result['analysis']['location_anomaly']['points']} points ({result['analysis']['location_anomaly']['severity']})")
    print(f"Temporal Anomaly:   {result['analysis']['temporal_anomaly']['points']} points ({result['analysis']['temporal_anomaly']['severity']})")
    print(f"Behavioral Anomaly: {result['analysis']['behavioral_anomaly']['points']} points ({result['analysis']['behavioral_anomaly']['severity']})")
    print(f"TOTAL SCORE:        {result['anomaly_score']} points")
    print()
    
    if result['anomaly_score'] > 150:
        print("VERDICT: BLOCK TRANSACTION IMMEDIATELY")
    elif result['anomaly_score'] > 100:
        print("VERDICT: VERIFY WITH OTP")
    elif result['anomaly_score'] > 50:
        print("VERDICT: SEND ALERT TO BENEFICIARY")
    else:
        print("VERDICT: ALLOW TRANSACTION")
    
    print()
    print("Agent 2 (Anomaly Detection) analysis complete!")
    print("Next: Send to Agent 3 (Network Analysis) if score > 50")

if __name__ == "__main__":
    demo_anomaly_detection()