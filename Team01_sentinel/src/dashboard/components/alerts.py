import streamlit as st
from typing import Dict, Any, List

class AlertComponent:
    """Component for displaying alerts"""
    
    @staticmethod
    def render_alert(event: Dict[str, Any], priority: str = 'medium'):
        """Render single alert"""
        
        alert_colors = {
            'high': '#ff4b4b',
            'medium': '#ffa500',
            'low': '#4CAF50'
        }
        
        color = alert_colors.get(priority, '#808080')
        
        st.markdown(f"""
        <div style="background-color: {color}; color: white; padding: 10px; 
                    border-radius: 5px; margin: 5px 0;">
            <strong>{event.get('event_name', 'Unknown Event')}</strong><br>
            Station: {event.get('station_id', 'N/A')}<br>
            Time: {event.get('timestamp', 'N/A')}
        </div>
        """, unsafe_allow_html=True)
    
    @staticmethod
    def render_alert_list(events: List[Dict[str, Any]]):
        """Render list of alerts"""
        
        if not events:
            st.info("No alerts to display")
            return
        
        for event in events:
            priority = AlertComponent.get_priority(event)
            AlertComponent.render_alert(event, priority)
    
    @staticmethod
    def get_priority(event: Dict[str, Any]) -> str:
        """Determine alert priority"""
        
        high_priority = ['Scanner Avoidance', 'Barcode Switching', 'Weight Discrepancies']
        medium_priority = ['Long Queue Length', 'Long Wait Time', 'Inventory Discrepancy']
        
        event_name = event.get('event_name', '')
        
        if event_name in high_priority:
            return 'high'
        elif event_name in medium_priority:
            return 'medium'
        else:
            return 'low'