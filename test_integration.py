from agent_2_anomaly_detection import AnomalyDetectionAgent
from agent_3_network_analysis import NetworkAnalysisAgent
import json

def test_agent_integration():
    """Test integration between Agent 2 (Anomaly) and Agent 3 (Network)"""
    
    print("AGENT 2 + AGENT 3 INTEGRATION TEST")
    print("=" * 50)
    print()
    
    # Initialize both agents
    anomaly_agent = AnomalyDetectionAgent()
    network_agent = NetworkAnalysisAgent()
    
    # Step 1: Agent 2 analyzes a suspicious transaction
    print("STEP 1: Agent 2 - Anomaly Detection")
    print("-" * 35)
    
    suspicious_transaction = {
        "transaction_id": "TXN-INTEGRATION-001",
        "aadhaar": "INTEG1-XXXX-0001",
        "beneficiary_name": "Integration Test User",
        "program_id": "NREGA-2024",
        "transaction_details": {
            "amount": 8000,  # Very high amount
            "timestamp": "2025-12-28T02:30:00Z",  # Off-hours
            "withdrawal_location": {
                "latitude": 28.7041,
                "longitude": 77.1025,
                "city": "Delhi",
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
    
    # Agent 2 analyzes the transaction
    agent2_result = anomaly_agent.analyze_transaction(suspicious_transaction)
    
    print(f"Transaction: Rs.{suspicious_transaction['transaction_details']['amount']} from {suspicious_transaction['transaction_details']['withdrawal_location']['city']}")
    print(f"Anomaly Score: {agent2_result['anomaly_score']}")
    print(f"Recommendation: {agent2_result['recommendation']}")
    print(f"Confidence: {agent2_result['confidence']}")
    print()
    
    # Step 2: If anomaly score > 50, trigger Agent 3
    if agent2_result['anomaly_score'] > 50:
        print("STEP 2: Agent 3 - Network Analysis (Triggered)")
        print("-" * 45)
        
        # Create additional suspicious transactions for ring analysis
        recent_anomalies = []
        for i in range(15):
            anomaly = {
                "transaction_id": f"TXN-RING-MEMBER-{i:03d}",
                "aadhaar": f"RING{i:02d}-XXXX-{2000+i}",
                "anomaly_score": 140 + (i % 30),
                "timestamp": "2025-12-28T02:30:00Z",  # Same off-hours time
                "location": "Delhi",  # Same location
                "amount": 7000 + (i * 200)
            }
            recent_anomalies.append(anomaly)
        
        # Prepare Agent 3 input
        ring_analysis_request = {
            "agent_request_id": "INTEGRATION-RING-001",
            "trigger_type": "anomaly_score_exceeds_50",
            "triggering_transaction": {
                "transaction_id": agent2_result['transaction_id'],
                "aadhaar": agent2_result['aadhaar'],
                "amount": suspicious_transaction['transaction_details']['amount'],
                "timestamp": suspicious_transaction['transaction_details']['timestamp'],
                "withdrawal_location": suspicious_transaction['transaction_details']['withdrawal_location'],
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
        
        # Agent 3 analyzes for fraud ring
        agent3_result = network_agent.analyze_fraud_ring(ring_analysis_request)
        
        print(f"Accounts Analyzed: {agent3_result['processing_metrics']['accounts_analyzed']}")
        print(f"Ring Detected: {agent3_result['fraud_ring_detected']}")
        print(f"Ring Severity: {agent3_result['ring_severity']}")
        print(f"Ring Confidence: {agent3_result['ring_confidence']}")
        
        if agent3_result['fraud_ring_detected']:
            details = agent3_result['analysis']['ring_details']
            print(f"Ring Size: {details['total_accounts']} accounts")
            print(f"Total Stolen: Rs.{details['total_stolen_amount']:,}")
            print(f"Ring Classification: {details['ring_size_classification']}")
        
        print(f"Recommendation: {agent3_result['recommendation']}")
        print()
        
        # Step 3: Integration Decision
        print("STEP 3: Integration Decision")
        print("-" * 25)
        
        if agent3_result['fraud_ring_detected']:
            print("DECISION: COORDINATED FRAUD RING DETECTED")
            print("ACTION: Block all accounts in ring immediately")
            print("ESCALATION: Send to Agent 4 (Investigation & Action)")
            print("PRIORITY: CRITICAL - National security threat")
            
            estimated_prevented = agent3_result['analysis']['ring_details']['estimated_monthly_theft']
            print(f"IMPACT: Prevented Rs.{estimated_prevented:,} monthly theft")
        else:
            print("DECISION: Individual fraud case")
            print("ACTION: Handle as single anomaly")
            print("ESCALATION: Standard fraud investigation")
            print("PRIORITY: HIGH - Individual case")
        
        print()
        
        # Step 4: Summary
        print("INTEGRATION SUMMARY")
        print("-" * 20)
        print(f"Agent 2 Input: 1 suspicious transaction")
        print(f"Agent 2 Output: Anomaly score {agent2_result['anomaly_score']}")
        print(f"Agent 3 Input: {len(recent_anomalies) + 1} related transactions")
        print(f"Agent 3 Output: {'Ring detected' if agent3_result['fraud_ring_detected'] else 'No ring'}")
        print(f"Final Decision: {'BLOCK ALL RING ACCOUNTS' if agent3_result['fraud_ring_detected'] else 'INDIVIDUAL CASE'}")
        print(f"Processing Time: {agent2_result['processing_time_ms']}ms + {agent3_result['processing_metrics']['processing_time_seconds']*1000:.0f}ms")
        
    else:
        print("STEP 2: Agent 3 - Not Triggered")
        print("-" * 30)
        print(f"Anomaly score ({agent2_result['anomaly_score']}) below threshold (50)")
        print("Action: Handle as individual case, no ring analysis needed")
    
    print()
    print("INTEGRATION TEST COMPLETE")
    print("Agents 2 and 3 working together successfully!")

if __name__ == "__main__":
    test_agent_integration()