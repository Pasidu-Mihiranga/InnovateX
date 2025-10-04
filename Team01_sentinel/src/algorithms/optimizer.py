# @algorithm Staffing and Station Optimizer | Optimize checkout station allocation and staffing

from typing import Dict, Any, List, Optional
from src.utils.logger import setup_logger
from src.config.settings import TARGET_CUSTOMERS_PER_STATION, SELF_CHECKOUT_STATIONS

logger = setup_logger(__name__)

class StaffingOptimizer:
    """Optimize staffing and station allocation"""
    
    def __init__(self):
        self.active_stations = set(['SCC1', 'RC1'])  # Initial state
        self.target_ratio = TARGET_CUSTOMERS_PER_STATION
    
    def analyze_staffing_needs(self, queue_events: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Analyze and recommend staffing needs
        
        Logic:
        - Calculate total customers waiting
        - Determine if additional staff needed
        - Recommend staff type (Cashier)
        """
        
        recommendations = []
        
        if not queue_events:
            return recommendations
        
        # Get latest queue state per station
        station_queues = {}
        for event in queue_events:
            station_id = event['station_id']
            if station_id not in station_queues or event['timestamp'] > station_queues[station_id]['timestamp']:
                station_queues[station_id] = event
        
        # Calculate total customers
        total_customers = sum(e['customer_count'] for e in station_queues.values())
        active_station_count = len([s for s in station_queues if station_queues[s]['customer_count'] > 0])
        
        # Check if we need more staff
        if active_station_count > 0:
            avg_customers_per_station = total_customers / active_station_count
            
            if avg_customers_per_station > self.target_ratio:
                # Find station with longest queue
                max_queue_station = max(station_queues.values(), key=lambda x: x['customer_count'])
                
                recommendations.append({
                    'event_name': 'Staffing Needs',
                    'station_id': max_queue_station['station_id'],
                    'Staff_type': 'Cashier',
                    'timestamp': max_queue_station['timestamp']
                })
        
        return recommendations
    
    def recommend_station_action(self, queue_events: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Recommend opening or closing checkout stations
        
        Logic:
        - If customers/station > target, recommend opening station
        - If customers/station < target/2, recommend closing station
        """
        
        recommendations = []
        
        if not queue_events:
            return recommendations
        
        # Get latest queue state
        station_queues = {}
        for event in queue_events:
            station_id = event['station_id']
            if station_id not in station_queues or event['timestamp'] > station_queues[station_id]['timestamp']:
                station_queues[station_id] = event
        
        # Calculate metrics
        total_customers = sum(e['customer_count'] for e in station_queues.values())
        active_stations = len([s for s in station_queues if station_queues[s]['customer_count'] > 0])
        
        if active_stations == 0:
            return recommendations
        
        avg_customers_per_station = total_customers / active_stations
        
        # Recommend opening a station
        if avg_customers_per_station > self.target_ratio:
            # Find an inactive station to open
            inactive_stations = [s for s in SELF_CHECKOUT_STATIONS if s not in self.active_stations]
            
            if inactive_stations:
                station_to_open = inactive_stations[0]
                latest_event = max(station_queues.values(), key=lambda x: x['timestamp'])
                
                recommendations.append({
                    'event_name': 'Checkout Station Action',
                    'station_id': station_to_open,
                    'Action': 'Open',
                    'timestamp': latest_event['timestamp']
                })
                
                self.active_stations.add(station_to_open)
                logger.info(f"Recommending to open station {station_to_open}")
        
        # Recommend closing a station
        elif avg_customers_per_station < self.target_ratio / 2 and active_stations > 2:
            # Find station with least customers
            least_busy = min(
                [e for e in station_queues.values() if e['station_id'] in SELF_CHECKOUT_STATIONS],
                key=lambda x: x['customer_count'],
                default=None
            )
            
            if least_busy and least_busy['customer_count'] == 0:
                recommendations.append({
                    'event_name': 'Checkout Station Action',
                    'station_id': least_busy['station_id'],
                    'Action': 'Close',
                    'timestamp': least_busy['timestamp']
                })
                
                self.active_stations.discard(least_busy['station_id'])
                logger.info(f"Recommending to close station {least_busy['station_id']}")
        
        return recommendations
    
    def get_station_status(self) -> Dict[str, str]:
        """Get current status of all stations"""
        status = {}
        for station in SELF_CHECKOUT_STATIONS + ['RC1']:
            status[station] = 'Active' if station in self.active_stations else 'Inactive'
        return status
    
    def calculate_efficiency_metrics(self, queue_events: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate operational efficiency metrics"""
        if not queue_events:
            return {}
        
        total_customers = sum(e['customer_count'] for e in queue_events)
        total_wait_time = sum(e['average_dwell_time'] for e in queue_events)
        
        return {
            'total_customers': total_customers,
            'average_wait_time': total_wait_time / len(queue_events) if queue_events else 0,
            'active_stations': len(self.active_stations),
            'efficiency_score': total_customers / len(self.active_stations) if self.active_stations else 0
        }