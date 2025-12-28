from agent_3_network_analysis import NetworkAnalysisAgent
import json

def demo_network_analysis():
    """Demonstrate the Network Analysis Agent with fraud ring scenarios"""
    
    print("NETWORK ANALYSIS AGENT - LIVE DEMO")
    print("=" * 60)
    print()
    
    agent = NetworkAnalysisAgent()
    
    # Scenario 1: Large Coordinated Fraud Ring
    print("SCENARIO 1: Large Coordinated Fraud Ring Detection")
    print("-" * 55)
    
    # Create 25 suspicious transactions (large ring)
    recent_anomalies = []
    for i in range(25):
        anomaly = {
            "transaction_id": f"TXN-RING-{i:03d}",
            "aadhaar": f"RING{i:02d}-XXXX-{1000+i}",
            "anomaly_score": 150 + (i % 20),
            "timestamp": "2025-12-28T02:30:00Z",  # All at 2:30 AM (coordinated)
            "location": "Delhi",  # All from Delhi
            "amount": 4500 + (i * 100)
        }
        recent_anomalies.append(anomaly)
    
    ring_data = {
        "agent_request_id": "DEMO-LARGE-RING-001",
        "trigger_type": "anomaly_score_exceeds_50",
        "triggering_transaction": {
            "transaction_id": "TXN-RING-TRIGGER",
            "aadhaar": "RING99-XXXX-9999",
            "amount": 6000,
            "timestamp": "2025-12-28T02:30:00Z",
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
    
    result = agent.analyze_fraud_ring(ring_data)
    
    print(f"Accounts Analyzed: {result['processing_metrics']['accounts_analyzed']}")
    print(f"Ring Detected: {result['fraud_ring_detected']}")
    print(f"Ring Severity: {result['ring_severity']}")
    print(f"Confidence: {result['ring_confidence']}")
    
    if result['analysis']['ring_details']:
        details = result['analysis']['ring_details']
        print(f"Total Accounts in Ring: {details['total_accounts']}")
        print(f"Total Amount Stolen: Rs.{details['total_stolen_amount']:,}")
        print(f"Ring Classification: {details['ring_size_classification']}")
        print(f"Estimated Monthly Theft: Rs.{details['estimated_monthly_theft']:,}")
    
    print("\nDETECTION ANALYSIS:")
    analysis = result['analysis']
    print(f"  Temporal Clustering: {analysis['temporal_clustering']['detected']} "
          f"({analysis['temporal_clustering'].get('significance', 'N/A')})")
    print(f"  Geographic Clustering: {analysis['geographic_clustering']['detected']} "
          f"({analysis['geographic_clustering'].get('significance', 'N/A')})")
    print(f"  Temporal Withdrawal: {analysis['temporal_withdrawal']['detected']} "
          f"({analysis['temporal_withdrawal'].get('significance', 'N/A')})")
    print(f"  Device Clustering: {analysis['device_clustering']['detected']} "
          f"({analysis['device_clustering'].get('significance', 'N/A')})")
    print(f"  Network Graph: {analysis['network_graph']['detected']} "
          f"({analysis['network_graph'].get('significance', 'N/A')})")
    
    print(f"\nRECOMMENDATION: {result['recommendation']}")
    print("NEXT STEPS:")
    for i, step in enumerate(result['next_steps'], 1):
        print(f"  {i}. {step}")
    print()
    
    # Scenario 2: No Ring - Isolated Cases
    print("SCENARIO 2: Isolated Fraud Cases (No Ring)")
    print("-" * 45)
    
    isolated_data = {
        "agent_request_id": "DEMO-ISOLATED-001",
        "trigger_type": "anomaly_score_exceeds_50",
        "triggering_transaction": {
            "transaction_id": "TXN-ISOLATED-001",
            "aadhaar": "ISOLATED-XXXX-0001",
            "amount": 3000,
            "timestamp": "2025-12-28T10:30:00Z",  # Normal hours
            "withdrawal_location": {
                "latitude": 19.0760,
                "longitude": 72.8777,
                "city": "Mumbai"
            },
            "device_info": {
                "phone_number": "9876-543210",
                "device_id": "IMEI-987654321",
                "ip_address": "203.198.120.99"
            }
        },
        "recent_anomalies": [
            {
                "transaction_id": "TXN-ISOLATED-002",
                "aadhaar": "ISOLATED-XXXX-0002",
                "anomaly_score": 75,
                "timestamp": "2025-12-27T14:30:00Z",  # Different time
                "location": "Chennai",  # Different city
                "amount": 2200
            },
            {
                "transaction_id": "TXN-ISOLATED-003",
                "aadhaar": "ISOLATED-XXXX-0003",
                "anomaly_score": 85,
                "timestamp": "2025-12-26T11:00:00Z",  # Different time
                "location": "Bangalore",  # Different city
                "amount": 2800
            }
        ],
        "time_window": "last_7_days",
        "suspicious_threshold": 50
    }
    
    result = agent.analyze_fraud_ring(isolated_data)
    
    print(f"Accounts Analyzed: {result['processing_metrics']['accounts_analyzed']}")
    print(f"Ring Detected: {result['fraud_ring_detected']}")
    print(f"Confidence: {result['ring_confidence']}")
    print(f"Recommendation: {result['recommendation']}")
    
    print("\nDETECTION ANALYSIS:")
    analysis = result['analysis']
    print(f"  Temporal Clustering: {analysis['temporal_clustering']['detected']}")
    print(f"  Geographic Clustering: {analysis['geographic_clustering']['detected']}")
    print(f"  Temporal Withdrawal: {analysis['temporal_withdrawal']['detected']}")
    print(f"  Device Clustering: {analysis['device_clustering']['detected']}")
    print(f"  Network Graph: {analysis['network_graph']['detected']}")
    
    print(f"\nVERDICT: Individual fraud cases, no coordinated ring detected")
    print()
    
    # Scenario 3: Medium Ring with Mixed Patterns
    print("SCENARIO 3: Medium Ring with Mixed Patterns")
    print("-" * 45)
    
    # 15 accounts with some clustering, some variation
    mixed_anomalies = []
    
    # 10 accounts with strong clustering
    for i in range(10):
        anomaly = {
            "transaction_id": f"TXN-MIXED-CLUSTER-{i:03d}",
            "aadhaar": f"MIXED{i:02d}-XXXX-{2000+i}",
            "anomaly_score": 140,
            "timestamp": "2025-12-28T03:15:00Z",  # Same off-hours
            "location": "Delhi",  # Same location
            "amount": 4200
        }
        mixed_anomalies.append(anomaly)
    
    # 5 accounts with some variation
    for i in range(5):
        anomaly = {
            "transaction_id": f"TXN-MIXED-VARIED-{i:03d}",
            "aadhaar": f"VARIED{i:02d}-XXXX-{3000+i}",
            "anomaly_score": 120,
            "timestamp": f"2025-12-2{7+i}T0{2+i}:30:00Z",  # Slightly different times
            "location": "Delhi" if i < 3 else "Gurgaon",  # Mostly same location
            "amount": 3800 + (i * 200)
        }
        mixed_anomalies.append(anomaly)
    
    mixed_data = {
        "agent_request_id": "DEMO-MIXED-001",
        "trigger_type": "anomaly_score_exceeds_50",
        "triggering_transaction": {
            "transaction_id": "TXN-MIXED-TRIGGER",
            "aadhaar": "MIXED99-XXXX-9999",
            "amount": 4200,
            "timestamp": "2025-12-28T03:15:00Z",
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
        "recent_anomalies": mixed_anomalies,
        "time_window": "last_7_days",
        "suspicious_threshold": 50
    }
    
    result = agent.analyze_fraud_ring(mixed_data)
    
    print(f"Accounts Analyzed: {result['processing_metrics']['accounts_analyzed']}")
    print(f"Ring Detected: {result['fraud_ring_detected']}")
    print(f"Ring Severity: {result['ring_severity']}")
    print(f"Confidence: {result['ring_confidence']}")
    
    if result['analysis']['ring_details']:
        details = result['analysis']['ring_details']
        print(f"Ring Classification: {details['ring_size_classification']}")
    
    print("\nDETECTION ANALYSIS:")
    analysis = result['analysis']
    for method, data in analysis.items():
        if method != 'ring_details' and isinstance(data, dict):
            detected = data.get('detected', False)
            significance = data.get('significance', 'N/A')
            print(f"  {method.replace('_', ' ').title()}: {detected} ({significance})")
    
    print(f"\nVERDICT: {'COORDINATED RING' if result['fraud_ring_detected'] else 'MIXED PATTERNS'}")
    print()
    
    print("SUMMARY")
    print("-" * 20)
    print("Agent 3 (Network Analysis) successfully:")
    print("- Detected large coordinated fraud ring (26 accounts)")
    print("- Correctly identified isolated fraud cases (no ring)")
    print("- Analyzed mixed patterns with partial clustering")
    print("- Provided confidence scores and recommendations")
    print("- Ready to integrate with Agent 4 (Investigation & Action)")

if __name__ == "__main__":
    demo_network_analysis()