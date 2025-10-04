# Algorithm Details

## 1. Scan Avoidance Detection

### Purpose
Detect items in RFID scan area that are not scanned at POS.

### Algorithm
Get RFID reads where location = 'IN_SCAN_AREA'
Get POS scans in same time window
Extract unique SKUs: rfid_skus, pos_skus
Calculate: unscanned = rfid_skus - pos_skus
IF len(unscanned) > 1 THEN generate alert


### Parameters
- **Time Window**: 10 seconds
- **Threshold**: 1 item

### Input
- RFID events: `{timestamp, station_id, sku, location}`
- POS events: `{timestamp, station_id, sku, customer_id}`

### Output
```json{
"event_name": "Scanner Avoidance",
"station_id": "SCC1",
"customer_id": "C001",
"product_sku": "PRD_F_01"
}

### Complexity
- Time: O(n + m) where n=RFID events, m=POS events
- Space: O(n)

---

## 2. Barcode Switching Detection

### Purpose
Detect when wrong barcode is scanned (cheaper item barcode on expensive item).

### Algorithm
Get scanned SKU, price, weight from POS
Lookup expected price, weight in catalog
Calculate:

price_diff = |expected - actual| / expected
weight_diff = |expected - actual| / expected


IF price_diff > 0.30 OR weight_diff > 0.20 THEN alert


### Parameters
- **Price Threshold**: 30%
- **Weight Threshold**: 20%

### Input
- POS event: `{sku, price, weight_g}`
- Product catalog: `{SKU, price, weight}`

### Output
```json{
"event_name": "Barcode Switching",
"station_id": "SCC1",
"customer_id": "C001",
"actual_sku": "PRD_F_08",
"scanned_sku": "PRD_F_01"
}

### Complexity
- Time: O(1)
- Space: O(1)

---

## 3. Weight Discrepancy Detection

### Purpose
Detect when scale reading doesn't match expected product weight.

### Algorithm
Get actual_weight from scale
Get expected_weight from catalog
Calculate:

absolute_diff = |expected - actual|
percentage_diff = absolute_diff / expected


IF absolute_diff > 50g AND percentage_diff > 0.15 THEN alert


### Parameters
- **Absolute Tolerance**: 50 grams
- **Percentage Tolerance**: 15%

### Input
- POS event: `{sku, weight_g}`
- Product catalog: `{SKU, weight}`

### Output
```json{
"event_name": "Weight Discrepancies",
"station_id": "SCC1",
"customer_id": "C001",
"product_sku": "PRD_F_09",
"expected_weight": 425,
"actual_weight": 680
}

### Complexity
- Time: O(1)
- Space: O(1)

---

## 4. Queue Length Analysis

### Purpose
Detect when too many customers are waiting in queue.

### Algorithm
Get customer_count from queue monitor
IF customer_count >= 5 THEN alert


### Parameters
- **Threshold**: 5 customers

### Input
- Queue event: `{station_id, customer_count}`

### Output
```json{
"event_name": "Long Queue Length",
"station_id": "SCC1",
"num_of_customers": 8
}

### Complexity
- Time: O(1)
- Space: O(1)

---

## 5. Wait Time Analysis

### Purpose
Detect excessive customer wait times.

### Algorithm
Get average_dwell_time from queue monitor
IF average_dwell_time >= 300 seconds THEN alert


### Parameters
- **Threshold**: 300 seconds (5 minutes)

### Input
- Queue event: `{station_id, average_dwell_time}`

### Output
```json{
"event_name": "Long Wait Time",
"station_id": "SCC1",
"customer_id": "C015",
"wait_time_seconds": 350
}

### Complexity
- Time: O(1)
- Space: O(1)

---

## 6. Inventory Discrepancy Detection

### Purpose
Track differences between expected and actual inventory.

### Algorithm
Initialize: expected_inventory = snapshot
For each sale: expected_inventory[sku] -= 1
On new snapshot:
FOR each SKU:
diff = |expected[sku] - actual[sku]|
IF diff >= 5 THEN alert


### Parameters
- **Threshold**: 5 units

### Input
- Inventory snapshots: `{SKU: quantity}`
- POS sales: `{sku, quantity}`

### Output
```json{
"event_name": "Inventory Discrepancy",
"SKU": "PRD_F_03",
"Expected_Inventory": 150,
"Actual_Inventory": 120
}

### Complexity
- Time: O(n) where n = number of SKUs
- Space: O(n)

---

## 7. Staffing Optimizer

### Purpose
Recommend optimal staffing levels.

### Algorithm
Calculate: total_customers = SUM(customers at all stations)
Calculate: active_stations = COUNT(stations with customers > 0)
Calculate: avg = total_customers / active_stations
IF avg > 6 THEN recommend staff


### Parameters
- **Target Ratio**: 6 customers per station

### Input
- Queue events from all stations

### Output
```json{
"event_name": "Staffing Needs",
"station_id": "SCC1",
"Staff_type": "Cashier"
}

### Complexity
- Time: O(s) where s = number of stations
- Space: O(s)

---

## 8. Station Optimizer

### Purpose
Recommend opening or closing checkout stations.

### Algorithm
Calculate: avg_customers_per_station
IF avg > 6:
Find inactive station
Recommend: Open station
IF avg < 3 AND active_stations > 2:
Find least busy station
Recommend: Close station


### Parameters
- **Target Ratio**: 6 customers/station
- **Minimum Stations**: 2

### Input
- Queue events from all stations

### Output
```json{
"event_name": "Checkout Station Action",
"station_id": "SCC2",
"Action": "Open"
}

### Complexity
- Time: O(s)
- Space: O(s)

---

## Summary Table

| Algorithm | Input | Output | Time | Space |
|-----------|-------|--------|------|-------|
| Scan Avoidance | RFID + POS | Alert | O(n+m) | O(n) |
| Barcode Switching | POS + Catalog | Alert | O(1) | O(1) |
| Weight Discrepancy | POS + Catalog | Alert | O(1) | O(1) |
| Queue Analysis | Queue Monitor | Alert | O(1) | O(1) |
| Wait Time | Queue Monitor | Alert | O(1) | O(1) |
| Inventory Check | Sales + Snapshot | Alert | O(n) | O(n) |
| Staffing | All Queues | Recommendation | O(s) | O(s) |
| Station Optimizer | All Queues | Recommendation | O(s) | O(s) |

Where: n = items, m = scans, s = stations

---

## Configuration

All thresholds can be adjusted in `src/config/settings.py`:
```pythonSCAN_AVOIDANCE_TIME_WINDOW = 10
PRICE_VARIANCE_THRESHOLD = 0.3
WEIGHT_VARIANCE_THRESHOLD = 0.2
WEIGHT_TOLERANCE_GRAMS = 50
WEIGHT_MISMATCH_PERCENTAGE = 0.15
LONG_QUEUE_THRESHOLD = 5
LONG_WAIT_TIME_THRESHOLD = 300
INVENTORY_DISCREPANCY_THRESHOLD = 5
TARGET_CUSTOMERS_PER_STATION = 6