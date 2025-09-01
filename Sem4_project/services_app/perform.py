from flask import Flask, render_template
import pandas as pd
import plotly.express as px
import plotly.graph_objs as go
from datetime import datetime

# Sample performance data
data = {
    "month": ["2023-01", "2023-02", "2023-03", "2023-04", "2023-05", "2023-06"],
    "completed_deliveries": [120, 135, 150, 160, 145, 155],
    "canceled_orders": [5, 8, 4, 6, 7, 3],
    "revenue": [5000, 5400, 6000, 6500, 6200, 6700],
    "average_delivery_time": [30, 28, 27, 25, 26, 24],
}


@app.route("/")
def performance_report():
    # Convert data to a DataFrame
    df = pd.DataFrame(data)
    df["month"] = pd.to_datetime(df["month"])

    # Generate charts using Plotly
    # Revenue Line Chart
    revenue_chart = px.line(
        df,
        x="month",
        y="revenue",
        title="Monthly Revenue",
        markers=True,
        labels={"month": "Month", "revenue": "Revenue ($)"},
    )
    revenue_chart.update_layout(template="plotly_dark", title_x=0.5)

    # Deliveries Bar Chart
    deliveries_chart = go.Figure()
    deliveries_chart.add_trace(
        go.Bar(
            x=df["month"],
            y=df["completed_deliveries"],
            name="Completed Deliveries",
            marker_color="blue",
        )
    )
    deliveries_chart.add_trace(
        go.Bar(
            x=df["month"],
            y=df["canceled_orders"],
            name="Canceled Orders",
            marker_color="red",
        )
    )
    deliveries_chart.update_layout(
        barmode="stack",
        title="Deliveries Overview",
        xaxis_title="Month",
        yaxis_title="Number of Deliveries",
        template="plotly_dark",
        title_x=0.5,
    )

    # Render HTML page with charts
    return render_template(
        "report.html",
        revenue_chart=revenue_chart.to_html(full_html=False),
        deliveries_chart=deliveries_chart.to_html(full_html=False),
    )
