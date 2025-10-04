import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent.parent.parent))

from src.database.db_manager import DatabaseManager
from src.utils.logger import setup_logger

logger = setup_logger(__name__)

# Page configuration
st.set_page_config(
    page_title="Project Sentinel Dashboard",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 48px;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 30px;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        text-align: center;
    }
    .alert-high {
        background-color: #ff4b4b;
        color: white;
        padding: 10px;
        border-radius: 5px;
        margin: 5px 0;
    }
    .alert-medium {
        background-color: #ffa500;
        color: white;
        padding: 10px;
        border-radius: 5px;
        margin: 5px 0;
    }
    .alert-low {
        background-color: #4CAF50;
        color: white;
        padding: 10px;
        border-radius: 5px;
        margin: 5px 0;
    }
</style>
""", unsafe_allow_html=True)

class Dashboard:
    """Main Dashboard Application"""
    
    def __init__(self):
        self.db = DatabaseManager()
        
        # Initialize session state
        if 'refresh_count' not in st.session_state:
            st.session_state.refresh_count = 0
    
    def run(self):
        """Run the dashboard"""
        
        # Header
        st.markdown('<div class="main-header">🛒 Project Sentinel Dashboard</div>', unsafe_allow_html=True)
        
        # Sidebar
        self.render_sidebar()
        
        # Auto-refresh
        if st.session_state.get('auto_refresh', False):
            st.session_state.refresh_count += 1
            st.rerun()
        
        # Main content
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "📊 Overview", 
            "🚨 Alerts", 
            "👥 Queue Status", 
            "📦 Inventory", 
            "📈 Analytics"
        ])
        
        with tab1:
            self.render_overview()
        
        with tab2:
            self.render_alerts()
        
        with tab3:
            self.render_queue_status()
        
        with tab4:
            self.render_inventory()
        
        with tab5:
            self.render_analytics()
    
    def render_sidebar(self):
        """Render sidebar controls"""
        st.sidebar.title("⚙️ Controls")
        
        # Refresh button
        if st.sidebar.button("🔄 Refresh Data"):
            st.rerun()
        
        # Auto-refresh toggle
        st.session_state.auto_refresh = st.sidebar.checkbox(
            "Auto-refresh (every 5s)", 
            value=st.session_state.get('auto_refresh', False)
        )
        
        # Time range filter
        st.sidebar.subheader("Time Range")
        time_range = st.sidebar.selectbox(
            "Select Range",
            ["Last 5 minutes", "Last 15 minutes", "Last 30 minutes", "Last hour", "All time"]
        )
        st.session_state.time_range = time_range
        
        # Station filter
        st.sidebar.subheader("Stations")
        all_stations = st.sidebar.checkbox("All Stations", value=True)
        
        # Import settings for station configuration
        from src.config.settings import ALL_STATIONS

        if not all_stations:
            st.session_state.selected_stations = st.sidebar.multiselect(
                "Select Stations",
                ALL_STATIONS,
                default=[ALL_STATIONS[0], ALL_STATIONS[-1]] if ALL_STATIONS else []
            )
        else:
            st.session_state.selected_stations = ALL_STATIONS
        
        # System info
        st.sidebar.markdown("---")
        st.sidebar.subheader("System Info")
        st.sidebar.info(f"Last Update: {datetime.now().strftime('%H:%M:%S')}")
        st.sidebar.info(f"Refresh Count: {st.session_state.refresh_count}")
    
    def render_overview(self):
        """Render overview dashboard"""
        st.subheader("System Overview")
        
        # Key Metrics
        col1, col2, col3, col4 = st.columns(4)
        
        # Get recent data
        recent_pos = self.db.query_recent_events('pos_transactions', limit=100)
        recent_queue = self.db.query_recent_events('queue_events', limit=100)
        recent_events = self.db.query_recent_events('detected_events', limit=100)
        
        with col1:
            st.metric(
                label="Total Transactions",
                value=len(recent_pos),
                delta=f"+{len(recent_pos)} recent"
            )
        
        with col2:
            total_customers = sum(q.get('customer_count', 0) for q in recent_queue[-5:]) if recent_queue else 0
            st.metric(
                label="Customers in Queue",
                value=total_customers,
                delta="Across all stations"
            )
        
        with col3:
            st.metric(
                label="Active Alerts",
                value=len(recent_events),
                delta=f"{len([e for e in recent_events if 'timestamp' in e])} today"
            )
        
        with col4:
            avg_wait = sum(q.get('average_dwell_time', 0) for q in recent_queue[-10:]) / max(len(recent_queue[-10:]), 1) if recent_queue else 0
            st.metric(
                label="Avg Wait Time",
                value=f"{avg_wait:.1f}s",
                delta=f"{'High' if avg_wait > 300 else 'Normal'}"
            )
        
        st.markdown("---")
        
        # Station Status
        st.subheader("Station Status")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Station activity chart
            if recent_pos:
                df_pos = pd.DataFrame(recent_pos)
                station_counts = df_pos['station_id'].value_counts().reset_index()
                station_counts.columns = ['Station', 'Transactions']
                
                fig = px.bar(
                    station_counts,
                    x='Station',
                    y='Transactions',
                    title="Transactions by Station",
                    color='Transactions',
                    color_continuous_scale='Blues'
                )
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Queue status by station
            if recent_queue:
                # Get latest queue data per station
                df_queue = pd.DataFrame(recent_queue)
                latest_queue = df_queue.sort_values('timestamp').groupby('station_id').last().reset_index()
                
                fig = px.bar(
                    latest_queue,
                    x='station_id',
                    y='customer_count',
                    title="Current Queue Length by Station",
                    color='customer_count',
                    color_continuous_scale='Reds'
                )
                st.plotly_chart(fig, use_container_width=True)
    
    def render_alerts(self):
        """Render alerts and events"""
        st.subheader("🚨 Real-time Alerts")
        
        # Get recent detected events
        recent_events = self.db.query_recent_events('detected_events', limit=50)
        
        if not recent_events:
            st.info("No alerts detected")
            return
        
        # Filter and display alerts
        alert_types = {
            'Scanner Avoidance': 'high',
            'Barcode Switching': 'high',
            'Weight Discrepancies': 'high',
            'Unexpected Systems Crash': 'high',
            'Long Queue Length': 'medium',
            'Long Wait Time': 'medium',
            'Inventory Discrepancy': 'medium',
            'Staffing Needs': 'low',
            'Checkout Station Action': 'low'
        }
        
        # Display recent alerts
        for event in recent_events[:20]:
            import json
            event_data = json.loads(event.get('event_data', '{}'))
            event_name = event.get('event_name', 'Unknown')
            priority = alert_types.get(event_name, 'low')
            
            alert_class = f"alert-{priority}"
            
            with st.container():
                st.markdown(f'<div class="{alert_class}">', unsafe_allow_html=True)
                col1, col2, col3 = st.columns([3, 2, 1])
                
                with col1:
                    st.write(f"**{event_name}**")
                
                with col2:
                    st.write(f"Station: {event_data.get('station_id', 'N/A')}")
                
                with col3:
                    timestamp = event.get('timestamp', '')
                    st.write(f"{timestamp.split('T')[1][:8] if 'T' in timestamp else timestamp}")
                
                # Additional details
                if event_name == 'Scanner Avoidance':
                    st.write(f"Customer: {event_data.get('customer_id')}, Product: {event_data.get('product_sku')}")
                elif event_name == 'Barcode Switching':
                    st.write(f"Actual: {event_data.get('actual_sku')}, Scanned: {event_data.get('scanned_sku')}")
                elif event_name == 'Weight Discrepancies':
                    st.write(f"Expected: {event_data.get('expected_weight')}g, Actual: {event_data.get('actual_weight')}g")
                
                st.markdown('</div>', unsafe_allow_html=True)
    
    def render_queue_status(self):
        """Render queue monitoring"""
        st.subheader("👥 Queue Monitoring")
        
        recent_queue = self.db.query_recent_events('queue_events', limit=200)
        
        if not recent_queue:
            st.warning("No queue data available")
            return
        
        df_queue = pd.DataFrame(recent_queue)
        df_queue['timestamp'] = pd.to_datetime(df_queue['timestamp'])
        
        # Time series of queue length
        st.subheader("Queue Length Over Time")
        
        fig = px.line(
            df_queue,
            x='timestamp',
            y='customer_count',
            color='station_id',
            title="Customer Count by Station",
            labels={'customer_count': 'Customers', 'timestamp': 'Time'}
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Wait time analysis
        st.subheader("Average Dwell Time")
        
        fig = px.line(
            df_queue,
            x='timestamp',
            y='average_dwell_time',
            color='station_id',
            title="Average Wait Time by Station",
            labels={'average_dwell_time': 'Wait Time (s)', 'timestamp': 'Time'}
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Current status table
        st.subheader("Current Queue Status")
        
        latest_queue = df_queue.sort_values('timestamp').groupby('station_id').last().reset_index()
        latest_queue = latest_queue[['station_id', 'customer_count', 'average_dwell_time']]
        latest_queue.columns = ['Station', 'Customers Waiting', 'Avg Wait Time (s)']
        
        st.dataframe(latest_queue, use_container_width=True)
    
    def render_inventory(self):
        """Render inventory status"""
        st.subheader("📦 Inventory Management")
        
        # Placeholder for inventory visualization
        st.info("Inventory tracking: Connect to inventory_snapshots data")
        
        # Show recent inventory discrepancies
        recent_events = self.db.query_recent_events('detected_events', limit=100)
        
        import json
        inventory_events = [
            e for e in recent_events 
            if e.get('event_name') == 'Inventory Discrepancy'
        ]
        
        if inventory_events:
            st.subheader("Inventory Discrepancies")
            
            discrepancy_data = []
            for event in inventory_events:
                event_data = json.loads(event.get('event_data', '{}'))
                discrepancy_data.append({
                    'SKU': event_data.get('SKU'),
                    'Expected': event_data.get('Expected_Inventory'),
                    'Actual': event_data.get('Actual_Inventory'),
                    'Difference': abs(event_data.get('Expected_Inventory', 0) - event_data.get('Actual_Inventory', 0)),
                    'Timestamp': event.get('timestamp')
                })
            
            df_discrepancies = pd.DataFrame(discrepancy_data)
            st.dataframe(df_discrepancies, use_container_width=True)
        else:
            st.success("No inventory discrepancies detected")
    
    def render_analytics(self):
        """Render analytics and insights"""
        st.subheader("📈 Analytics & Insights")
        
        recent_pos = self.db.query_recent_events('pos_transactions', limit=500)
        recent_events = self.db.query_recent_events('detected_events', limit=200)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Event type distribution
            if recent_events:
                event_counts = {}
                for event in recent_events:
                    event_name = event.get('event_name', 'Unknown')
                    event_counts[event_name] = event_counts.get(event_name, 0) + 1
                
                df_events = pd.DataFrame(list(event_counts.items()), columns=['Event Type', 'Count'])
                
                fig = px.pie(
                    df_events,
                    values='Count',
                    names='Event Type',
                    title="Event Distribution"
                )
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Transaction value analysis
            if recent_pos:
                df_pos = pd.DataFrame(recent_pos)
                
                fig = px.histogram(
                    df_pos,
                    x='price',
                    nbins=30,
                    title="Transaction Value Distribution",
                    labels={'price': 'Price (Rs)', 'count': 'Frequency'}
                )
                st.plotly_chart(fig, use_container_width=True)
        
        # Hourly transaction trend
        if recent_pos:
            st.subheader("Transaction Trends")
            df_pos = pd.DataFrame(recent_pos)
            df_pos['timestamp'] = pd.to_datetime(df_pos['timestamp'])
            df_pos['hour'] = df_pos['timestamp'].dt.hour
            
            hourly_counts = df_pos.groupby('hour').size().reset_index(name='count')
            
            fig = px.bar(
                hourly_counts,
                x='hour',
                y='count',
                title="Transactions by Hour",
                labels={'hour': 'Hour of Day', 'count': 'Transaction Count'}
            )
            st.plotly_chart(fig, use_container_width=True)

def run_dashboard():
    """Main entry point for dashboard"""
    dashboard = Dashboard()
    dashboard.run()

if __name__ == "__main__":
    run_dashboard()