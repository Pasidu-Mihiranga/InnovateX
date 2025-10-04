import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from typing import List, Dict, Any

class ChartComponent:
    """Component for rendering charts"""
    
    @staticmethod
    def create_bar_chart(data: pd.DataFrame, x: str, y: str, title: str):
        """Create bar chart"""
        fig = px.bar(data, x=x, y=y, title=title)
        return fig
    
    @staticmethod
    def create_line_chart(data: pd.DataFrame, x: str, y: str, color: str, title: str):
        """Create line chart"""
        fig = px.line(data, x=x, y=y, color=color, title=title)
        return fig
    
    @staticmethod
    def create_pie_chart(data: pd.DataFrame, values: str, names: str, title: str):
        """Create pie chart"""
        fig = px.pie(data, values=values, names=names, title=title)
        return fig
    
    @staticmethod
    def create_gauge_chart(value: float, max_value: float, title: str):
        """Create gauge chart"""
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=value,
            title={'text': title},
            gauge={'axis': {'range': [None, max_value]},
                   'bar': {'color': "darkblue"},
                   'steps': [
                       {'range': [0, max_value*0.5], 'color': "lightgreen"},
                       {'range': [max_value*0.5, max_value*0.8], 'color': "yellow"},
                       {'range': [max_value*0.8, max_value], 'color': "red"}
                   ]}
        ))
        return fig
    
    @staticmethod
    def create_heatmap(data: pd.DataFrame, x: str, y: str, z: str, title: str):
        """Create heatmap"""
        pivot_data = data.pivot_table(values=z, index=y, columns=x)
        fig = px.imshow(pivot_data, title=title, aspect="auto")
        return fig