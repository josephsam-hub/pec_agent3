from flask import Flask, request, jsonify
from agent_3_network_analysis import NetworkAnalysisAgent
import json
import logging
from datetime import datetime

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

# Initialize the agent
network_agent = NetworkAnalysisAgent()

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "agent_id": network_agent.agent_id,
        "version": network_agent.model_version,
        "timestamp": datetime.now().isoformat()
    })

@app.route('/analyze-ring', methods=['POST'])
def analyze_fraud_ring():
    """
    Main endpoint to analyze for fraud rings
    
    Expected input format:
    {
        "agent_request_id": "AGENT3-REQ-001",
        "trigger_type": "anomaly_score_exceeds_50",
        "triggering_transaction": {...},
        "recent_anomalies": [...],
        "time_window": "last_7_days",
        "suspicious_threshold": 50
    }
    """
    try:
        # Validate request
        if not request.is_json:
            return jsonify({"error": "Request must be JSON"}), 400
        
        request_data = request.get_json()
        
        # Validate required fields
        required_fields = ['agent_request_id', 'triggering_transaction', 'recent_anomalies']
        
        for field in required_fields:
            if field not in request_data:
                return jsonify({"error": f"Missing required field: {field}"}), 400
        
        # Log incoming request
        logging.info(f"Analyzing fraud ring: {request_data['agent_request_id']}")
        logging.info(f"Anomalies to analyze: {len(request_data['recent_anomalies'])}")
        
        # Analyze for fraud ring
        result = network_agent.analyze_fraud_ring(request_data)
        
        # Log result
        logging.info(f"Ring analysis complete - Detected: {result['fraud_ring_detected']}, "
                    f"Confidence: {result['ring_confidence']}")
        
        return jsonify(result)
        
    except Exception as e:
        logging.error(f"Error analyzing fraud ring: {str(e)}")
        return jsonify({
            "error": "Internal server error",
            "message": str(e)
        }), 500

@app.route('/batch-analyze', methods=['POST'])
def batch_analyze_rings():
    """
    Batch analysis endpoint for multiple ring analysis requests
    
    Expected input format:
    {
        "requests": [
            {...ring_analysis_request...},
            {...ring_analysis_request...}
        ]
    }
    """
    try:
        if not request.is_json:
            return jsonify({"error": "Request must be JSON"}), 400
        
        data = request.get_json()
        
        if 'requests' not in data:
            return jsonify({"error": "Missing 'requests' field"}), 400
        
        requests = data['requests']
        results = []
        
        for i, ring_request in enumerate(requests):
            try:
                result = network_agent.analyze_fraud_ring(ring_request)
                results.append(result)
            except Exception as e:
                logging.error(f"Error analyzing ring request {i}: {str(e)}")
                results.append({
                    "error": f"Failed to analyze ring request {i}",
                    "message": str(e)
                })
        
        return jsonify({
            "batch_id": f"BATCH-RING-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
            "total_requests": len(requests),
            "results": results
        })
        
    except Exception as e:
        logging.error(f"Error in batch ring analysis: {str(e)}")
        return jsonify({
            "error": "Internal server error",
            "message": str(e)
        }), 500

@app.route('/stats', methods=['GET'])
def get_stats():
    """Get agent statistics and configuration"""
    return jsonify({
        "agent_id": network_agent.agent_id,
        "model_version": network_agent.model_version,
        "ring_detection_threshold": network_agent.ring_detection_threshold,
        "clustering_confidence_threshold": network_agent.clustering_confidence_threshold,
        "detection_algorithms": [
            "Temporal Clustering (Account Creation)",
            "Geographic Clustering (ATM Locations)",
            "Temporal Withdrawal Clustering (Time Patterns)",
            "Device Clustering (Coordinator Phones)",
            "Graph Analysis (Network Topology)"
        ],
        "ring_classifications": {
            "small": "5-20 accounts",
            "medium": "20-50 accounts", 
            "large": "50-200 accounts",
            "massive": "200+ accounts"
        },
        "detection_criteria": {
            "minimum_accounts": 5,
            "minimum_detection_methods": 3,
            "confidence_threshold": 0.8
        }
    })

@app.route('/test', methods=['GET'])
def run_test():
    """Run a quick test with sample fraud ring data"""
    sample_data = {
        "agent_request_id": "TEST-RING-001",
        "trigger_type": "anomaly_score_exceeds_50",
        "triggering_transaction": {
            "transaction_id": "TXN-TEST-RING-001",
            "aadhaar": "12345-XXXX-6789",
            "amount": 5000,
            "timestamp": "2025-12-28T02:30:00Z",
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
        "recent_anomalies": [
            {
                "transaction_id": "TXN-TEST-RING-002",
                "aadhaar": "12346-XXXX-6790",
                "anomaly_score": 165,
                "timestamp": "2025-12-28T02:15:00Z",
                "location": "Delhi",
                "amount": 4800
            },
            {
                "transaction_id": "TXN-TEST-RING-003",
                "aadhaar": "12347-XXXX-6791",
                "anomaly_score": 155,
                "timestamp": "2025-12-28T02:45:00Z",
                "location": "Delhi",
                "amount": 5200
            },
            {
                "transaction_id": "TXN-TEST-RING-004",
                "aadhaar": "12348-XXXX-6792",
                "anomaly_score": 175,
                "timestamp": "2025-12-28T03:00:00Z",
                "location": "Delhi",
                "amount": 4900
            }
        ],
        "time_window": "last_7_days",
        "suspicious_threshold": 50
    }
    
    result = network_agent.analyze_fraud_ring(sample_data)
    return jsonify({
        "test_status": "success",
        "sample_input": sample_data,
        "analysis_result": result
    })

@app.route('/integration-test', methods=['POST'])
def integration_test():
    """Test integration with Agent 2 (Anomaly Detection)"""
    try:
        # Simulate receiving data from Agent 2
        agent_2_output = request.get_json()
        
        # Convert Agent 2 output to Agent 3 input format
        if agent_2_output and agent_2_output.get('anomaly_score', 0) > 50:
            ring_request = {
                "agent_request_id": f"INTEGRATION-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
                "trigger_type": "anomaly_score_exceeds_50",
                "triggering_transaction": {
                    "transaction_id": agent_2_output.get('transaction_id'),
                    "aadhaar": agent_2_output.get('aadhaar'),
                    "amount": 5000,  # Would come from original transaction
                    "timestamp": datetime.now().isoformat(),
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
                "recent_anomalies": [
                    # Would be populated from database of recent high-score transactions
                    {
                        "transaction_id": "TXN-RECENT-001",
                        "aadhaar": "99999-XXXX-9999",
                        "anomaly_score": 160,
                        "timestamp": "2025-12-28T02:30:00Z",
                        "location": "Delhi",
                        "amount": 4800
                    }
                ],
                "time_window": "last_7_days",
                "suspicious_threshold": 50
            }
            
            result = network_agent.analyze_fraud_ring(ring_request)
            
            return jsonify({
                "integration_status": "success",
                "agent_2_input": agent_2_output,
                "agent_3_output": result,
                "next_step": "Send to Agent 4 (Investigation)" if result['fraud_ring_detected'] else "Continue monitoring"
            })
        else:
            return jsonify({
                "integration_status": "no_action",
                "reason": "Anomaly score below threshold for ring analysis"
            })
            
    except Exception as e:
        return jsonify({
            "integration_status": "error",
            "message": str(e)
        }), 500

if __name__ == '__main__':
    import os
    port = int(os.environ.get('PORT', 5001))
    
    print("Starting Network Analysis Agent API Server...")
    print(f"Agent ID: {network_agent.agent_id}")
    print(f"Version: {network_agent.model_version}")
    print("Available endpoints:")
    print("  GET  /health - Health check")
    print("  POST /analyze-ring - Analyze for fraud rings")
    print("  POST /batch-analyze - Batch ring analysis")
    print("  GET  /stats - Get agent statistics")
    print("  GET  /test - Run test with sample data")
    print("  POST /integration-test - Test integration with Agent 2")
    print(f"\nStarting server on port {port}")
    
    app.run(debug=False, host='0.0.0.0', port=port)