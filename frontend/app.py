"""Dash frontend for Databricks Chatbot Application."""

import dash
from dash import dcc, html, Input, Output, State, callback_context, no_update, ALL, MATCH
import dash_bootstrap_components as dbc
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import requests
import json
import uuid
from datetime import datetime
from typing import List, Dict, Any
import logging

from config import settings


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# HTML table parsing function
def extract_chart_data_from_html(html_response: str) -> Dict:
    """Extract chart data from HTML table in bot response."""
    try:
        import re
        
        # Extract headers
        headers = re.findall(r'<th>(.*?)</th>', html_response, re.IGNORECASE)
        if not headers:
            return None
        
        # Extract table rows
        # Find all rows with td elements
        row_pattern = r'<tr>\s*(<td.*?</td>)\s*</tr>'
        row_matches = re.findall(row_pattern, html_response, re.DOTALL | re.IGNORECASE)
        
        data_rows = []
        for row_html in row_matches:
            # Extract individual cell values
            cells = re.findall(r'<td[^>]*>(.*?)</td>', row_html, re.IGNORECASE)
            if cells:
                # Clean up cell values (remove HTML tags, decode entities)
                clean_cells = []
                for cell in cells:
                    # Remove HTML tags
                    clean_cell = re.sub(r'<[^>]+>', '', cell).strip()
                    # Try to convert to number if possible
                    try:
                        if '.' in clean_cell or ',' in clean_cell:
                            clean_cell = float(clean_cell.replace(',', ''))
                        elif clean_cell.isdigit():
                            clean_cell = int(clean_cell)
                    except:
                        pass  # Keep as string
                    clean_cells.append(clean_cell)
                data_rows.append(clean_cells)
        
        if not data_rows:
            return None
        
        # Determine column types
        column_types = []
        for i in range(len(headers)):
            sample_values = [row[i] for row in data_rows if i < len(row)]
            if sample_values:
                # Check if majority are numeric
                numeric_count = sum(1 for v in sample_values if isinstance(v, (int, float)))
                if numeric_count > len(sample_values) * 0.5:  # If more than 50% are numeric
                    column_types.append("numeric")
                else:
                    column_types.append("categorical")
            else:
                column_types.append("unknown")
        
        chart_data = {
            "columns": headers,
            "data": data_rows,
            "column_types": column_types,
            "row_count": len(data_rows)
        }
        
        logger.info(f"📊 Extracted chart data: {len(data_rows)} rows, {len(headers)} columns")
        return chart_data
        
    except Exception as e:
        logger.error(f"Error extracting chart data from HTML: {e}")
        return None


# Chart generation functions
def create_bar_chart(chart_data: Dict) -> go.Figure:
    """Create a bar chart from chart data."""
    try:
        df = pd.DataFrame(chart_data["data"], columns=chart_data["columns"])
        
        # Use first column as x-axis, second numeric column as y-axis
        x_col = chart_data["columns"][0]
        y_col = None
        
        # Find first numeric column for y-axis
        for i, col_type in enumerate(chart_data.get("column_types", [])):
            if col_type == "numeric" and i > 0:  # Skip first column
                y_col = chart_data["columns"][i]
                break
        
        if not y_col and len(chart_data["columns"]) > 1:
            y_col = chart_data["columns"][1]  # Fallback to second column
        
        if not y_col:
            return go.Figure().add_annotation(text="No suitable data for bar chart", 
                                            xref="paper", yref="paper", x=0.5, y=0.5)
        
        fig = px.bar(df.head(20), x=x_col, y=y_col, 
                    title=f"{y_col} by {x_col}",
                    labels={x_col: x_col.replace('_', ' ').title(), 
                           y_col: y_col.replace('_', ' ').title()})
        
        fig.update_layout(xaxis_tickangle=-45, height=500)
        return fig
        
    except Exception as e:
        logger.error(f"Error creating bar chart: {e}")
        return go.Figure().add_annotation(text=f"Error creating chart: {str(e)}", 
                                        xref="paper", yref="paper", x=0.5, y=0.5)


def create_line_chart(chart_data: Dict) -> go.Figure:
    """Create a line chart from chart data."""
    try:
        df = pd.DataFrame(chart_data["data"], columns=chart_data["columns"])
        
        # Use first column as x-axis, second numeric column as y-axis
        x_col = chart_data["columns"][0]
        y_col = None
        
        # Find first numeric column for y-axis
        for i, col_type in enumerate(chart_data.get("column_types", [])):
            if col_type == "numeric" and i > 0:
                y_col = chart_data["columns"][i]
                break
                
        if not y_col and len(chart_data["columns"]) > 1:
            y_col = chart_data["columns"][1]
        
        if not y_col:
            return go.Figure().add_annotation(text="No suitable data for line chart", 
                                            xref="paper", yref="paper", x=0.5, y=0.5)
        
        fig = px.line(df.head(20), x=x_col, y=y_col, 
                     title=f"{y_col} over {x_col}",
                     labels={x_col: x_col.replace('_', ' ').title(), 
                            y_col: y_col.replace('_', ' ').title()})
        
        fig.update_layout(height=500)
        return fig
        
    except Exception as e:
        logger.error(f"Error creating line chart: {e}")
        return go.Figure().add_annotation(text=f"Error creating chart: {str(e)}", 
                                        xref="paper", yref="paper", x=0.5, y=0.5)


def create_pie_chart(chart_data: Dict) -> go.Figure:
    """Create a pie chart from chart data."""
    try:
        df = pd.DataFrame(chart_data["data"], columns=chart_data["columns"])
        
        # Use first column as labels, second numeric column as values
        label_col = chart_data["columns"][0]
        value_col = None
        
        # Find first numeric column
        for i, col_type in enumerate(chart_data.get("column_types", [])):
            if col_type == "numeric":
                value_col = chart_data["columns"][i]
                break
                
        if not value_col and len(chart_data["columns"]) > 1:
            value_col = chart_data["columns"][1]
        
        if not value_col:
            return go.Figure().add_annotation(text="No suitable data for pie chart", 
                                            xref="paper", yref="paper", x=0.5, y=0.5)
        
        # Group by label and sum values if needed
        grouped_df = df.groupby(label_col)[value_col].sum().reset_index()
        
        fig = px.pie(grouped_df.head(10), values=value_col, names=label_col, 
                    title=f"Distribution of {value_col} by {label_col}")
        
        fig.update_layout(height=500)
        return fig
        
    except Exception as e:
        logger.error(f"Error creating pie chart: {e}")
        return go.Figure().add_annotation(text=f"Error creating chart: {str(e)}", 
                                        xref="paper", yref="paper", x=0.5, y=0.5)


def create_stacked_bar_chart(chart_data: Dict) -> go.Figure:
    """Create a stacked bar chart from chart data."""
    try:
        df = pd.DataFrame(chart_data["data"], columns=chart_data["columns"])
        
        if len(chart_data["columns"]) < 3:
            return go.Figure().add_annotation(text="Need at least 3 columns for stacked bar chart", 
                                            xref="paper", yref="paper", x=0.5, y=0.5)
        
        x_col = chart_data["columns"][0]
        color_col = chart_data["columns"][1]
        
        # Find first numeric column for y-axis
        y_col = None
        for i, col_type in enumerate(chart_data.get("column_types", [])):
            if col_type == "numeric":
                y_col = chart_data["columns"][i]
                break
        
        if not y_col:
            y_col = chart_data["columns"][-1]  # Use last column as fallback
        
        fig = px.bar(df.head(20), x=x_col, y=y_col, color=color_col,
                    title=f"Stacked {y_col} by {x_col} and {color_col}",
                    labels={x_col: x_col.replace('_', ' ').title(), 
                           y_col: y_col.replace('_', ' ').title(),
                           color_col: color_col.replace('_', ' ').title()})
        
        fig.update_layout(xaxis_tickangle=-45, height=500)
        return fig
        
    except Exception as e:
        logger.error(f"Error creating stacked bar chart: {e}")
        return go.Figure().add_annotation(text=f"Error creating chart: {str(e)}", 
                                        xref="paper", yref="paper", x=0.5, y=0.5)


# Initialize Dash app with Bootstrap theme
app = dash.Dash(
    __name__,
    external_stylesheets=[dbc.themes.BOOTSTRAP, dbc.icons.BOOTSTRAP],
    suppress_callback_exceptions=True
)

app.title = "Databricks Chatbot"

# FastAPI backend URL
# Use relative URL if frontend and backend are on same port (unified deployment)
# Otherwise use full URL (local development with separate services)
if settings.fastapi_port == settings.dash_port:
    BACKEND_URL = ""  # Relative URL - same origin
else:
    BACKEND_URL = f"http://{settings.fastapi_host}:{settings.fastapi_port}"


# Layout components
def create_header():
    """Create the header component with Deloitte branding (now integrated into sidebar)."""
    # Header is now integrated into the sidebar, this function returns empty div
    return html.Div()


def create_main_chat_area():
    """Create simplified main chat area."""
    return html.Div([
        # Chat messages area (initially showing welcome, then chat messages)
        html.Div(
            id="chat-messages",
            style={
                "height": "calc(100vh - 140px)",
                "overflow-y": "auto",
                "background-color": "#0a0a0a"
            },
            children=[
                # Simple welcome message (centered)
                html.Div([
                    html.H2("Hi there, Start talking with your data", style={
                        "text-align": "center", 
                        "color": "#fff", 
                        "font-weight": "400"
                    })
                ], style={
                    "display": "flex",
                    "align-items": "center",
                    "justify-content": "center",
                    "height": "100%",
                    "max-width": "800px",
                    "margin": "0 auto"
                })
            ]
        ),
        
        # Chat input area - centered initially
        html.Div([
            html.Div([
                html.Div([
                    dbc.Input(
                        id="message-input",
                        placeholder="Ask me anything about your data...",
                        type="text",
                        style={
                            "background-color": "#2a2a2a",
                            "border": "1px solid #444",
                            "color": "#fff",
                            "padding": "1rem 1.5rem",
                            "padding-right": "4rem",
                            "border-radius": "2rem",
                            "font-size": "1rem",
                            "flex": "1"
                        },
                        className="message-input"
                    ),
                    dbc.Button(
                        html.I(id="send-icon", className="bi bi-arrow-return-left", style={"font-size": "1.2rem"}),
                        id="send-button",
                        style={
                            "position": "absolute",
                            "right": "0.5rem",
                            "top": "50%",
                            "transform": "translateY(-50%)",
                            "background-color": "#86bc23",
                            "border": "none",
                            "border-radius": "50%",
                            "width": "2.5rem",
                            "height": "2.5rem",
                            "display": "flex",
                            "align-items": "center",
                            "justify-content": "center",
                            "padding": "0",
                            "transition": "all 0.3s ease"
                        }
                    )
                ], style={
                    "position": "relative",
                    "display": "flex",
                    "align-items": "center"
                })
            ], id="input-container", style={
                "max-width": "800px",
                "margin": "0 auto",
                "padding": "0 2rem"
            })
        ], style={
            "position": "fixed",
            "bottom": "2rem",
            "left": "280px",
            "right": "0",
            "background-color": "transparent",
            "padding": "1rem 0"
        }, id="input-area"),
        
        # Hidden typing indicator
        html.Div(id="typing-indicator", style={"display": "none"})
        
    ], style={
        "margin-left": "280px",
        "width": "calc(100vw - 280px)",
        "height": "100vh",
        "background-color": "#0a0a0a",
        "position": "relative"
    })


def create_sidebar():
    """Create simplified sidebar with past chats only."""
    return html.Div([
        # Header
        html.Div([
            html.H5("Past Chats", style={"color": "#fff", "font-weight": "600", "margin-bottom": "1.5rem"})
        ]),
        
        # Chat history list
        html.Div(
            id="chat-history-list", 
            children=[
                html.Div(
                    "No conversations yet. Start a new chat!",
                    style={
                        "color": "#888",
                        "font-size": "0.9rem",
                        "text-align": "center",
                        "padding": "2rem 1rem"
                    }
                )
            ],
            style={
                "flex": "1",
                "overflow-y": "auto",
                "margin-bottom": "1rem"
            },
            className="sidebar-scroll"
        ),
        
        # New Chat button at bottom
        html.Div([
            dbc.Button([
                html.I(className="bi bi-plus-circle me-2"),
                "New Chat"
            ], 
            id="new-chat-button",
            style={
                "background-color": "#86bc23",
                "border-color": "#86bc23",
                "color": "#1a1a1a",
                "border-radius": "0.5rem",
                "width": "100%",
                "font-weight": "600",
                "padding": "0.75rem"
            }
            )
        ], style={"margin-top": "auto", "padding-top": "1rem"})
        
    ], style={
        "width": "280px",
        "height": "100vh",
        "background-color": "#1a1a1a",
        "padding": "1.5rem",
        "border-right": "1px solid #333",
        "display": "flex",
        "flex-direction": "column",
        "position": "fixed",
        "left": "0",
        "top": "0",
        "z-index": "1000"
    })

def create_chat_item(chat_id, title, preview, is_active=False):
    """Create a clickable chat item for the sidebar."""
    return html.Div([
        html.Div([
            html.Div(title, style={
                "color": "#fff" if is_active else "#ccc",
                "font-size": "0.9rem",
                "font-weight": "500" if is_active else "400",
                "margin-bottom": "0.25rem",
                "white-space": "nowrap",
                "overflow": "hidden",
                "text-overflow": "ellipsis"
            }),
            html.Div(preview, style={
                "color": "#888",
                "font-size": "0.75rem",
                "white-space": "nowrap",
                "overflow": "hidden",
                "text-overflow": "ellipsis"
            })
        ], style={
            "padding": "0.75rem",
            "border-radius": "0.5rem",
            "cursor": "pointer",
            "background-color": "#2a2a2a" if is_active else "transparent",
            "transition": "background-color 0.2s ease"
        })
    ], 
    id={"type": "chat-item", "index": chat_id},
    n_clicks=0,
    style={"margin-bottom": "0.5rem"},
    className="chat-item"
    )


# Main app layout
# Add custom CSS for tables
app.index_string = """<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>{%title%}</title>
        {%favicon%}
        {%css%}
        <style>
            /* Dark Theme for Deloitte Databricks Chatbot */
            body {
                background-color: #1a1a1a !important;
                color: #ffffff !important;
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            }
            
            /* Chat Interface Styling */
            .chat-container {
                background-color: #2a2a2a !important;
                border: 1px solid #86bc23 !important;
            }
            
            /* Table Styling */
            .table-container {
                max-width: 100%;
                overflow-x: auto;
                margin: 1rem 0;
                background-color: #2a2a2a;
                border-radius: 0.5rem;
                border: 1px solid #444;
            }
            .table {
                font-size: 0.85rem;
                margin-bottom: 0;
                color: #ffffff !important;
                background-color: #2a2a2a !important;
            }
            .table th {
                background-color: #86bc23 !important;
                color: #1a1a1a !important;
                border: none !important;
                padding: 0.5rem !important;
                font-weight: 600;
            }
            .table td {
                padding: 0.4rem 0.5rem !important;
                border-color: #444 !important;
                vertical-align: middle;
                background-color: #2a2a2a !important;
                color: #ffffff !important;
            }
            .table-striped tbody tr:nth-of-type(odd) td {
                background-color: #333 !important;
            }
            .table-hover tbody tr:hover td {
                background-color: rgba(134, 188, 35, 0.1) !important;
            }
            
            /* Message Styling */
            .user-message {
                background-color: #86bc23 !important;
                color: #1a1a1a !important;
            }
            .bot-message {
                background-color: #333 !important;
                color: #ffffff !important;
                border: 1px solid #444;
            }
            
            /* Button Styling */
            .btn-primary {
                background-color: #86bc23 !important;
                border-color: #86bc23 !important;
                color: #1a1a1a !important;
            }
            .btn-primary:hover {
                background-color: #76a620 !important;
                border-color: #76a620 !important;
                color: #1a1a1a !important;
            }
            .btn-outline-primary {
                color: #86bc23 !important;
                border-color: #86bc23 !important;
            }
            .btn-outline-primary:hover {
                background-color: #86bc23 !important;
                border-color: #86bc23 !important;
                color: #1a1a1a !important;
            }
            .btn-outline-success {
                color: #86bc23 !important;
                border-color: #86bc23 !important;
            }
            .btn-outline-success:hover {
                background-color: #86bc23 !important;
                border-color: #86bc23 !important;
                color: #1a1a1a !important;
            }
            .btn-outline-info {
                color: #86bc23 !important;
                border-color: #86bc23 !important;
            }
            .btn-outline-info:hover {
                background-color: #86bc23 !important;
                border-color: #86bc23 !important;
                color: #1a1a1a !important;
            }
            
            /* Input Styling */
            .form-control {
                background-color: #333 !important;
                border-color: #86bc23 !important;
                color: #ffffff !important;
            }
            .form-control:focus {
                background-color: #333 !important;
                border-color: #86bc23 !important;
                box-shadow: 0 0 0 0.2rem rgba(134, 188, 35, 0.25) !important;
                color: #ffffff !important;
            }
            .form-control::placeholder {
                color: #aaa !important;
            }
            
            /* Card/Container Styling */
            .card {
                background-color: #2a2a2a !important;
                border-color: #444 !important;
                color: #ffffff !important;
            }
            .bg-light {
                background-color: #2a2a2a !important;
            }
            
            /* Badge Styling */
            .badge {
                background-color: #86bc23 !important;
                color: #1a1a1a !important;
            }
            
            /* Alert Styling */
            .alert-info {
                background-color: rgba(134, 188, 35, 0.1) !important;
                border-color: #86bc23 !important;
                color: #86bc23 !important;
            }
            
            /* Spinner/Loading Styling */
            .spinner-border {
                color: #86bc23 !important;
            }
            
            /* Chart Container */
            .js-plotly-plot {
                background-color: #2a2a2a !important;
            }
            
            /* Scrollbar Styling */
            ::-webkit-scrollbar {
                width: 8px;
                height: 8px;
            }
            ::-webkit-scrollbar-track {
                background: #1a1a1a;
            }
            ::-webkit-scrollbar-thumb {
                background: #86bc23;
                border-radius: 4px;
            }
            ::-webkit-scrollbar-thumb:hover {
                background: #76a620;
            }
            
            /* Hover effects for interactive elements */
            .chat-item:hover {
                background-color: #2a2a2a !important;
            }
            
            /* Custom scrollbar for sidebar */
            .sidebar-scroll::-webkit-scrollbar {
                width: 4px;
            }
            .sidebar-scroll::-webkit-scrollbar-track {
                background: transparent;
            }
            .sidebar-scroll::-webkit-scrollbar-thumb {
                background: #444;
                border-radius: 2px;
            }
            .sidebar-scroll::-webkit-scrollbar-thumb:hover {
                background: #86bc23;
            }
            
            /* Message input enhancements */
            .message-input:focus {
                outline: none !important;
                box-shadow: none !important;
            }
            
            /* Welcome screen animations */
            @keyframes fadeInUp {
                from {
                    opacity: 0;
                    transform: translateY(20px);
                }
                to {
                    opacity: 1;
                    transform: translateY(0);
                }
            }
            
            .welcome-screen {
                animation: fadeInUp 0.6s ease-out;
            }
            
            @keyframes pulse {
                0% { opacity: 0.7; }
                100% { opacity: 1; }
            }
            
            /* Rotating icon animation */
            @keyframes rotate {
                from {
                    transform: rotate(0deg);
                }
                to {
                    transform: rotate(360deg);
                }
            }
            
            .rotating-icon {
                animation: rotate 1s linear infinite;
            }
        </style>
    </head>
    <body>
        {%app_entry%}
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>"""



# Callbacks
@app.callback(
    Output("connection-status", "children"),
    Output("connection-status", "color"),
    Input("connection-check", "n_intervals")
)
def update_connection_status(n_intervals):
    """Update connection status badge."""
    try:
        response = requests.get(f"{BACKEND_URL}/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            if data.get("databricks_connected"):
                return "Connected to Databricks", "success"
            else:
                return "Databricks Offline", "warning"
        else:
            return "Backend Offline", "danger"
    except Exception:
        return "Connection Failed", "danger"


# Add a clientside callback for immediate loading state
app.clientside_callback(
    """
    function(n_clicks, n_submit, message) {
        const ctx = dash_clientside.callback_context;
        if (!ctx.triggered || !message || !message.trim()) {
            return [window.dash_clientside.no_update, window.dash_clientside.no_update];
        }
        
        const trigger = ctx.triggered[0].prop_id.split('.')[0];
        if (trigger === 'send-button' || trigger === 'message-input') {
            // Show loading state immediately - rotate icon
            return [
                true, // disable button
                "bi bi-arrow-clockwise rotating-icon" // rotating icon
            ];
        }
        return [window.dash_clientside.no_update, window.dash_clientside.no_update];
    }
    """,
    [Output("send-button", "disabled"),
     Output("send-icon", "className")],
    [Input("send-button", "n_clicks"),
     Input("message-input", "n_submit")],
    [State("message-input", "value")]
)

@app.callback(
    [Output("chat-messages", "children"),
     Output("message-input", "value"),
     Output("typing-indicator", "style"),
     Output("messages-store", "data"),
     Output("send-button", "disabled", allow_duplicate=True),
     Output("send-icon", "className", allow_duplicate=True),
     Output("chart-data-store", "data"),
     Output("chat-history-list", "children"),
     Output("conversation-id", "data"),
     Output("past-chats-store", "data")],
    [Input("send-button", "n_clicks"),
     Input("message-input", "n_submit"),
     Input("new-chat-button", "n_clicks")],
    [State("message-input", "value"),
     State("conversation-id", "data"),
     State("messages-store", "data"),
     State("chat-messages", "children"),
     State("past-chats-store", "data")],
    prevent_initial_call=True
)
def handle_chat_interaction(send_clicks, input_submit, new_chat_clicks, 
                           message, conversation_id, messages_store, current_messages, past_chats):
    """Handle chat interactions."""
    ctx = callback_context
    
    if not ctx.triggered:
        return no_update, no_update, no_update, no_update, no_update, no_update, no_update, no_update, no_update, no_update
    
    trigger_id = ctx.triggered[0]["prop_id"].split(".")[0]
    
    # Handle new chat
    if trigger_id == "new-chat-button":
        # Return to simple welcome message (wrapped in container)
        welcome_content = html.Div([
            html.H2("Hi there, Start talking with your data", style={
                "text-align": "center", 
                "color": "#fff", 
                "font-weight": "400"
            })
        ], style={
            "display": "flex",
            "align-items": "center",
            "justify-content": "center",
            "height": "100%",
            "max-width": "800px",
            "margin": "0 auto"
        })
        
        # Generate new conversation ID for new chat
        new_conv_id = str(uuid.uuid4())
        
        # Keep existing chat history (don't reset)
        if not past_chats:
            past_chats = {}
        
        # Build chat history list from existing chats
        chat_history_items = []
        sorted_chats = sorted(past_chats.items(), key=lambda x: x[1].get("timestamp", ""), reverse=True)
        
        for chat_id, chat_info in sorted_chats[:10]:
            # No chat is active in new chat mode
            chat_history_items.append(
                create_chat_item(
                    chat_id,
                    chat_info["title"],
                    chat_info["preview"],
                    is_active=False
                )
            )
        
        chat_history_list = html.Div(chat_history_items) if chat_history_items else html.Div(
            "No conversations yet. Start a new chat!",
            style={
                "color": "#888",
                "font-size": "0.9rem",
                "text-align": "center",
                "padding": "2rem 1rem"
            }
        )
        
        return welcome_content, "", {"display": "none"}, [], False, "bi bi-arrow-return-left", None, chat_history_list, new_conv_id, past_chats
    
    # Handle message sending
    if (trigger_id in ["send-button", "message-input"]) and message and message.strip():
        # Show loading state first
        loading_button = [
            html.Span([
                html.I(className="spinner-border spinner-border-sm me-2"),
                "Processing..."
            ])
        ]
        
        # Add user message immediately
        timestamp = datetime.now().strftime("%H:%M")
        user_message_div = html.Div([
            html.Div([
                html.Div(message, style={
                    "background-color": "#86bc23",
                    "color": "#1a1a1a",
                    "padding": "0.75rem 1.25rem",
                    "border-radius": "1.25rem 1.25rem 0.25rem 1.25rem",
                    "margin": "0.5rem 0",
                    "max-width": "70%",
                    "word-wrap": "break-word",
                    "font-weight": "400",
                    "margin-left": "auto"
                }),
                html.Div(timestamp, style={
                    "font-size": "0.7rem",
                    "color": "#86bc23",
                    "text-align": "right",
                    "margin-top": "0.25rem",
                    "margin-right": "0.5rem"
                })
            ], style={"display": "flex", "flex-direction": "column", "align-items": "flex-end"})
        ], style={"margin-bottom": "1rem"})
        
        # Handle first message - current_messages might be the welcome screen (dict/component)
        if isinstance(current_messages, dict) or not isinstance(current_messages, list):
            # First message - start with empty list
            updated_messages = [user_message_div]
        else:
            # Subsequent messages - append to existing list
            updated_messages = current_messages + [user_message_div]
        
        # Show typing indicator
        typing_style = {"display": "flex", "align-items": "center", "padding": "0.5rem 1rem", "margin": "0.25rem 0", "margin-right": "20%", "background-color": "#f8f9fa", "border-radius": "1rem", "border": "1px dashed #dee2e6"}
        
        # Add processing message to chat immediately
        processing_message_div = html.Div([
            html.Div([
                html.I(className="bi bi-robot me-2"),
                html.Span([
                    html.I(className="spinner-border spinner-border-sm me-2", style={"width": "1rem", "height": "1rem", "color": "#86bc23"}),
                    "📊 Response loading... Databricks Genie is analyzing your data"
                ])
            ], style={
                "background-color": "rgba(134, 188, 35, 0.1)",
                "color": "#86bc23",
                "padding": "0.75rem 1rem",
                "border-radius": "1rem 1rem 1rem 0.25rem",
                "margin": "0.25rem 0",
                "margin-right": "20%",
                "max-width": "80%",
                "word-wrap": "break-word",
                "border": "2px dashed #86bc23",
                "animation": "pulse 1.5s ease-in-out infinite alternate"
            })
        ])
        
        messages_with_processing = updated_messages + [processing_message_div]
        
        # FIRST: Return the processing state immediately to show loading message
        # Note: In a real implementation, this would need clientside callbacks or intervals
        # For now, we'll show the processing state briefly
        
        # Send message to backend with better error handling
        try:
            logger.info(f"Sending request to backend: {message}")
            response = requests.post(
                f"{BACKEND_URL}{settings.api_v1_prefix}/chat",
                json={
                    "message": message,
                    "conversation_id": conversation_id
                },
                timeout=60  # Increased timeout for Genie processing
            )
            
            if response.status_code == 200:
                data = response.json()
                bot_response = data.get("response", "I couldn't generate a response. Please try again.")
                logger.info(f"Received response: {bot_response[:100]}...")
                
                # Extract chart data from HTML table if present
                chart_data = None
                if "<table" in bot_response and "</table>" in bot_response:
                    chart_data = extract_chart_data_from_html(bot_response)
                    logger.info(f"Chart data extracted from HTML: {chart_data is not None}")
            else:
                bot_response = f"Sorry, there was an issue processing your request. Please try again."
                logger.error(f"Backend error: {response.status_code}")
                
        except requests.exceptions.Timeout:
            bot_response = "Your query is taking longer than usual to process. Please try again or ask a simpler question."
        except Exception as e:
            bot_response = f"Connection issue. Please check if the backend is running and try again."
            logger.error(f"Request error: {str(e)}")
        
        # Add final bot response (replace processing message)
        bot_timestamp = datetime.now().strftime("%H:%M")
        
        # Create chart visualization and download buttons for table responses
        chart_buttons = []
        if "<table" in bot_response and "</table>" in bot_response:
            # Generate a unique message ID for this response
            message_id = f"msg-{len(messages_store)}"
            
            chart_buttons = [
                html.Div([
                    html.Hr(style={"margin": "0.5rem 0"}),
                    # Visualization controls
                    html.Div([
                        html.P("📊 Visualize & Download:", style={"font-size": "0.85rem", "margin-bottom": "0.5rem", "color": "#6c757d"}),
                        dbc.Row([
                            dbc.Col([
                                html.P("Charts:", style={"font-size": "0.75rem", "margin-bottom": "0.25rem", "font-weight": "bold"}),
                                dbc.ButtonGroup([
                                    dbc.Button("📊 Bar", id={"type": "chart-btn", "chart": "bar", "msg_id": message_id}, color="outline-primary", size="sm"),
                                    dbc.Button("📈 Line", id={"type": "chart-btn", "chart": "line", "msg_id": message_id}, color="outline-primary", size="sm"),
                                    dbc.Button("🥧 Pie", id={"type": "chart-btn", "chart": "pie", "msg_id": message_id}, color="outline-primary", size="sm"),
                                    dbc.Button("📊 Stack", id={"type": "chart-btn", "chart": "stacked", "msg_id": message_id}, color="outline-primary", size="sm"),
                                ], size="sm")
                            ], width=8),
                            dbc.Col([
                                html.P("Downloads:", style={"font-size": "0.75rem", "margin-bottom": "0.25rem", "font-weight": "bold"}),
                                dbc.ButtonGroup([
                                    dbc.Button("📄 CSV", id={"type": "download-btn", "format": "csv", "msg_id": message_id}, color="outline-success", size="sm"),
                                    dbc.Button("🖼️ PNG", id={"type": "png-info-btn", "msg_id": message_id}, color="outline-info", size="sm", title="Generate a chart first, then use the camera icon in the chart toolbar to download PNG"),
                                ], size="sm")
                            ], width=4)
                        ])
                    ]),
                    # PNG info area
                    html.Div(id={"type": "png-info", "msg_id": message_id}, style={"margin-top": "0.5rem"}),
                    # Inline chart display area
                    html.Div(id={"type": "chart-display", "msg_id": message_id}, style={"margin-top": "1rem"}),
                    # Hidden table data store for this message
                    html.Div(bot_response, id={"type": "table-data", "msg_id": message_id}, style={"display": "none"})
                ], style={"margin-top": "0.5rem"})
            ]

        # Check if response contains HTML table
        if "<table" in bot_response and "</table>" in bot_response:
            # Render HTML tables properly with chart options
            bot_message_content = [
                html.Div([
                    html.I(className="bi bi-robot me-2"),
                    html.Div([
                        dcc.Markdown(
                            bot_response,
                            dangerously_allow_html=True
                        )
                    ] + chart_buttons)
                ], style={
                    "background-color": "#333",
                    "color": "#ffffff",
                    "padding": "0.75rem 1rem",
                    "border-radius": "1rem 1rem 1rem 0.25rem",
                    "margin": "0.25rem 0",
                    "margin-right": "20%",
                    "max-width": "90%",  # Wider for tables
                    "word-wrap": "break-word",
                    "border": "1px solid #444"
                }),
                html.Div(bot_timestamp, style={
                    "font-size": "0.75rem",
                    "color": "#86bc23",
                    "text-align": "right",
                    "margin-top": "0.25rem"
                })
            ]
            bot_message_div = html.Div(bot_message_content)
        else:
            # Regular text response with potential chart options
            bot_message_content = [
                html.Div([
                    html.I(className="bi bi-robot me-2"),
                    html.Span(bot_response)
                ] + chart_buttons, style={
                    "background-color": "#333",
                    "color": "#ffffff",
                    "padding": "0.75rem 1rem",
                    "border-radius": "1rem 1rem 1rem 0.25rem",
                    "margin": "0.25rem 0",
                    "margin-right": "20%",
                    "max-width": "80%",
                    "word-wrap": "break-word",
                    "border": "1px solid #444"
                }),
                html.Div(bot_timestamp, style={
                    "font-size": "0.75rem",
                    "color": "#6c757d",
                    "text-align": "right",
                    "margin-top": "0.25rem"
                })
            ]
            bot_message_div = html.Div(bot_message_content)
        
        final_messages = updated_messages + [bot_message_div]
        
        # Wrap messages in a chat container (not centered like welcome screen)
        chat_content = html.Div(
            final_messages,
            style={
                "padding": "2rem",
                "max-width": "900px",
                "margin": "0 auto",
                "padding-bottom": "8rem"  # Space for input at bottom
            }
        )
        
        # Update messages store
        new_messages_store = messages_store + [
            {"role": "user", "content": message, "timestamp": timestamp},
            {"role": "assistant", "content": bot_response, "timestamp": bot_timestamp}
        ]
        
        # Reset button to normal state (icon className)
        normal_icon = "bi bi-arrow-return-left"
        
        # Update chat history
        if not past_chats:
            past_chats = {}
        
        # Create or update chat entry with full conversation data
        chat_title = message[:50] + "..." if len(message) > 50 else message
        chat_preview = bot_response[:80].replace("<table", "").replace("</table>", "").replace("<tr>", "").replace("</tr>", "").replace("<td>", "").replace("</td>", "")[:60] + "..."
        
        past_chats[conversation_id] = {
            "title": chat_title,
            "preview": chat_preview,
            "timestamp": timestamp,
            "message_count": len(new_messages_store),
            "messages": new_messages_store,  # Store full conversation
            "chat_content": final_messages  # Store rendered messages for quick restore
        }
        
        # Build chat history list
        chat_history_items = []
        # Sort by timestamp (most recent first)
        sorted_chats = sorted(past_chats.items(), key=lambda x: x[1].get("timestamp", ""), reverse=True)
        
        for chat_id, chat_info in sorted_chats[:10]:  # Show last 10 chats
            is_active = (chat_id == conversation_id)
            chat_history_items.append(
                create_chat_item(
                    chat_id,
                    chat_info["title"],
                    chat_info["preview"],
                    is_active
                )
            )
        
        chat_history_list = html.Div(chat_history_items) if chat_history_items else html.Div(
            "No conversations yet. Start a new chat!",
            style={
                "color": "#888",
                "font-size": "0.9rem",
                "text-align": "center",
                "padding": "2rem 1rem"
            }
        )
        
        return chat_content, "", {"display": "none"}, new_messages_store, False, normal_icon, chart_data, chat_history_list, conversation_id, past_chats
    
    return no_update, no_update, {"display": "none"}, no_update, no_update, no_update, no_update, no_update, no_update, no_update


# Inline chart visualization callback
@app.callback(
    Output({"type": "chart-display", "msg_id": MATCH}, "children"),
    [Input({"type": "chart-btn", "chart": ALL, "msg_id": MATCH}, "n_clicks")],
    [State({"type": "table-data", "msg_id": MATCH}, "children")],
    prevent_initial_call=True
)
def display_inline_chart(chart_btn_clicks, table_html):
    """Display chart inline below the table."""
    ctx = callback_context
    
    if not ctx.triggered or not any(chart_btn_clicks):
        return html.Div()
    
    # Find which button was clicked
    triggered_button = ctx.triggered[0]["prop_id"]
    chart_type = None
    
    if '"chart":"bar"' in triggered_button:
        chart_type = "bar"
    elif '"chart":"line"' in triggered_button:
        chart_type = "line"
    elif '"chart":"pie"' in triggered_button:
        chart_type = "pie"
    elif '"chart":"stacked"' in triggered_button:
        chart_type = "stacked"
    
    if not chart_type or not table_html:
        return html.Div("No chart data available", className="text-muted")
    
    # Extract chart data from HTML table
    chart_data = extract_chart_data_from_html(table_html)
    
    if not chart_data:
        return html.Div("Unable to extract chart data from table", className="text-muted")
    
    # Generate the appropriate chart
    try:
        if chart_type == "bar":
            fig = create_bar_chart(chart_data)
        elif chart_type == "line":
            fig = create_line_chart(chart_data)
        elif chart_type == "pie":
            fig = create_pie_chart(chart_data)
        elif chart_type == "stacked":
            fig = create_stacked_bar_chart(chart_data)
        else:
            fig = go.Figure().add_annotation(text="Chart type not supported", 
                                            xref="paper", yref="paper", x=0.5, y=0.5)
        
        # Extract message ID for unique chart ID
        msg_id = ctx.triggered[0]["prop_id"].split('"msg_id":"')[1].split('"')[0]
        
        return html.Div([
            html.Hr(style={"margin": "1rem 0"}),
            html.H6(f"{chart_type.title()} Chart", className="mb-3"),
            dcc.Graph(
                id={"type": "inline-chart", "msg_id": msg_id, "chart_type": chart_type},
                figure=fig,
                style={"height": "400px"},
                config={
                    'displayModeBar': True,
                    'toImageButtonOptions': {
                        'format': 'png',
                        'filename': f'{chart_type}_chart',
                        'height': 500,
                        'width': 700,
                        'scale': 1
                    }
                }
            )
        ])
        
    except Exception as e:
        logger.error(f"Error creating {chart_type} chart: {e}")
        return html.Div(f"Error creating chart: {str(e)}", className="text-danger")


# Update layout to include download components
app.layout = html.Div([
    # Data stores
    dcc.Store(id="conversation-id", data=str(uuid.uuid4())),
    dcc.Store(id="messages-store", data=[]),
    dcc.Store(id="chart-data-store", data=None),
    dcc.Store(id="current-table-data", data=None),
    dcc.Store(id="past-chats-store", data={}),  # Store past chats {id: {title, preview, messages}}
    dcc.Interval(id="connection-check", interval=10000, n_intervals=0),
    dcc.Download(id="download-csv"),
    
    # Main layout with sidebar + chat area
    html.Div([
        create_sidebar(),
        create_main_chat_area()
    ], style={"display": "flex"}),
    
    # Deloitte logo (floating - top right)
    html.Div([
        html.Img(
            src="/assets/deloitte-logo.svg",
            height="20",
            alt="Deloitte",
            style={"filter": "brightness(0) invert(1)", "opacity": "0.7"}
        )
    ], style={
        "position": "fixed",
        "top": "1rem",
        "right": "1rem",
        "z-index": "1001"
    }),
    
    # Connection status badge (floating - below logo)
    html.Div([
        dbc.Badge(
            id="connection-status",
            children="● Connected",
            style={
                "position": "fixed",
                "top": "3rem",
                "right": "1rem",
                "z-index": "1001",
                "background-color": "#86bc23",
                "color": "#1a1a1a",
                "padding": "0.35rem 0.65rem",
                "border-radius": "1rem",
                "font-size": "0.75rem",
                "font-weight": "500"
            }
        )
    ]),
    
    # Hidden components
    html.Div(id="dummy-output", style={"display": "none"})
])


# Callback to load past chat when clicked
@app.callback(
    [Output("chat-messages", "children", allow_duplicate=True),
     Output("messages-store", "data", allow_duplicate=True),
     Output("conversation-id", "data", allow_duplicate=True),
     Output("chat-history-list", "children", allow_duplicate=True)],
    [Input({"type": "chat-item", "index": ALL}, "n_clicks")],
    [State({"type": "chat-item", "index": ALL}, "id"),
     State("past-chats-store", "data")],
    prevent_initial_call=True
)
def load_past_chat(n_clicks_list, chat_ids, past_chats):
    """Load a past conversation when clicked."""
    if not any(n_clicks_list) or not past_chats:
        return no_update, no_update, no_update, no_update
    
    ctx = callback_context
    if not ctx.triggered:
        return no_update, no_update, no_update, no_update
    
    # Find which chat was clicked
    triggered_id = ctx.triggered[0]["prop_id"]
    
    # Extract the chat_id from the triggered prop_id
    import json
    try:
        # Parse the ID from the prop_id string
        id_part = triggered_id.split(".n_clicks")[0]
        chat_id_dict = json.loads(id_part)
        clicked_chat_id = chat_id_dict["index"]
    except:
        return no_update, no_update, no_update, no_update
    
    # Load the chat data
    if clicked_chat_id not in past_chats:
        return no_update, no_update, no_update, no_update
    
    chat_data = past_chats[clicked_chat_id]
    
    # Restore the conversation messages
    messages = chat_data.get("messages", [])
    
    # Rebuild the chat content from messages
    chat_messages = []
    for msg in messages:
        if msg["role"] == "user":
            timestamp = msg.get("timestamp", "")
            user_msg = html.Div([
                html.Div([
                    html.Div(msg["content"], style={
                        "background-color": "#86bc23",
                        "color": "#1a1a1a",
                        "padding": "0.75rem 1.25rem",
                        "border-radius": "1.25rem 1.25rem 0.25rem 1.25rem",
                        "margin": "0.5rem 0",
                        "max-width": "70%",
                        "word-wrap": "break-word",
                        "font-weight": "400",
                        "margin-left": "auto"
                    }),
                    html.Div(timestamp, style={
                        "font-size": "0.7rem",
                        "color": "#86bc23",
                        "text-align": "right",
                        "margin-top": "0.25rem",
                        "margin-right": "0.5rem"
                    })
                ], style={"display": "flex", "flex-direction": "column", "align-items": "flex-end"})
            ], style={"margin-bottom": "1rem"})
            chat_messages.append(user_msg)
        
        elif msg["role"] == "assistant":
            timestamp = msg.get("timestamp", "")
            # Simple bot message (you might need to adjust based on your actual message format)
            bot_msg = html.Div([
                html.Div([
                    html.I(className="bi bi-robot me-2", style={"color": "#86bc23"}),
                    html.Div([
                        dcc.Markdown(
                            msg["content"],
                            dangerously_allow_html=True
                        )
                    ])
                ], style={
                    "background-color": "#333",
                    "color": "#ffffff",
                    "padding": "0.75rem 1rem",
                    "border-radius": "1rem 1rem 1rem 0.25rem",
                    "margin": "0.5rem 0",
                    "max-width": "80%",
                    "word-wrap": "break-word",
                    "border": "1px solid #444"
                }),
                html.Div(timestamp, style={
                    "font-size": "0.7rem",
                    "color": "#86bc23",
                    "text-align": "left",
                    "margin-top": "0.25rem",
                    "margin-left": "0.5rem"
                })
            ], style={"margin-bottom": "1rem"})
            chat_messages.append(bot_msg)
    
    # Wrap in container
    chat_content = html.Div(
        chat_messages,
        style={
            "padding": "2rem",
            "max-width": "900px",
            "margin": "0 auto",
            "padding-bottom": "8rem"
        }
    )
    
    # Update chat history to highlight the active chat
    chat_history_items = []
    sorted_chats = sorted(past_chats.items(), key=lambda x: x[1].get("timestamp", ""), reverse=True)
    
    for chat_id, chat_info in sorted_chats[:10]:
        is_active = (chat_id == clicked_chat_id)
        chat_history_items.append(
            create_chat_item(
                chat_id,
                chat_info["title"],
                chat_info["preview"],
                is_active
            )
        )
    
    chat_history_list = html.Div(chat_history_items)
    
    return chat_content, messages, clicked_chat_id, chat_history_list


# CSV Download callback
@app.callback(
    Output("download-components", "children"),
    [Input({"type": "download-btn", "format": "csv", "msg_id": ALL}, "n_clicks")],
    [State({"type": "table-data", "msg_id": ALL}, "children")],
    prevent_initial_call=True
)
def handle_csv_download(download_clicks, table_data_list):
    """Handle CSV downloads."""
    ctx = callback_context
    
    if not ctx.triggered or not any(download_clicks):
        return []
    
    # Find which download button was clicked
    triggered_button = ctx.triggered[0]["prop_id"]
    msg_id = triggered_button.split('"msg_id":"')[1].split('"')[0]
    
    # Find the corresponding table data
    table_html = None
    for data in table_data_list:
        if data:  # Non-empty table data
            table_html = data
            break
    
    if table_html:
        try:
            # Extract chart data from HTML table
            chart_data = extract_chart_data_from_html(table_html)
            
            if chart_data:
                # Convert to CSV format
                import io
                import csv
                
                csv_buffer = io.StringIO()
                writer = csv.writer(csv_buffer)
                
                # Write headers
                writer.writerow(chart_data["columns"])
                
                # Write data rows
                for row in chart_data["data"]:
                    writer.writerow(row)
                
                csv_content = csv_buffer.getvalue()
                csv_buffer.close()
                
                return dcc.Download(
                    id=f"download-csv-{msg_id}",
                    data=dict(content=csv_content, filename="data.csv")
                )
        except Exception as e:
            logger.error(f"Error generating CSV download: {e}")
    
    return []


# PNG Info callback (shows tooltip)
@app.callback(
    Output({"type": "png-info", "msg_id": MATCH}, "children"),
    [Input({"type": "png-info-btn", "msg_id": MATCH}, "n_clicks")],
    prevent_initial_call=True
)
def show_png_info(n_clicks):
    """Show PNG download instructions."""
    if not n_clicks:
        return ""
    
    return dbc.Alert([
        "📷 To download PNG: ",
        html.Br(),
        "1. Generate a chart using the buttons above",
        html.Br(), 
        "2. Look for the camera icon 📷 in the chart toolbar",
        html.Br(),
        "3. Click it to download the chart as PNG"
    ], color="info", dismissable=True, duration=5000)


if __name__ == "__main__":
    app.run_server(
        host=settings.dash_host,
        port=settings.dash_port,
        debug=settings.dash_debug
    )
