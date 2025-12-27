import requests
import json
import time

def test_api_endpoints():
    """Test all API endpoints"""
    base_url = "http://localhost:5000"
    
    print("Testing Anomaly Detection Agent API...")
    print("=" * 50)
    
    # Test 1: Health Check
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        if response.status_code == 200:
            print("✓ Health Check: PASSED")
            print(f"  Agent ID: {response.json()['agent_id']}")
        else:
            print("✗ Health Check: FAILED")
    except requests.exceptions.ConnectionError:
        print("✗ Health Check: Server not running")
        print("  Start server with: python api_server.py")
        return
    
    # Test 2: Stats Endpoint
    try:
        response = requests.get(f"{base_url}/stats", timeout=5)
        if response.status_code == 200:
            print("✓ Stats Endpoint: PASSED")
            stats = response.json()
            print(f"  Threshold: {stats['anomaly_threshold']}")
            print(f"  Detection Layers: {len(stats['detection_layers'])}")
        else:
            print("✗ Stats Endpoint: FAILED")
    except Exception as e:
        print(f"✗ Stats Endpoint: ERROR - {e}")
    
    # Test 3: Test Endpoint
    try:
        response = requests.get(f"{base_url}/test", timeout=5)
        if response.status_code == 200:
            print("✓ Test Endpoint: PASSED")
            result = response.json()
            print(f"  Test Score: {result['analysis_result']['anomaly_score']}")
            print(f"  Test Recommendation: {result['analysis_result']['recommendation']}")
        else:
            print("✗ Test Endpoint: FAILED")
    except Exception as e:
        print(f"✗ Test Endpoint: ERROR - {e}")
    
    # Test 4: Analyze Endpoint with Fraud Case
    fraud_data = {
        "transaction_id": "TXN-API-TEST-001",
        "aadhaar": "12345-XXXX-6789",
        "beneficiary_name": "API Test User",
        "program_id": "NREGA-2024",
        "transaction_details": {
            "amount": 8000,  # Very high amount
            "timestamp": "2025-12-28T02:00:00Z",  # Off hours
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
                {"date": "2025-12-25", "amount": 450, "location": "Patna", "time": "14:30"}
            ]
        }
    }
    
    try:
        response = requests.post(
            f"{base_url}/analyze", 
            json=fraud_data,
            headers={'Content-Type': 'application/json'},
            timeout=10
        )
        if response.status_code == 200:
            print("✓ Analyze Endpoint: PASSED")
            result = response.json()
            print(f"  Fraud Score: {result['anomaly_score']}")
            print(f"  Recommendation: {result['recommendation']}")
            print(f"  Confidence: {result['confidence']}")
            print(f"  Processing Time: {result['processing_time_ms']}ms")
            if result['anomaly_score'] > 100:
                print("  ✓ Correctly identified as high-risk transaction")
            else:
                print("  ✗ Failed to identify high-risk transaction")
        else:
            print("✗ Analyze Endpoint: FAILED")
            print(f"  Status: {response.status_code}")
            print(f"  Response: {response.text}")
    except Exception as e:
        print(f"✗ Analyze Endpoint: ERROR - {e}")
    
    print("\nAPI Test Complete!")

if __name__ == "__main__":
    test_api_endpoints()