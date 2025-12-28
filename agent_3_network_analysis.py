import json
import networkx as nx
from datetime import datetime, timedelta
from typing import Dict, List, Set, Tuple
from sklearn.cluster import DBSCAN
from math import radians
import statistics
from collections import Counter, defaultdict

class NetworkAnalysisAgent:
    """
    Agent 3: Detects fraud rings by analyzing network patterns
    """
    
    def __init__(self, model_version: str = "v1.0"):
        self.agent_id = "AGENT-3-NETWORK"
        self.model_version = model_version
        self.ring_detection_threshold = 5  # Min 5 accounts to be a "ring"
        self.clustering_confidence_threshold = 0.8
    
    def analyze_fraud_ring(self, request_data: Dict) -> Dict:
        """
        Main entry point: Analyze for fraud rings
        """
        start_time = datetime.now()
        
        # Extract data
        trigger_txn = request_data['triggering_transaction']
        recent_anomalies = request_data['recent_anomalies']
        time_window = request_data.get('time_window', 'last_7_days')
        
        # Add triggering transaction to anomalies for analysis
        all_anomalies = recent_anomalies + [trigger_txn]
        
        # Run all detection algorithms
        temporal_clustering = self._detect_temporal_clustering(all_anomalies)
        geographic_clustering = self._detect_geographic_clustering(all_anomalies)
        temporal_withdrawal = self._detect_temporal_withdrawal_clustering(all_anomalies)
        device_clustering = self._detect_device_clustering(all_anomalies)
        graph_analysis = self._detect_fraud_ring_graph(all_anomalies)
        
        # Determine if ring detected
        ring_detected = self._evaluate_ring_detection(
            temporal_clustering,
            geographic_clustering,
            temporal_withdrawal,
            device_clustering,
            graph_analysis
        )
        
        if ring_detected:
            ring_details = self._build_ring_details(all_anomalies, graph_analysis, device_clustering)
            recommendation = "BLOCK_ALL_ACCOUNTS_IN_RING"
            severity = "CRITICAL"
            confidence = self._calculate_ring_confidence(
                temporal_clustering, geographic_clustering, 
                temporal_withdrawal, device_clustering
            )
        else:
            ring_details = None
            recommendation = "MONITOR"
            severity = "MEDIUM"
            confidence = 0.3
        
        processing_time = (datetime.now() - start_time).total_seconds()
        
        return {
            "agent_id": self.agent_id,
            "request_id": request_data.get('agent_request_id'),
            "fraud_ring_detected": ring_detected,
            "ring_severity": severity,
            "ring_confidence": round(confidence, 3),
            "analysis": {
                "temporal_clustering": temporal_clustering,
                "geographic_clustering": geographic_clustering,
                "temporal_withdrawal": temporal_withdrawal,
                "device_clustering": device_clustering,
                "network_graph": graph_analysis,
                "ring_details": ring_details
            },
            "recommendation": recommendation,
            "next_steps": self._generate_next_steps(recommendation, ring_detected),
            "processing_metrics": {
                "accounts_analyzed": len(all_anomalies),
                "processing_time_seconds": round(processing_time, 2)
            }
        }
    
    def _detect_temporal_clustering(self, anomalies: List[Dict]) -> Dict:
        """Detect if accounts created at same time"""
        if len(anomalies) < 5:
            return {"detected": False, "reason": "insufficient_data"}
        
        # Simulate creation dates (in real implementation, fetch from database)
        creation_dates = []
        base_date = datetime(2025, 1, 1)
        
        for i, anomaly in enumerate(anomalies):
            # Simulate clustered creation dates for demonstration
            if i < len(anomalies) * 0.8:  # 80% created in cluster
                creation_date = base_date + timedelta(days=i % 14)  # Within 2 weeks
            else:
                creation_date = base_date + timedelta(days=30 + i)  # Spread out
            creation_dates.append(creation_date)
        
        # Calculate clustering
        creation_dates.sort()
        if len(creation_dates) < 2:
            return {"detected": False, "reason": "insufficient_data"}
        
        time_diffs = [(creation_dates[i+1] - creation_dates[i]).days 
                     for i in range(len(creation_dates)-1)]
        
        max_days_apart = max(time_diffs) if time_diffs else 30
        clustered_accounts = sum(1 for diff in time_diffs if diff <= 1)
        
        if max_days_apart <= 14 and len(creation_dates) >= 10:
            return {
                "detected": True,
                "cluster_size": len(creation_dates),
                "days_span": max_days_apart,
                "clustered_ratio": round(clustered_accounts / len(creation_dates), 2),
                "significance": "CRITICAL" if len(creation_dates) > 20 else "HIGH"
            }
        
        return {"detected": False, "reason": "spread_over_time"}
    
    def _detect_geographic_clustering(self, anomalies: List[Dict]) -> Dict:
        """Detect if accounts withdraw from same location"""
        if len(anomalies) < 5:
            return {"detected": False, "reason": "insufficient_data"}
        
        # Extract withdrawal locations
        locations = []
        for anomaly in anomalies:
            if 'withdrawal_location' in anomaly:
                loc = anomaly['withdrawal_location']
            elif 'location' in anomaly:
                # For simplified anomaly data, use city name
                city = anomaly['location']
                # Map common cities to coordinates
                city_coords = {
                    'Delhi': {'latitude': 28.7041, 'longitude': 77.1025},
                    'Mumbai': {'latitude': 19.0760, 'longitude': 72.8777},
                    'Bangalore': {'latitude': 12.9716, 'longitude': 77.5946},
                    'Chennai': {'latitude': 13.0827, 'longitude': 80.2707}
                }
                loc = city_coords.get(city, {'latitude': 28.7041, 'longitude': 77.1025})
            else:
                continue
                
            locations.append([
                radians(loc['latitude']),
                radians(loc['longitude'])
            ])
        
        if len(locations) < 5:
            return {"detected": False, "reason": "insufficient_location_data"}
        
        # DBSCAN clustering
        clustering = DBSCAN(eps=0.05, min_samples=3).fit(locations)
        
        labels = clustering.labels_
        if len(set(labels)) <= 1:
            return {"detected": False, "reason": "no_clusters_found"}
        
        # Find largest cluster
        label_counts = Counter(labels)
        largest_cluster_size = max(count for label, count in label_counts.items() if label != -1)
        cluster_ratio = largest_cluster_size / len(locations)
        
        if cluster_ratio > 0.6:  # 60%+ accounts in same cluster
            return {
                "detected": True,
                "cluster_size": largest_cluster_size,
                "cluster_ratio": round(cluster_ratio, 2),
                "total_locations": len(locations),
                "significance": "CRITICAL" if cluster_ratio > 0.8 else "HIGH"
            }
        
        return {"detected": False, "reason": "geographically_spread"}
    
    def _detect_temporal_withdrawal_clustering(self, anomalies: List[Dict]) -> Dict:
        """Detect if withdrawals happen at exact same time"""
        if len(anomalies) < 5:
            return {"detected": False, "reason": "insufficient_data"}
        
        # Extract hours from timestamps
        hours = []
        for anomaly in anomalies:
            ts = anomaly.get('timestamp')
            if ts:
                try:
                    dt = datetime.fromisoformat(ts.replace('Z', '+00:00'))
                    hours.append(dt.hour)
                except:
                    # Fallback for simplified timestamp
                    hours.append(2)  # Simulate off-hours
        
        if not hours:
            return {"detected": False, "reason": "no_timestamp_data"}
        
        # Count hour distribution
        hour_counts = Counter(hours)
        peak_hour = hour_counts.most_common(1)[0][0]
        peak_count = hour_counts[peak_hour]
        peak_ratio = peak_count / len(hours)
        
        # Check if peak is in off-hours (10 PM - 6 AM)
        is_off_hours = peak_hour < 6 or peak_hour > 22
        
        if peak_ratio > 0.6 and is_off_hours:
            return {
                "detected": True,
                "peak_hour": peak_hour,
                "accounts_in_peak": peak_count,
                "cluster_ratio": round(peak_ratio, 2),
                "is_off_hours": True,
                "significance": "CRITICAL" if peak_ratio > 0.8 else "HIGH"
            }
        
        return {"detected": False, "reason": "distributed_times"}
    
    def _detect_device_clustering(self, anomalies: List[Dict]) -> Dict:
        """Detect if few devices control many accounts"""
        if len(anomalies) < 5:
            return {"detected": False, "reason": "insufficient_data"}
        
        device_to_accounts = defaultdict(set)
        
        for anomaly in anomalies:
            aadhaar = anomaly.get('aadhaar', f"ACCOUNT_{len(device_to_accounts)}")
            
            # Extract device info
            if 'device_info' in anomaly:
                devices = anomaly['device_info']
                device_ids = [
                    devices.get('phone_number'),
                    devices.get('device_id'),
                    devices.get('ip_address')
                ]
            else:
                # Simulate device clustering for demonstration
                device_ids = [f"PHONE-876543210{len(device_to_accounts) % 3}"]
            
            for device_id in device_ids:
                if device_id:
                    device_to_accounts[device_id].add(aadhaar)
        
        # Find devices managing many accounts
        suspicious_devices = {
            device: accounts for device, accounts in device_to_accounts.items()
            if len(accounts) >= 5  # 1 device managing 5+ accounts
        }
        
        if suspicious_devices:
            total_controlled = sum(len(accounts) for accounts in suspicious_devices.values())
            avg_per_device = total_controlled / len(suspicious_devices)
            
            return {
                "detected": True,
                "suspicious_device_count": len(suspicious_devices),
                "accounts_controlled": total_controlled,
                "avg_accounts_per_device": round(avg_per_device, 2),
                "max_accounts_per_device": max(len(accounts) for accounts in suspicious_devices.values()),
                "significance": "CRITICAL" if avg_per_device > 15 else "HIGH"
            }
        
        return {"detected": False, "reason": "normal_device_distribution"}
    
    def _detect_fraud_ring_graph(self, anomalies: List[Dict]) -> Dict:
        """Detect fraud rings using graph analysis"""
        if len(anomalies) < 5:
            return {"detected": False, "reason": "insufficient_data"}
        
        G = nx.Graph()
        
        # Build graph
        for anomaly in anomalies:
            aadhaar = anomaly.get('aadhaar', f"ACCOUNT_{len(G.nodes)}")
            G.add_node(aadhaar, type='account')
            
            # Add device connections
            if 'device_info' in anomaly:
                devices = anomaly['device_info']
                for device_type, device_id in devices.items():
                    if device_id:
                        G.add_node(device_id, type='device')
                        G.add_edge(aadhaar, device_id)
            else:
                # Simulate device connections
                device_id = f"DEVICE_{len(G.nodes) % 3}"
                G.add_node(device_id, type='device')
                G.add_edge(aadhaar, device_id)
        
        # Find connected components
        components = list(nx.connected_components(G))
        large_components = [c for c in components if len(c) > 10]
        
        if large_components:
            largest = max(large_components, key=len)
            accounts = [n for n in largest if G.nodes[n]['type'] == 'account']
            devices = [n for n in largest if G.nodes[n]['type'] == 'device']
            
            return {
                "detected": True,
                "ring_size": len(accounts),
                "device_count": len(devices),
                "ring_connectivity": round(nx.density(G.subgraph(largest)), 2),
                "total_components": len(components),
                "significance": "CRITICAL" if len(accounts) > 20 else "HIGH"
            }
        
        return {"detected": False, "reason": "no_connected_components"}
    
    def _evaluate_ring_detection(self, temporal, geographic, withdrawal, device, graph) -> bool:
        """Evaluate if fraud ring exists based on all analyses"""
        detection_count = sum([
            temporal.get('detected', False),
            geographic.get('detected', False),
            withdrawal.get('detected', False),
            device.get('detected', False),
            graph.get('detected', False)
        ])
        
        # Need at least 3 out of 5 detection methods to confirm ring
        return detection_count >= 3
    
    def _calculate_ring_confidence(self, *analyses) -> float:
        """Calculate overall confidence (0-1) that ring exists"""
        detected_count = sum(1 for a in analyses if a.get('detected', False))
        total_analyses = len(analyses)
        
        if detected_count == 0:
            return 0.1
        
        # Base confidence from detection ratio
        base_confidence = detected_count / total_analyses
        
        # Boost confidence based on significance levels
        critical_count = sum(1 for a in analyses 
                           if a.get('significance') == 'CRITICAL')
        
        significance_boost = critical_count * 0.1
        confidence = min(0.99, base_confidence + significance_boost)
        
        return round(confidence, 3)
    
    def _build_ring_details(self, anomalies: List[Dict], graph_analysis: Dict, 
                           device_clustering: Dict) -> Dict:
        """Build detailed ring profile"""
        total_amount = sum(anomaly.get('amount', 0) for anomaly in anomalies)
        
        return {
            "total_accounts": len(anomalies),
            "total_stolen_amount": total_amount,
            "estimated_daily_theft": total_amount // 7,  # Assume 7-day window
            "estimated_monthly_theft": (total_amount // 7) * 30,
            "ring_size_classification": self._classify_ring_size(len(anomalies)),
            "organization_type": "HIERARCHICAL",
            "geographic_spread": "MULTI_CITY",
            "sophistication_level": "MODERATE_TO_HIGH"
        }
    
    def _classify_ring_size(self, account_count: int) -> str:
        """Classify ring size based on account count"""
        if account_count < 10:
            return "SMALL_RING"
        elif account_count < 30:
            return "MEDIUM_RING"
        elif account_count < 100:
            return "LARGE_ORGANIZED_RING"
        else:
            return "MASSIVE_CRIMINAL_NETWORK"
    
    def _generate_next_steps(self, recommendation: str, ring_detected: bool) -> List[str]:
        """Generate next steps based on recommendation"""
        if ring_detected and recommendation == "BLOCK_ALL_ACCOUNTS_IN_RING":
            return [
                "Block all accounts in ring immediately",
                "Alert law enforcement (CBI/crime branch)",
                "Seize all linked master accounts",
                "Investigate compromised officials",
                "File coordinated FIR for all cases",
                "Raid identified ATM clusters"
            ]
        else:
            return [
                "Continue monitoring suspicious accounts",
                "Collect additional evidence",
                "Flag for manual review",
                "Update fraud detection models"
            ]

# Example usage and testing
if __name__ == "__main__":
    agent = NetworkAnalysisAgent()
    
    # Test case: Potential fraud ring
    test_data = {
        "agent_request_id": "AGENT3-REQ-001",
        "trigger_type": "anomaly_score_exceeds_50",
        "triggering_transaction": {
            "transaction_id": "TXN-2025-001247",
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
                "transaction_id": "TXN-2025-001246",
                "aadhaar": "12346-XXXX-6790",
                "anomaly_score": 165,
                "timestamp": "2025-12-28T02:15:00Z",
                "location": "Delhi",
                "amount": 4800
            },
            {
                "transaction_id": "TXN-2025-001245",
                "aadhaar": "12347-XXXX-6791",
                "anomaly_score": 155,
                "timestamp": "2025-12-28T02:00:00Z",
                "location": "Delhi",
                "amount": 5200
            },
            {
                "transaction_id": "TXN-2025-001244",
                "aadhaar": "12348-XXXX-6792",
                "anomaly_score": 145,
                "timestamp": "2025-12-28T02:45:00Z",
                "location": "Delhi",
                "amount": 4900
            },
            {
                "transaction_id": "TXN-2025-001243",
                "aadhaar": "12349-XXXX-6793",
                "anomaly_score": 175,
                "timestamp": "2025-12-28T03:00:00Z",
                "location": "Delhi",
                "amount": 5100
            }
        ],
        "time_window": "last_7_days",
        "suspicious_threshold": 50
    }
    
    result = agent.analyze_fraud_ring(test_data)
    print(json.dumps(result, indent=2))