import json
import statistics
from datetime import datetime, timedelta
from typing import Dict, List, Tuple
from math import radians, cos, sin, asin, sqrt
from collections import Counter

class AnomalyDetectionAgent:
    """
    Agent 2: Detects behavioral anomalies in government payment transactions
    """
    
    def __init__(self, model_version: str = "v1.0"):
        self.agent_id = "AGENT-2-ANOMALY"
        self.model_version = model_version
        self.anomaly_threshold = 100
        self.critical_threshold = 150
    
    def analyze_transaction(self, transaction_data: Dict) -> Dict:
        """
        Main entry point: Analyze transaction for anomalies
        """
        start_time = datetime.now()
        
        # Extract data
        aadhaar = transaction_data['aadhaar']
        transaction = transaction_data['transaction_details']
        beneficiary_profile = transaction_data['beneficiary_profile']
        historical_data = transaction_data['historical_data']
        
        # Run all detection layers
        amount_anomaly = self._detect_amount_anomaly(
            transaction['amount'],
            historical_data
        )
        
        geographic_anomaly = self._detect_geographic_anomaly(
            transaction['withdrawal_location'],
            beneficiary_profile['home_location'],
            transaction['timestamp'],
            historical_data
        )
        
        temporal_anomaly = self._detect_temporal_anomaly(
            transaction['timestamp'],
            historical_data
        )
        
        behavioral_anomaly = self._detect_behavioral_anomaly(
            transaction,
            historical_data
        )
        
        # Calculate total score
        total_score = (
            amount_anomaly['points'] +
            geographic_anomaly['points'] +
            temporal_anomaly['points'] +
            behavioral_anomaly['points']
        )
        
        # Determine if anomaly detected
        is_anomaly = total_score > self.anomaly_threshold
        confidence = self._calculate_confidence(total_score)
        
        # Generate recommendations
        recommendation, priority = self._generate_recommendation(total_score)
        alerts = self._generate_alerts(
            amount_anomaly, geographic_anomaly, 
            temporal_anomaly, behavioral_anomaly
        )
        
        # Build response
        processing_time = (datetime.now() - start_time).total_seconds() * 1000
        
        return {
            "agent_id": self.agent_id,
            "transaction_id": transaction_data.get('transaction_id'),
            "aadhaar": aadhaar,
            "anomaly_detected": is_anomaly,
            "anomaly_score": total_score,
            "anomaly_threshold": self.anomaly_threshold,
            "confidence": confidence,
            "analysis": {
                "amount_anomaly": amount_anomaly,
                "location_anomaly": geographic_anomaly,
                "temporal_anomaly": temporal_anomaly,
                "behavioral_anomaly": behavioral_anomaly
            },
            "recommendation": recommendation,
            "action_priority": priority,
            "alerts": alerts,
            "next_steps": self._generate_next_steps(recommendation),
            "agent_confidence": confidence,
            "processing_time_ms": round(processing_time, 2)
        }
    
    def _detect_amount_anomaly(self, current_amount: float, historical_data: Dict) -> Dict:
        """Layer 1: Amount anomaly detection"""
        amounts = [t['amount'] for t in historical_data['last_30_days_transactions']]
        
        if len(amounts) < 5:
            return {"detected": False, "points": 0, "severity": "INSUFFICIENT_DATA"}
        
        mean = statistics.mean(amounts)
        stdev = statistics.stdev(amounts) if len(amounts) > 1 else 0
        
        if stdev == 0:
            z_score = 0
        else:
            z_score = (current_amount - mean) / stdev
        
        deviation_percent = ((current_amount - mean) / mean * 100) if mean != 0 else 0
        
        if abs(z_score) > 3:
            severity = "CRITICAL"
            points = 60
        elif abs(z_score) > 2.5:
            severity = "HIGH"
            points = 45
        elif abs(z_score) > 2:
            severity = "MEDIUM"
            points = 30
        elif abs(z_score) > 1.5:
            severity = "LOW"
            points = 15
        else:
            severity = "NORMAL"
            points = 0
        
        return {
            "detected": points > 0,
            "normal_amount": mean,
            "current_amount": current_amount,
            "z_score": round(z_score, 2),
            "deviation_percent": round(deviation_percent, 2),
            "severity": severity,
            "points": points
        }
    
    def _detect_geographic_anomaly(self, current_loc, home_loc, current_time, historical_data) -> Dict:
        """Layer 2: Geographic anomaly detection"""
        # Haversine distance
        lon1, lat1 = home_loc['longitude'], home_loc['latitude']
        lon2, lat2 = current_loc['longitude'], current_loc['latitude']
        
        lon1, lat1, lon2, lat2 = map(radians, [lon1, lat1, lon2, lat2])
        dlon, dlat = lon2 - lon1, lat2 - lat1
        
        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
        c = 2 * asin(sqrt(a))
        km = 6371 * c
        
        # Get last transaction time
        if historical_data['last_30_days_transactions']:
            last_txn = historical_data['last_30_days_transactions'][0]
            try:
                last_time = datetime.fromisoformat(last_txn['date'] + 'T' + last_txn['time'] + ':00')
                current_time_dt = datetime.fromisoformat(current_time.replace('Z', '').replace('+00:00', ''))
                time_gap = abs((current_time_dt - last_time).total_seconds() / 3600)
            except:
                time_gap = 24  # Default to 24 hours if parsing fails
        else:
            time_gap = 24
        
        # Check possibility
        max_speed = 900  # km/h
        max_possible_distance = max_speed * time_gap
        is_impossible = km > max_possible_distance
        
        if is_impossible:
            severity = "CRITICAL"
            points = 50
        elif km > 200 and time_gap < 3:
            severity = "HIGH"
            points = 40
        elif km > 100:
            severity = "MEDIUM"
            points = 20
        else:
            severity = "NORMAL"
            points = 0
        
        return {
            "detected": points > 0,
            "home_location": f"{home_loc['city']}, {home_loc.get('state')}",
            "current_location": f"{current_loc['city']}, {current_loc.get('state')}",
            "distance_km": round(km, 2),
            "travel_time_hours": round(time_gap, 2),
            "max_possible_distance": round(max_possible_distance, 2),
            "is_impossible": is_impossible,
            "severity": severity,
            "points": points
        }
    
    def _detect_temporal_anomaly(self, current_time: str, historical_data: Dict) -> Dict:
        """Layer 3: Temporal anomaly detection"""
        historical_transactions = historical_data['last_30_days_transactions']
        
        if not historical_transactions:
            return {"detected": False, "points": 0, "severity": "INSUFFICIENT_DATA"}
        
        # Extract hours from historical transactions
        hours = []
        for txn in historical_transactions:
            try:
                time_str = txn.get('time', '12:00')
                hour = int(time_str.split(':')[0])
                hours.append(hour)
            except:
                pass
        
        # Most common hours
        hour_counter = Counter(hours)
        typical_hours = [h for h, count in hour_counter.most_common(3)]
        
        # Current hour
        try:
            current_datetime = datetime.fromisoformat(current_time.replace('Z', '').replace('+00:00', ''))
        except:
            current_datetime = datetime.now()
        current_hour = current_datetime.hour
        
        # Check if in typical window
        in_typical = current_hour in typical_hours
        
        # Frequency check
        today = current_datetime.date()
        txn_count_today = sum(1 for t in historical_transactions 
                            if datetime.fromisoformat(t['date']).date() == today)
        avg_daily_freq = len(historical_transactions) / 30
        
        points = 0
        severity = "NORMAL"
        
        if not in_typical:
            if current_hour < 6 or current_hour > 22:  # Off-hours
                severity = "HIGH"
                points = 40
            else:
                severity = "MEDIUM"
                points = 20
        
        if txn_count_today > avg_daily_freq * 3:
            severity = "HIGH"
            points += 15
        
        return {
            "detected": points > 0,
            "typical_times": [f"{h}:00-{h+1}:00" for h in typical_hours],
            "current_time": f"{current_hour}:00",
            "in_typical_window": in_typical,
            "is_off_hours": current_hour < 6 or current_hour > 22,
            "frequency_abnormal": txn_count_today > avg_daily_freq * 3,
            "severity": severity,
            "points": points
        }
    
    def _detect_behavioral_anomaly(self, transaction: Dict, historical_data: Dict) -> Dict:
        """Layer 4 & 5: ML + Statistical anomaly detection"""
        amounts = [t['amount'] for t in historical_data['last_30_days_transactions']]
        
        if len(amounts) < 5:
            return {"detected": False, "ml_score": 0, "points": 0, "severity": "INSUFFICIENT_DATA"}
        
        mean = statistics.mean(amounts)
        stdev = statistics.stdev(amounts) if len(amounts) > 1 else 0
        
        if stdev == 0:
            z_score = 0
        else:
            z_score = (transaction['amount'] - mean) / stdev
        
        # ML-like scoring (simplified Isolation Forest concept)
        ml_score = min(75, max(0, abs(z_score) * 15))
        points = min(30, int(ml_score * 0.4))
        
        return {
            "detected": ml_score > 25,
            "ml_score": round(ml_score, 2),
            "z_score": round(z_score, 2),
            "statistical_deviation": f"{round(abs(z_score), 2)} standard deviations",
            "severity": "HIGH" if ml_score > 50 else "MEDIUM" if ml_score > 25 else "NORMAL",
            "points": points
        }
    
    def _calculate_confidence(self, total_score: float) -> float:
        """Calculate confidence level (0-1) based on score"""
        # Higher score = higher confidence it's anomaly
        confidence = min(0.99, total_score / 210)  # Max score is 210
        return round(confidence, 3)
    
    def _generate_recommendation(self, total_score: float) -> Tuple[str, str]:
        """Generate recommendation based on score"""
        if total_score > 150:
            return "BLOCK_TRANSACTION", "IMMEDIATE"
        elif total_score > 100:
            return "VERIFY_WITH_OTP", "HIGH"
        elif total_score > 50:
            return "SEND_ALERT_TO_BENEFICIARY", "MEDIUM"
        else:
            return "ALLOW_TRANSACTION", "LOW"
    
    def _generate_alerts(self, amount, geographic, temporal, behavioral) -> List[str]:
        """Generate human-readable alerts"""
        alerts = []
        
        if amount['points'] > 30:
            multiplier = round(amount['current_amount'] / amount['normal_amount'], 1)
            alerts.append(f"Amount is {multiplier}x normal withdrawal")
        
        if geographic['points'] > 30:
            if geographic['is_impossible']:
                alerts.append(f"Impossible travel detected ({geographic['distance_km']}km in {geographic['travel_time_hours']}h)")
            else:
                alerts.append(f"Unusual location ({geographic['distance_km']}km from home)")
        
        if temporal['points'] > 30:
            alerts.append(f"Time is unusual ({temporal['current_time']}, typical: {temporal['typical_times']})")
        
        if behavioral['ml_score'] > 25:
            confidence_pct = round((behavioral['ml_score'] / 75) * 100, 1)
            alerts.append(f"ML model confidence: {confidence_pct}%")
        
        return alerts
    
    def _generate_next_steps(self, recommendation: str) -> List[str]:
        """Generate next steps based on recommendation"""
        actions = {
            "BLOCK_TRANSACTION": [
                "Send SMS to beneficiary: 'Unusual activity detected. Confirm transaction?'",
                "Flag for manual investigation",
                "Block transaction pending verification",
                "Log to investigation queue"
            ],
            "VERIFY_WITH_OTP": [
                "Send OTP verification to beneficiary",
                "Allow transaction only if OTP verified",
                "Log transaction for monitoring"
            ],
            "SEND_ALERT_TO_BENEFICIARY": [
                "Send SMS to beneficiary: 'Unusual activity on account'",
                "Add to monitoring queue",
                "Allow transaction"
            ],
            "ALLOW_TRANSACTION": [
                "Process transaction normally",
                "Add to beneficiary profile for learning"
            ]
        }
        
        return actions.get(recommendation, [])

# Example usage and testing
if __name__ == "__main__":
    agent = AnomalyDetectionAgent()
    
    # Test case: Suspicious transaction
    test_data = {
        "transaction_id": "TXN-2025-001247",
        "aadhaar": "12345-XXXX-6789",
        "beneficiary_name": "Raju Kumar",
        "program_id": "NREGA-2024",
        "transaction_details": {
            "amount": 5000,
            "timestamp": "2025-12-28T14:30:00Z",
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
                {"date": "2025-12-25", "amount": 450, "location": "Patna", "time": "14:30"},
                {"date": "2025-12-24", "amount": 500, "location": "Patna", "time": "10:45"},
                {"date": "2025-12-23", "amount": 400, "location": "Patna", "time": "15:00"}
            ],
            "monthly_average_amount": 450,
            "average_frequency": "1.2 withdrawals/day",
            "typical_times": ["10:00-12:00", "14:00-16:00"],
            "typical_locations": ["Patna", "Nearby districts"]
        }
    }
    
    result = agent.analyze_transaction(test_data)
    print(json.dumps(result, indent=2))