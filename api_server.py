from flask import Flask, request, jsonify
from agent_2_anomaly_detection import AnomalyDetectionAgent
import json
import logging
from datetime import datetime

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

# Initialize the agent
anomaly_agent = AnomalyDetectionAgent()

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "agent_id": anomaly_agent.agent_id,
        "version": anomaly_agent.model_version,
        "timestamp": datetime.now().isoformat()
    })

@app.route('/analyze', methods=['POST'])
def analyze_transaction():
    """
    Main endpoint to analyze transaction for anomalies
    
    Expected input format:
    {
        "transaction_id": "TXN-2025-001247",
        "aadhaar": "12345-XXXX-6789",
        "beneficiary_name": "Raju Kumar",
        "program_id": "NREGA-2024",
        "transaction_details": {...},
        "beneficiary_profile": {...},
        "historical_data": {...}
    }
    """
    try:
        # Validate request
        if not request.is_json:
            return jsonify({"error": "Request must be JSON"}), 400
        
        transaction_data = request.get_json()
        
        # Validate required fields
        required_fields = ['transaction_id', 'aadhaar', 'transaction_details', 
                          'beneficiary_profile', 'historical_data']
        
        for field in required_fields:
            if field not in transaction_data:
                return jsonify({"error": f"Missing required field: {field}"}), 400
        
        # Log incoming request
        logging.info(f"Analyzing transaction: {transaction_data['transaction_id']}")
        
        # Analyze transaction
        result = anomaly_agent.analyze_transaction(transaction_data)
        
        # Log result
        logging.info(f"Analysis complete - Score: {result['anomaly_score']}, "
                    f"Recommendation: {result['recommendation']}")
        
        return jsonify(result)
        
    except Exception as e:
        logging.error(f"Error analyzing transaction: {str(e)}")
        return jsonify({
            "error": "Internal server error",
            "message": str(e)
        }), 500

@app.route('/batch-analyze', methods=['POST'])
def batch_analyze():
    """
    Batch analysis endpoint for multiple transactions
    
    Expected input format:
    {
        "transactions": [
            {...transaction_data...},
            {...transaction_data...}
        ]
    }
    """
    try:
        if not request.is_json:
            return jsonify({"error": "Request must be JSON"}), 400
        
        data = request.get_json()
        
        if 'transactions' not in data:
            return jsonify({"error": "Missing 'transactions' field"}), 400
        
        transactions = data['transactions']
        results = []
        
        for i, transaction_data in enumerate(transactions):
            try:
                result = anomaly_agent.analyze_transaction(transaction_data)
                results.append(result)
            except Exception as e:
                logging.error(f"Error analyzing transaction {i}: {str(e)}")
                results.append({
                    "error": f"Failed to analyze transaction {i}",
                    "message": str(e)
                })
        
        return jsonify({
            "batch_id": f"BATCH-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
            "total_transactions": len(transactions),
            "results": results
        })
        
    except Exception as e:
        logging.error(f"Error in batch analysis: {str(e)}")
        return jsonify({
            "error": "Internal server error",
            "message": str(e)
        }), 500

@app.route('/stats', methods=['GET'])
def get_stats():
    """Get agent statistics and configuration"""
    return jsonify({
        "agent_id": anomaly_agent.agent_id,
        "model_version": anomaly_agent.model_version,
        "anomaly_threshold": anomaly_agent.anomaly_threshold,
        "critical_threshold": anomaly_agent.critical_threshold,
        "detection_layers": [
            "Amount Anomaly Detection",
            "Geographic Anomaly Detection", 
            "Temporal Anomaly Detection",
            "Behavioral Anomaly Detection (ML)",
            "Statistical Anomaly Detection"
        ],
        "scoring_system": {
            "max_points_amount": 60,
            "max_points_geographic": 50,
            "max_points_temporal": 40,
            "max_points_behavioral": 30,
            "total_max_points": 180,
            "thresholds": {
                "normal": "< 50",
                "suspicious": "50-100",
                "risky": "100-150", 
                "fraud": "> 150"
            }
        }
    })

@app.route('/test', methods=['GET'])
def run_test():
    """Run a quick test with sample data"""
    sample_data = {
        "transaction_id": "TXN-TEST-001",
        "aadhaar": "12345-XXXX-6789",
        "beneficiary_name": "Test User",
        "program_id": "NREGA-2024",
        "transaction_details": {
            "amount": 500,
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
                {"date": "2025-12-25", "amount": 450, "location": "Patna", "time": "14:30"}
            ]
        }
    }
    
    result = anomaly_agent.analyze_transaction(sample_data)
    return jsonify({
        "test_status": "success",
        "sample_input": sample_data,
        "analysis_result": result
    })

if __name__ == '__main__':
    import os
    port = int(os.environ.get('PORT', 5000))
    
    print("Starting Anomaly Detection Agent API Server...")
    print(f"Agent ID: {anomaly_agent.agent_id}")
    print(f"Version: {anomaly_agent.model_version}")
    print("Available endpoints:")
    print("  GET  /health - Health check")
    print("  POST /analyze - Analyze single transaction")
    print("  POST /batch-analyze - Analyze multiple transactions")
    print("  GET  /stats - Get agent statistics")
    print("  GET  /test - Run test with sample data")
    print(f"\nStarting server on port {port}")
    
    app.run(debug=False, host='0.0.0.0', port=port)