# @algorithm Inventory Discrepancy Detection | Compare expected vs actual inventory levels

from typing import Dict, Any, List
import pandas as pd
from datetime import datetime, timedelta
from src.utils.logger import setup_logger
from src.config.settings import INVENTORY_DISCREPANCY_THRESHOLD, EVENT_COOLDOWN_SECONDS

logger = setup_logger(__name__)

class InventoryChecker:
    """Check inventory discrepancies with deduplication"""
    
    def __init__(self, threshold: int = INVENTORY_DISCREPANCY_THRESHOLD):
        self.threshold = threshold
        self.expected_inventory: Dict[str, int] = {}
        self.sales_counter: Dict[str, int] = {}
        self.last_events: Dict[str, datetime] = {}  # key: SKU
    
    def initialize_inventory(self, inventory_snapshot: Dict[str, int]):
        self.expected_inventory = inventory_snapshot.copy()
        self.sales_counter = {sku: 0 for sku in inventory_snapshot.keys()}
        logger.info(f"Initialized inventory with {len(inventory_snapshot)} SKUs")
    
    def record_sale(self, sku: str, quantity: int = 1):
        if sku in self.expected_inventory:
            self.expected_inventory[sku] -= quantity
            self.sales_counter[sku] = self.sales_counter.get(sku, 0) + quantity
    
    def check_discrepancy(self, actual_inventory: Dict[str, int], timestamp: str) -> List[Dict[str, Any]]:
        discrepancies = []
        ts = pd.Timestamp(timestamp)
        
        for sku, actual_qty in actual_inventory.items():
            expected_qty = self.expected_inventory.get(sku, 0)
            diff = abs(expected_qty - actual_qty)
            
            key = f"{sku}"
            if diff >= self.threshold:
                # Deduplication
                if key in self.last_events and (ts - self.last_events[key]).total_seconds() < EVENT_COOLDOWN_SECONDS:
                    continue
                self.last_events[key] = ts
                
                discrepancies.append({
                    'event_name': 'Inventory Discrepancy',
                    'SKU': sku,
                    'Expected_Inventory': expected_qty,
                    'Actual_Inventory': actual_qty,
                    'timestamp': str(ts)
                })
                
                logger.warning(f"Inventory discrepancy for {sku}: expected {expected_qty}, actual {actual_qty}")
        
        return discrepancies
    
    def update_from_new_snapshot(self, new_inventory: Dict[str, int]):
        self.expected_inventory = new_inventory.copy()
        logger.info("Inventory updated from new snapshot")
    
    def get_shrinkage_report(self) -> Dict[str, Any]:
        total_discrepancies = 0
        problematic_skus = []
        for sku, expected in self.expected_inventory.items():
            sales = self.sales_counter.get(sku, 0)
            if sales > 0 and expected < 0:
                total_discrepancies += abs(expected)
                problematic_skus.append(sku)
        return {
            'total_discrepancies': total_discrepancies,
            'affected_skus': len(problematic_skus),
            'problematic_skus': problematic_skus
        }
