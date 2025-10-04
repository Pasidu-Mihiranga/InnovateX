import streamlit as st

class MetricComponent:
    """Component for displaying metrics"""
    
    @staticmethod
    def render_metric_card(label: str, value: str, delta: str = None, delta_color: str = "normal"):
        """Render metric card"""
        st.metric(label=label, value=value, delta=delta, delta_color=delta_color)
    
    @staticmethod
    def render_kpi_row(metrics: list):
        """Render row of KPIs"""
        cols = st.columns(len(metrics))
        
        for col, metric in zip(cols, metrics):
            with col:
                st.metric(
                    label=metric.get('label'),
                    value=metric.get('value'),
                    delta=metric.get('delta'),
                    delta_color=metric.get('delta_color', 'normal')
                )
    
    @staticmethod
    def render_status_indicator(status: str, label: str):
        """Render status indicator"""
        colors = {
            'active': '🟢',
            'warning': '🟡',
            'error': '🔴',
            'inactive': '⚫'
        }
        
        indicator = colors.get(status.lower(), '⚪')
        st.markdown(f"{indicator} **{label}**: {status}")