import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st
import numpy as np

def render_company_analysis_chart(metrics_data):
    """
    Renders a bar chart for company analysis.
    metrics_data should be a dict or a pandas DataFrame.
    Example: {"Market Position": 80, "Data Usage": 60, "Growth Rate": 75}
    """
    if isinstance(metrics_data, dict):
        data = pd.DataFrame({
            "Metric": list(metrics_data.keys()),
            "Score": list(metrics_data.values())
        })
    else:
        data = metrics_data

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(data["Metric"], data["Score"], color=['#4F46E5', '#10B981', '#F59E0B', '#EF4444', '#3B82F6'][:len(data)])
    ax.spines[['top', 'right']].set_visible(False)
    ax.set_ylim(0, 100)
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    
    st.pyplot(fig)
    return fig

def render_product_impact_chart(impact_data):
    """
    Renders a line chart for before/after comparison.
    impact_data should be a dict with 'Before' and 'After' arrays.
    """
    if isinstance(impact_data, dict) and "Before" in impact_data and "After" in impact_data:
        # Example categories: ["Efficiency", "Revenue", "Customer Insights"]
        categories = impact_data.get("Categories", [f"Metric {i+1}" for i in range(len(impact_data["Before"]))])
        data = pd.DataFrame({
            "Before": impact_data["Before"],
            "After": impact_data["After"]
        }, index=categories)
    else:
        # Fallback dummy data
        data = pd.DataFrame({
            "Before": [60, 50, 65],
            "After": [85, 80, 90]
        }, index=["Efficiency", "Revenue", "Customer Insights"])
        
    st.line_chart(data)

def render_growth_projection_chart(growth_data=None):
    """Renders a line chart for projected growth."""
    if not growth_data:
        # Dummy data
        months = np.arange(1, 7)
        growth_data = [10, 20, 35, 50, 65, 80]
        
    st.line_chart({
        "Projected Growth %": growth_data
    })

def render_dashboard_cards(score="78/100", growth="High", fit="85%"):
    col1, col2, col3 = st.columns(3)
    col1.metric("Company Score", score)
    col2.metric("Growth Potential", growth)
    col3.metric("Fit Score", fit)
