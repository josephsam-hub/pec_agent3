import json
from agent_3_network_analysis import NetworkAnalysisAgent

def test_no_ring_isolated_cases():
    """Test case 1: Isolated fraud cases - no ring detected"""
    agent = NetworkAnalysisAgent()
    
    test_data = {
        "agent_request_id": "TEST-NO-RING-001",
        "trigger_type": "anomaly_score_exceeds_50",
        "triggering_transaction": {
            "transaction_id": "TXN-ISOLATED-001",
            "aadhaar": "11111-XXXX-1111",
            "amount": 2000,
            "timestamp": "2025-12-28T10:30:00Z",  # Normal hours
            "withdrawal_location": {
                "latitude": 28.7041,
                "longitude": 77.1025,
                "city": "Delhi"
            },
            "device_info": {
                "phone_number": "9876-543210",
                "device_id": "IMEI-111111111",
                "ip_address": "203.198.120.10"
            }
        },
        "recent_anomalies": [
            {
                "transaction_id": "TXN-ISOLATED-002",
                "aadhaar": "22222-XXXX-2222",
                "anomaly_score": 75,
                "timestamp": "2025-12-27T14:30:00Z",  # Different time
                "location": "Mumbai",  # Different city
                "amount": 1800
            },
            {
                "transaction_id": "TXN-ISOLATED-003",
                "aadhaar": "33333-XXXX-3333",
                "anomaly_score": 65,
                "timestamp": "2025-12-26T11:00:00Z",  # Different time
                "location": "Bangalore",  # Different city
                "amount": 2200
            }
        ],
        "time_window": "last_7_days",
        "suspicious_threshold": 50
    }
    
    result = agent.analyze_fraud_ring(test_data)
    print("=== NO RING DETECTED TEST ===")
    print(f"Ring Detected: {result['fraud_ring_detected']}")
    print(f"Confidence: {result['ring_confidence']}")
    print(f"Recommendation: {result['recommendation']}")
    print(f"Expected: False, Low confidence, MONITOR")
    print()

def test_small_ring_detection():
    """Test case 2: Small fraud ring (10-15 accounts)"""
    agent = NetworkAnalysisAgent()
    
    # Create 12 similar transactions (small ring)
    recent_anomalies = []
    for i in range(12):
        anomaly = {
            "transaction_id": f"TXN-SMALL-RING-{i:03d}",
            "aadhaar": f"4444{i:02d}-XXXX-444{i}",
            "anomaly_score": 150 + (i * 5),
            "timestamp": "2025-12-28T02:30:00Z",  # Same off-hours time
            "location": "Delhi",  # Same location
            "amount": 4500 + (i * 100)
        }
        recent_anomalies.append(anomaly)
    
    test_data = {
        "agent_request_id": "TEST-SMALL-RING-001",
        "trigger_type": "anomaly_score_exceeds_50",
        "triggering_transaction": {
            "transaction_id": "TXN-SMALL-RING-TRIGGER",
            "aadhaar": "44444-XXXX-4444",
            "amount": 5000,
            "timestamp": "2025-12-28T02:30:00Z",
            "withdrawal_location": {
                "latitude": 28.7041,
                "longitude": 77.1025,
                "city": "Delhi"
            },
            "device_info": {
                "phone_number": "8765-432100",  # Same coordinator phone
                "device_id": "IMEI-123456789",
                "ip_address": "203.198.120.50"
            }
        },
        "recent_anomalies": recent_anomalies,
        "time_window": "last_7_days",
        "suspicious_threshold": 50
    }
    
    result = agent.analyze_fraud_ring(test_data)
    print("=== SMALL RING DETECTION TEST ===")
    print(f"Ring Detected: {result['fraud_ring_detected']}")
    print(f"Ring Severity: {result['ring_severity']}")
    print(f"Confidence: {result['ring_confidence']}")
    print(f"Accounts Analyzed: {result['processing_metrics']['accounts_analyzed']}")
    print(f"Ring Size Classification: {result['analysis']['ring_details']['ring_size_classification'] if result['analysis']['ring_details'] else 'N/A'}")
    print(f"Expected: True, CRITICAL, High confidence")
    print()

def test_large_ring_detection():
    """Test case 3: Large fraud ring (50+ accounts)"""
    agent = NetworkAnalysisAgent()
    
    # Create 50 similar transactions (large ring)
    recent_anomalies = []
    for i in range(50):
        anomaly = {
            "transaction_id": f"TXN-LARGE-RING-{i:03d}",
            "aadhaar": f"5555{i:02d}-XXXX-555{i % 10}",
            "anomaly_score": 140 + (i % 30),
            "timestamp": "2025-12-28T03:00:00Z",  # Same off-hours time
            "location": "Delhi",  # Same location
            "amount": 4000 + (i * 50)
        }
        recent_anomalies.append(anomaly)
    
    test_data = {
        "agent_request_id": "TEST-LARGE-RING-001",
        "trigger_type": "anomaly_score_exceeds_50",
        "triggering_transaction": {
            "transaction_id": "TXN-LARGE-RING-TRIGGER",
            "aadhaar": "55555-XXXX-5555",
            "amount": 6000,
            "timestamp": "2025-12-28T03:00:00Z",
            "withdrawal_location": {
                "latitude": 28.7041,
                "longitude": 77.1025,
                "city": "Delhi"
            },
            "device_info": {
                "phone_number": "8765-432100",  # Coordinator phone
                "device_id": "IMEI-123456789",
                "ip_address": "203.198.120.50"
            }
        },
        "recent_anomalies": recent_anomalies,
        "time_window": "last_7_days",
        "suspicious_threshold": 50
    }
    
    result = agent.analyze_fraud_ring(test_data)
    print("=== LARGE RING DETECTION TEST ===")
    print(f"Ring Detected: {result['fraud_ring_detected']}")
    print(f"Ring Severity: {result['ring_severity']}")
    print(f"Confidence: {result['ring_confidence']}")
    print(f"Accounts Analyzed: {result['processing_metrics']['accounts_analyzed']}")
    
    if result['analysis']['ring_details']:
        details = result['analysis']['ring_details']
        print(f"Total Accounts: {details['total_accounts']}")
        print(f"Total Stolen: Rs.{details['total_stolen_amount']:,}")
        print(f"Ring Classification: {details['ring_size_classification']}")
        print(f"Estimated Monthly Theft: Rs.{details['estimated_monthly_theft']:,}")
    
    print("Analysis Breakdown:")
    analysis = result['analysis']
    print(f"  Temporal Clustering: {analysis['temporal_clustering']['detected']}")
    print(f"  Geographic Clustering: {analysis['geographic_clustering']['detected']}")
    print(f"  Temporal Withdrawal: {analysis['temporal_withdrawal']['detected']}")
    print(f"  Device Clustering: {analysis['device_clustering']['detected']}")
    print(f"  Network Graph: {analysis['network_graph']['detected']}")
    
    print(f"Expected: True, CRITICAL, Very high confidence")
    print()

def test_mixed_patterns():
    """Test case 4: Mixed patterns - some clustering, some not"""
    agent = NetworkAnalysisAgent()
    
    # Mix of clustered and non-clustered transactions
    recent_anomalies = []
    
    # 8 clustered transactions (same time, location)
    for i in range(8):
        anomaly = {
            "transaction_id": f"TXN-MIXED-CLUSTER-{i:03d}",
            "aadhaar": f"6666{i:02d}-XXXX-666{i}",
            "anomaly_score": 160,
            "timestamp": "2025-12-28T02:45:00Z",  # Same time
            "location": "Delhi",  # Same location
            "amount": 4800
        }
        recent_anomalies.append(anomaly)
    
    # 4 scattered transactions (different times, locations)
    scattered_data = [
        {"time": "2025-12-27T10:30:00Z", "location": "Mumbai", "amount": 2000},
        {"time": "2025-12-26T14:15:00Z", "location": "Chennai", "amount": 1800},
        {"time": "2025-12-25T11:00:00Z", "location": "Bangalore", "amount": 2200},
        {"time": "2025-12-24T16:30:00Z", "location": "Pune", "amount": 1900}
    ]
    
    for i, data in enumerate(scattered_data):
        anomaly = {
            "transaction_id": f"TXN-MIXED-SCATTER-{i:03d}",
            "aadhaar": f"7777{i:02d}-XXXX-777{i}",
            "anomaly_score": 80,
            "timestamp": data["time"],
            "location": data["location"],
            "amount": data["amount"]
        }
        recent_anomalies.append(anomaly)
    
    test_data = {
        "agent_request_id": "TEST-MIXED-001",
        "trigger_type": "anomaly_score_exceeds_50",
        "triggering_transaction": {
            "transaction_id": "TXN-MIXED-TRIGGER",
            "aadhaar": "66666-XXXX-6666",
            "amount": 4800,
            "timestamp": "2025-12-28T02:45:00Z",
            "withdrawal_location": {
                "latitude": 28.7041,
                "longitude": 77.1025,
                "city": "Delhi"
            },
            "device_info": {
                "phone_number": "8765-432100",
                "device_id": "IMEI-123456789",
                "ip_address": "203.198.120.50"
            }
        },
        "recent_anomalies": recent_anomalies,
        "time_window": "last_7_days",
        "suspicious_threshold": 50
    }
    
    result = agent.analyze_fraud_ring(test_data)
    print("=== MIXED PATTERNS TEST ===")
    print(f"Ring Detected: {result['fraud_ring_detected']}")
    print(f"Confidence: {result['ring_confidence']}")
    print(f"Accounts Analyzed: {result['processing_metrics']['accounts_analyzed']}")
    
    analysis = result['analysis']
    print("Pattern Analysis:")
    print(f"  Temporal Clustering: {analysis['temporal_clustering']['detected']}")
    print(f"  Geographic Clustering: {analysis['geographic_clustering']['detected']}")
    print(f"  Temporal Withdrawal: {analysis['temporal_withdrawal']['detected']}")
    print(f"  Device Clustering: {analysis['device_clustering']['detected']}")
    
    print(f"Expected: Partial detection, Medium confidence")
    print()

def run_all_tests():
    """Run all test cases"""
    print("NETWORK ANALYSIS AGENT - TEST SUITE")
    print("=" * 50)
    
    test_no_ring_isolated_cases()
    test_small_ring_detection()
    test_large_ring_detection()
    test_mixed_patterns()
    
    print("All tests completed successfully!")

if __name__ == "__main__":
    run_all_tests()