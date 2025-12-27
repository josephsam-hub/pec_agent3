import json
from agent_2_anomaly_detection import AnomalyDetectionAgent

def test_normal_transaction():
    """Test case 1: Normal transaction - should pass"""
    agent = AnomalyDetectionAgent()
    
    test_data = {
        "transaction_id": "TXN-NORMAL-001",
        "aadhaar": "12345-XXXX-6789",
        "beneficiary_name": "Normal User",
        "program_id": "NREGA-2024",
        "transaction_details": {
            "amount": 450,  # Normal amount
            "timestamp": "2025-12-28T10:30:00Z",  # Normal time
            "withdrawal_location": {
                "latitude": 25.5941,
                "longitude": 85.1376,
                "city": "Patna",  # Same as home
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
                {"date": "2025-12-24", "amount": 500, "location": "Patna", "time": "10:45"},
                {"date": "2025-12-23", "amount": 400, "location": "Patna", "time": "15:00"}
            ]
        }
    }
    
    result = agent.analyze_transaction(test_data)
    print("=== NORMAL TRANSACTION TEST ===")
    print(f"Anomaly Score: {result['anomaly_score']}")
    print(f"Recommendation: {result['recommendation']}")
    print(f"Expected: Score < 50, ALLOW_TRANSACTION")
    print()

def test_suspicious_amount():
    """Test case 2: Suspicious amount - should trigger alert"""
    agent = AnomalyDetectionAgent()
    
    test_data = {
        "transaction_id": "TXN-AMOUNT-002",
        "aadhaar": "12345-XXXX-6789",
        "beneficiary_name": "Amount Test",
        "program_id": "NREGA-2024",
        "transaction_details": {
            "amount": 2000,  # 4x normal amount
            "timestamp": "2025-12-28T10:30:00Z",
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
                {"date": "2025-12-24", "amount": 500, "location": "Patna", "time": "10:45"},
                {"date": "2025-12-23", "amount": 400, "location": "Patna", "time": "15:00"}
            ]
        }
    }
    
    result = agent.analyze_transaction(test_data)
    print("=== SUSPICIOUS AMOUNT TEST ===")
    print(f"Anomaly Score: {result['anomaly_score']}")
    print(f"Recommendation: {result['recommendation']}")
    print(f"Amount Anomaly Points: {result['analysis']['amount_anomaly']['points']}")
    print(f"Expected: Score 50-100, SEND_ALERT_TO_BENEFICIARY")
    print()

def test_impossible_travel():
    """Test case 3: Impossible travel - should block"""
    agent = AnomalyDetectionAgent()
    
    test_data = {
        "transaction_id": "TXN-TRAVEL-003",
        "aadhaar": "12345-XXXX-6789",
        "beneficiary_name": "Travel Test",
        "program_id": "NREGA-2024",
        "transaction_details": {
            "amount": 5000,  # High amount
            "timestamp": "2025-12-28T02:30:00Z",  # Off-hours
            "withdrawal_location": {
                "latitude": 28.7041,
                "longitude": 77.1025,
                "city": "Delhi",  # Far from home
                "state": "Delhi"
            },
            "atm_id": "HDFC-ATM-4521",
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
                {"date": "2025-12-24", "amount": 500, "location": "Patna", "time": "10:45"},
                {"date": "2025-12-23", "amount": 400, "location": "Patna", "time": "15:00"}
            ]
        }
    }
    
    result = agent.analyze_transaction(test_data)
    print("=== IMPOSSIBLE TRAVEL TEST ===")
    print(f"Anomaly Score: {result['anomaly_score']}")
    print(f"Recommendation: {result['recommendation']}")
    print(f"Geographic Anomaly: {result['analysis']['location_anomaly']['distance_km']} km")
    print(f"Amount Anomaly Points: {result['analysis']['amount_anomaly']['points']}")
    print(f"Location Anomaly Points: {result['analysis']['location_anomaly']['points']}")
    print(f"Temporal Anomaly Points: {result['analysis']['temporal_anomaly']['points']}")
    print(f"Alerts: {result['alerts']}")
    print(f"Expected: Score > 150, BLOCK_TRANSACTION")
    print()

def test_off_hours_transaction():
    """Test case 4: Off-hours transaction"""
    agent = AnomalyDetectionAgent()
    
    test_data = {
        "transaction_id": "TXN-HOURS-004",
        "aadhaar": "12345-XXXX-6789",
        "beneficiary_name": "Hours Test",
        "program_id": "NREGA-2024",
        "transaction_details": {
            "amount": 500,  # Normal amount
            "timestamp": "2025-12-28T03:00:00Z",  # 3 AM - off hours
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
                {"date": "2025-12-24", "amount": 500, "location": "Patna", "time": "10:45"},
                {"date": "2025-12-23", "amount": 400, "location": "Patna", "time": "15:00"}
            ]
        }
    }
    
    result = agent.analyze_transaction(test_data)
    print("=== OFF-HOURS TRANSACTION TEST ===")
    print(f"Anomaly Score: {result['anomaly_score']}")
    print(f"Recommendation: {result['recommendation']}")
    print(f"Temporal Anomaly: {result['analysis']['temporal_anomaly']['is_off_hours']}")
    print(f"Expected: Score 50-100, SEND_ALERT_TO_BENEFICIARY")
    print()

def test_coordinated_fraud():
    """Test case 5: Multiple anomalies - coordinated fraud"""
    agent = AnomalyDetectionAgent()
    
    test_data = {
        "transaction_id": "TXN-FRAUD-005",
        "aadhaar": "12345-XXXX-6789",
        "beneficiary_name": "Fraud Test",
        "program_id": "NREGA-2024",
        "transaction_details": {
            "amount": 8000,  # Very high amount
            "timestamp": "2025-12-28T01:00:00Z",  # 1 AM - very off hours
            "withdrawal_location": {
                "latitude": 19.0760,
                "longitude": 72.8777,
                "city": "Mumbai",  # Very far from home
                "state": "Maharashtra"
            },
            "atm_id": "ICICI-ATM-9999",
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
                {"date": "2025-12-24", "amount": 500, "location": "Patna", "time": "10:45"},
                {"date": "2025-12-23", "amount": 400, "location": "Patna", "time": "15:00"}
            ]
        }
    }
    
    result = agent.analyze_transaction(test_data)
    print("=== COORDINATED FRAUD TEST ===")
    print(f"Anomaly Score: {result['anomaly_score']}")
    print(f"Recommendation: {result['recommendation']}")
    print(f"Confidence: {result['confidence']}")
    print("Breakdown:")
    print(f"  Amount Anomaly: {result['analysis']['amount_anomaly']['points']} points")
    print(f"  Location Anomaly: {result['analysis']['location_anomaly']['points']} points")
    print(f"  Temporal Anomaly: {result['analysis']['temporal_anomaly']['points']} points")
    print(f"  Behavioral Anomaly: {result['analysis']['behavioral_anomaly']['points']} points")
    print(f"Alerts: {result['alerts']}")
    print(f"Expected: Score > 150, BLOCK_TRANSACTION")
    print()

def run_all_tests():
    """Run all test cases"""
    print("ANOMALY DETECTION AGENT - TEST SUITE")
    print("=" * 50)
    
    test_normal_transaction()
    test_suspicious_amount()
    test_impossible_travel()
    test_off_hours_transaction()
    test_coordinated_fraud()
    
    print("All tests completed successfully!")

if __name__ == "__main__":
    run_all_tests()