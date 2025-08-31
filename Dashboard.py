"""
NCR Ride Bookings Professional Dashboard
Author: Ahmed Fayad
Description: A comprehensive dashboard for analyzing NCR ride booking patterns,
performance metrics, and business insights with logical relationships and KPIs.
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import dash
from dash import dcc, html, Input, Output, dash_table
import dash_bootstrap_components as dbc
import numpy as np
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class NCRDataProcessor:
    """Class to process and analyze NCR ride booking data"""
    
    def __init__(self, csv_file_path):
        self.df = pd.read_csv(csv_file_path)
        self._clean_and_prepare_data()
        self._calculate_kpis()
    
    def _clean_and_prepare_data(self):
        """Clean and prepare the dataset for analysis"""
        # Convert date and time columns
        self.df['DateTime'] = pd.to_datetime(self.df['Date'] + ' ' + self.df['Time'])
        self.df['Date'] = pd.to_datetime(self.df['Date'])
        
        # Extract time-based features
        self.df['Hour'] = self.df['DateTime'].dt.hour
        self.df['DayOfWeek'] = self.df['DateTime'].dt.day_name()
        self.df['Month'] = self.df['DateTime'].dt.month_name()
        self.df['IsWeekend'] = self.df['DateTime'].dt.weekday >= 5
        
        # Create time periods
        self.df['TimePeriod'] = pd.cut(self.df['Hour'], 
                                     bins=[0, 6, 12, 18, 24], 
                                     labels=['Night', 'Morning', 'Afternoon', 'Evening'],
                                     include_lowest=True)
        
        # Calculate derived metrics
        self.df['Revenue'] = self.df['Booking Value'].fillna(0)
        self.df['Success_Rate'] = (self.df['Booking Status'] == 'Completed').astype(int)
        
        # Clean ratings (handle missing values)
        self.df['Driver Ratings'] = pd.to_numeric(self.df['Driver Ratings'], errors='coerce').fillna(4.0)
        self.df['Customer Rating'] = pd.to_numeric(self.df['Customer Rating'], errors='coerce').fillna(4.0)
        
        print(f"✅ Data processed: {len(self.df):,} rides loaded")
    
    def _calculate_kpis(self):
        """Calculate key performance indicators"""
        self.total_rides = len(self.df)
        self.completed_rides = len(self.df[self.df['Booking Status'] == 'Completed'])
        self.completion_rate = (self.completed_rides / self.total_rides) * 100
        self.total_revenue = self.df['Revenue'].sum()
        self.avg_ride_value = self.df['Revenue'].mean()
        self.avg_driver_rating = self.df['Driver Ratings'].mean()
        self.avg_customer_rating = self.df['Customer Rating'].mean()
        self.avg_distance = self.df['Ride Distance'].mean()
        self.unique_locations = len(set(self.df['Pickup Location'].unique()) | 
                                   set(self.df['Drop Location'].unique()))

class NCRDashboard:
    """Professional NCR Ride Bookings Dashboard"""
    
    def __init__(self, csv_file_path):
        self.data_processor = NCRDataProcessor(csv_file_path)
        self.df = self.data_processor.df
        self.app = dash.Dash(__name__, 
                           external_stylesheets=[dbc.themes.BOOTSTRAP, 
                                               "https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css"])
        self._setup_layout()
        self._setup_callbacks()
    
    def _create_kpi_cards(self):
        """Create KPI summary cards"""
        kpi_cards = dbc.Row([
            # Total Rides
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.Div([
                            html.I(className="fas fa-car fa-2x text-primary mb-2"),
                            html.H3(f"{self.data_processor.total_rides:,}", 
                                   className="text-primary fw-bold mb-1"),
                            html.P("Total Rides", className="text-muted mb-0"),
                            html.Small("All bookings", className="text-success")
                        ], className="text-center")
                    ])
                ], className="shadow-sm h-100")
            ], md=2),
            
            # Completion Rate
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.Div([
                            html.I(className="fas fa-check-circle fa-2x text-success mb-2"),
                            html.H3(f"{self.data_processor.completion_rate:.1f}%", 
                                   className="text-success fw-bold mb-1"),
                            html.P("Success Rate", className="text-muted mb-0"),
                            html.Small(f"{self.data_processor.completed_rides:,} completed", className="text-success")
                        ], className="text-center")
                    ])
                ], className="shadow-sm h-100")
            ], md=2),
            
            # Total Revenue
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.Div([
                            html.I(className="fas fa-rupee-sign fa-2x text-warning mb-2"),
                            html.H3(f"₹{self.data_processor.total_revenue/1000000:.1f}M", 
                                   className="text-warning fw-bold mb-1"),
                            html.P("Total Revenue", className="text-muted mb-0"),
                            html.Small(f"₹{self.data_processor.avg_ride_value:.0f} avg", className="text-success")
                        ], className="text-center")
                    ])
                ], className="shadow-sm h-100")
            ], md=2),
            
            # Average Distance
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.Div([
                            html.I(className="fas fa-route fa-2x text-info mb-2"),
                            html.H3(f"{self.data_processor.avg_distance:.1f} km", 
                                   className="text-info fw-bold mb-1"),
                            html.P("Avg Distance", className="text-muted mb-0"),
                            html.Small("Per ride", className="text-success")
                        ], className="text-center")
                    ])
                ], className="shadow-sm h-100")
            ], md=2),
            
            # Driver Rating
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.Div([
                            html.I(className="fas fa-star fa-2x text-danger mb-2"),
                            html.H3(f"{self.data_processor.avg_driver_rating:.2f}", 
                                   className="text-danger fw-bold mb-1"),
                            html.P("Driver Rating", className="text-muted mb-0"),
                            html.Small("Out of 5.0", className="text-success")
                        ], className="text-center")
                    ])
                ], className="shadow-sm h-100")
            ], md=2),
            
            # Unique Locations
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.Div([
                            html.I(className="fas fa-map-marker-alt fa-2x text-secondary mb-2"),
                            html.H3(f"{self.data_processor.unique_locations}", 
                                   className="text-secondary fw-bold mb-1"),
                            html.P("Locations", className="text-muted mb-0"),
                            html.Small("Coverage area", className="text-success")
                        ], className="text-center")
                    ])
                ], className="shadow-sm h-100")
            ], md=2),
        ], className="mb-4")
        
        return kpi_cards
    
    def _setup_layout(self):
        """Setup the dashboard layout"""
        self.app.layout = dbc.Container([
            # Header
            dbc.Row([
                dbc.Col([
                    html.Div([
                        html.H1([
                            html.I(className="fas fa-tachometer-alt me-3"),
                            "NCR Ride Bookings Analytics Dashboard"
                        ], className="text-center mb-2 text-primary"),
                        html.P([
                            "Professional insights into ride booking patterns, performance metrics, and business intelligence | ",
                            html.Strong("Developed by Ahmed Fayad", className="text-success")
                        ], className="text-center text-muted mb-4")
                    ])
                ])
            ]),
            
            # KPI Cards
            self._create_kpi_cards(),
            
            # Filter Controls
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader([
                            html.I(className="fas fa-filter me-2"),
                            "Dashboard Controls"
                        ], className="fw-bold"),
                        dbc.CardBody([
                            dbc.Row([
                                dbc.Col([
                                    html.Label("Date Range:", className="fw-bold"),
                                    dcc.DatePickerRange(
                                        id='date-range-picker',
                                        start_date=self.df['Date'].min(),
                                        end_date=self.df['Date'].max(),
                                        display_format='DD-MM-YYYY',
                                        className="mb-3"
                                    )
                                ], md=3),
                                dbc.Col([
                                    html.Label("Vehicle Type:", className="fw-bold"),
                                    dcc.Dropdown(
                                        id='vehicle-filter',
                                        options=[{'label': 'All Vehicles', 'value': 'all'}] + 
                                               [{'label': vt, 'value': vt} for vt in self.df['Vehicle Type'].unique()],
                                        value='all',
                                        className="mb-3"
                                    )
                                ], md=3),
                                dbc.Col([
                                    html.Label("Booking Status:", className="fw-bold"),
                                    dcc.Dropdown(
                                        id='status-filter',
                                        options=[{'label': 'All Status', 'value': 'all'}] + 
                                               [{'label': status, 'value': status} for status in self.df['Booking Status'].unique()],
                                        value='all',
                                        className="mb-3"
                                    )
                                ], md=3),
                                dbc.Col([
                                    html.Label("Payment Method:", className="fw-bold"),
                                    dcc.Dropdown(
                                        id='payment-filter',
                                        options=[{'label': 'All Methods', 'value': 'all'}] + 
                                               [{'label': pm, 'value': pm} for pm in self.df['Payment Method'].dropna().unique()],
                                        value='all',
                                        className="mb-3"
                                    )
                                ], md=3)
                            ])
                        ])
                    ])
                ])
            ], className="mb-4"),
            
            # Main Charts Row 1
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader([
                            html.I(className="fas fa-chart-pie me-2"),
                            "Booking Status Distribution"
                        ], className="fw-bold"),
                        dbc.CardBody([
                            dcc.Graph(id='status-pie-chart', style={'height': '400px'})
                        ])
                    ], className="shadow-sm")
                ], md=6),
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader([
                            html.I(className="fas fa-chart-line me-2"),
                            "Daily Booking Trends"
                        ], className="fw-bold"),
                        dbc.CardBody([
                            dcc.Graph(id='daily-trend-chart', style={'height': '400px'})
                        ])
                    ], className="shadow-sm")
                ], md=6)
            ], className="mb-4"),
            
            # Main Charts Row 2
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader([
                            html.I(className="fas fa-car me-2"),
                            "Vehicle Type Performance"
                        ], className="fw-bold"),
                        dbc.CardBody([
                            dcc.Graph(id='vehicle-performance-chart', style={'height': '400px'})
                        ])
                    ], className="shadow-sm")
                ], md=6),
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader([
                            html.I(className="fas fa-clock me-2"),
                            "Hourly Booking Patterns"
                        ], className="fw-bold"),
                        dbc.CardBody([
                            dcc.Graph(id='hourly-pattern-chart', style={'height': '400px'})
                        ])
                    ], className="shadow-sm")
                ], md=6)
            ], className="mb-4"),
            
            # Main Charts Row 3
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader([
                            html.I(className="fas fa-credit-card me-2"),
                            "Payment Method Analysis"
                        ], className="fw-bold"),
                        dbc.CardBody([
                            dcc.Graph(id='payment-analysis-chart', style={'height': '400px'})
                        ])
                    ], className="shadow-sm")
                ], md=6),
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader([
                            html.I(className="fas fa-star me-2"),
                            "Rating vs Revenue Analysis"
                        ], className="fw-bold"),
                        dbc.CardBody([
                            dcc.Graph(id='rating-revenue-chart', style={'height': '400px'})
                        ])
                    ], className="shadow-sm")
                ], md=6)
            ], className="mb-4"),
            
            # Geographic and Business Intelligence Row
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader([
                            html.I(className="fas fa-map me-2"),
                            "Top Pickup-Drop Routes"
                        ], className="fw-bold"),
                        dbc.CardBody([
                            dcc.Graph(id='routes-chart', style={'height': '400px'})
                        ])
                    ], className="shadow-sm")
                ], md=8),
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader([
                            html.I(className="fas fa-chart-bar me-2"),
                            "Weekend vs Weekday"
                        ], className="fw-bold"),
                        dbc.CardBody([
                            dcc.Graph(id='weekend-analysis-chart', style={'height': '400px'})
                        ])
                    ], className="shadow-sm")
                ], md=4)
            ], className="mb-4"),
            
            # Data Table
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader([
                            html.I(className="fas fa-table me-2"),
                            "Detailed Data View"
                        ], className="fw-bold"),
                        dbc.CardBody([
                            dash_table.DataTable(
                                id='data-table',
                                columns=[
                                    {'name': 'Date', 'id': 'Date', 'type': 'datetime'},
                                    {'name': 'Time', 'id': 'Time'},
                                    {'name': 'Status', 'id': 'Booking Status'},
                                    {'name': 'Vehicle', 'id': 'Vehicle Type'},
                                    {'name': 'From', 'id': 'Pickup Location'},
                                    {'name': 'To', 'id': 'Drop Location'},
                                    {'name': 'Distance (km)', 'id': 'Ride Distance', 'type': 'numeric', 'format': {'specifier': '.2f'}},
                                    {'name': 'Revenue (₹)', 'id': 'Revenue', 'type': 'numeric', 'format': {'specifier': '.0f'}},
                                    {'name': 'Driver Rating', 'id': 'Driver Ratings', 'type': 'numeric', 'format': {'specifier': '.1f'}},
                                    {'name': 'Payment', 'id': 'Payment Method'}
                                ],
                                data=self.df.head(100).to_dict('records'),
                                page_size=15,
                                sort_action="native",
                                filter_action="native",
                                style_table={'overflowX': 'auto'},
                                style_cell={
                                    'textAlign': 'left',
                                    'padding': '12px',
                                    'fontFamily': 'Arial',
                                    'fontSize': '14px'
                                },
                                style_header={
                                    'backgroundColor': '#007bff',
                                    'color': 'white',
                                    'fontWeight': 'bold',
                                    'border': '1px solid white'
                                },
                                style_data_conditional=[
                                    {
                                        'if': {'filter_query': '{Booking Status} = Completed'},
                                        'backgroundColor': '#d4edda',
                                    },
                                    {
                                        'if': {'filter_query': '{Booking Status} = Cancelled'},
                                        'backgroundColor': '#f8d7da',
                                    }
                                ]
                            )
                        ])
                    ], className="shadow-sm")
                ])
            ])
            
        ], fluid=True, className="px-4 py-3", style={'backgroundColor': '#f8f9fa'})
    
    def _filter_data(self, start_date, end_date, vehicle_type, status, payment_method):
        """Filter data based on user selections"""
        filtered_df = self.df.copy()
        
        # Date filter
        if start_date and end_date:
            filtered_df = filtered_df[
                (filtered_df['Date'] >= start_date) & 
                (filtered_df['Date'] <= end_date)
            ]
        
        # Vehicle type filter
        if vehicle_type != 'all':
            filtered_df = filtered_df[filtered_df['Vehicle Type'] == vehicle_type]
        
        # Status filter
        if status != 'all':
            filtered_df = filtered_df[filtered_df['Booking Status'] == status]
        
        # Payment method filter
        if payment_method != 'all':
            filtered_df = filtered_df[filtered_df['Payment Method'] == payment_method]
        
        return filtered_df
    
    
    def _setup_callbacks(self):
        """Setup all dashboard callbacks"""
        
        # Booking Status Distribution
        @self.app.callback(
            Output('status-pie-chart', 'figure'),
            [Input('date-range-picker', 'start_date'),
             Input('date-range-picker', 'end_date'),
             Input('vehicle-filter', 'value'),
             Input('status-filter', 'value'),
             Input('payment-filter', 'value')]
        )
        def update_status_pie(start_date, end_date, vehicle_type, status, payment_method):
            filtered_df = self._filter_data(start_date, end_date, vehicle_type, status, payment_method)
            status_counts = filtered_df['Booking Status'].value_counts()
            
            colors = ['#28a745', '#dc3545', '#ffc107', '#17a2b8', '#6c757d']
            fig = px.pie(values=status_counts.values, names=status_counts.index,
                        color_discrete_sequence=colors)
            fig.update_traces(textposition='inside', textinfo='percent+label')
            fig.update_layout(showlegend=True, font_size=12)
            return fig
        
        # Daily Trend Chart
        @self.app.callback(
            Output('daily-trend-chart', 'figure'),
            [Input('date-range-picker', 'start_date'),
             Input('date-range-picker', 'end_date'),
             Input('vehicle-filter', 'value'),
             Input('status-filter', 'value'),
             Input('payment-filter', 'value')]
        )
        def update_daily_trend(start_date, end_date, vehicle_type, status, payment_method):
            filtered_df = self._filter_data(start_date, end_date, vehicle_type, status, payment_method)
            daily_counts = filtered_df.groupby('Date').agg({
                'Booking Status': 'count',
                'Revenue': 'sum'
            }).reset_index()
            daily_counts.columns = ['Date', 'Bookings', 'Revenue']
            
            fig = make_subplots(specs=[[{"secondary_y": True}]])
            fig.add_trace(
                go.Scatter(x=daily_counts['Date'], y=daily_counts['Bookings'], 
                          name="Bookings", line=dict(color='#007bff', width=3)),
                secondary_y=False,
            )
            fig.add_trace(
                go.Scatter(x=daily_counts['Date'], y=daily_counts['Revenue'], 
                          name="Revenue (₹)", line=dict(color='#28a745', width=2)),
                secondary_y=True,
            )
            fig.update_xaxes(title_text="Date")
            fig.update_yaxes(title_text="Number of Bookings", secondary_y=False)
            fig.update_yaxes(title_text="Revenue (₹)", secondary_y=True)
            fig.update_layout(hovermode='x unified')
            return fig
        
        # Vehicle Performance Chart
        @self.app.callback(
            Output('vehicle-performance-chart', 'figure'),
            [Input('date-range-picker', 'start_date'),
             Input('date-range-picker', 'end_date'),
             Input('vehicle-filter', 'value'),
             Input('status-filter', 'value'),
             Input('payment-filter', 'value')]
        )
        def update_vehicle_performance(start_date, end_date, vehicle_type, status, payment_method):
            filtered_df = self._filter_data(start_date, end_date, vehicle_type, status, payment_method)
            vehicle_stats = filtered_df.groupby('Vehicle Type').agg({
                'Booking Status': lambda x: (x == 'Completed').sum(),
                'Revenue': 'sum',
                'Driver Ratings': 'mean',
                'Ride Distance': 'mean'
            }).reset_index()
            vehicle_stats.columns = ['Vehicle Type', 'Completed Rides', 'Revenue', 'Avg Rating', 'Avg Distance']
            
            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=vehicle_stats['Vehicle Type'],
                y=vehicle_stats['Completed Rides'],
                name='Completed Rides',
                marker_color='#007bff'
            ))
            fig.update_layout(
                xaxis_title="Vehicle Type",
                yaxis_title="Completed Rides",
                xaxis_tickangle=-45
            )
            return fig
        
        # Hourly Pattern Chart
        @self.app.callback(
            Output('hourly-pattern-chart', 'figure'),
            [Input('date-range-picker', 'start_date'),
             Input('date-range-picker', 'end_date'),
             Input('vehicle-filter', 'value'),
             Input('status-filter', 'value'),
             Input('payment-filter', 'value')]
        )
        def update_hourly_pattern(start_date, end_date, vehicle_type, status, payment_method):
            filtered_df = self._filter_data(start_date, end_date, vehicle_type, status, payment_method)
            hourly_counts = filtered_df.groupby('Hour').size().reset_index()
            hourly_counts.columns = ['Hour', 'Bookings']
            
            fig = px.bar(hourly_counts, x='Hour', y='Bookings',
                        color='Bookings', color_continuous_scale='Blues')
            fig.update_layout(
                xaxis_title="Hour of Day",
                yaxis_title="Number of Bookings",
                showlegend=False
            )
            return fig
        
        # Payment Analysis Chart
        @self.app.callback(
            Output('payment-analysis-chart', 'figure'),
            [Input('date-range-picker', 'start_date'),
             Input('date-range-picker', 'end_date'),
             Input('vehicle-filter', 'value'),
             Input('status-filter', 'value'),
             Input('payment-filter', 'value')]
        )
        def update_payment_analysis(start_date, end_date, vehicle_type, status, payment_method):
            filtered_df = self._filter_data(start_date, end_date, vehicle_type, status, payment_method)
            payment_stats = filtered_df.groupby('Payment Method').agg({
                'Revenue': 'sum',
                'Booking Status': 'count'
            }).reset_index()
            payment_stats.columns = ['Payment Method', 'Total Revenue', 'Total Bookings']
            
            fig = make_subplots(specs=[[{"secondary_y": True}]])
            fig.add_trace(
                go.Bar(x=payment_stats['Payment Method'], y=payment_stats['Total Bookings'],
                       name="Bookings", marker_color='#17a2b8'),
                secondary_y=False,
            )
            fig.add_trace(
                go.Scatter(x=payment_stats['Payment Method'], y=payment_stats['Total Revenue'],
                          name="Revenue (₹)", line=dict(color='#28a745', width=3),
                          mode='lines+markers'),
                secondary_y=True,
            )
            fig.update_yaxes(title_text="Number of Bookings", secondary_y=False)
            fig.update_yaxes(title_text="Revenue (₹)", secondary_y=True)
            return fig
        
        # Rating vs Revenue Analysis
        @self.app.callback(
            Output('rating-revenue-chart', 'figure'),
            [Input('date-range-picker', 'start_date'),
             Input('date-range-picker', 'end_date'),
             Input('vehicle-filter', 'value'),
             Input('status-filter', 'value'),
             Input('payment-filter', 'value')]
        )
        def update_rating_revenue(start_date, end_date, vehicle_type, status, payment_method):
            filtered_df = self._filter_data(start_date, end_date, vehicle_type, status, payment_method)
            completed_rides = filtered_df[filtered_df['Booking Status'] == 'Completed']
            
            fig = px.scatter(completed_rides, x='Driver Ratings', y='Revenue',
                           size='Ride Distance', color='Vehicle Type',
                           size_max=60, opacity=0.7)
            fig.update_layout(
                xaxis_title="Driver Ratings",
                yaxis_title="Revenue (₹)"
            )
            return fig
        
        # Routes Chart
        @self.app.callback(
            Output('routes-chart', 'figure'),
            [Input('date-range-picker', 'start_date'),
             Input('date-range-picker', 'end_date'),
             Input('vehicle-filter', 'value'),
             Input('status-filter', 'value'),
             Input('payment-filter', 'value')]
        )
        def update_routes_chart(start_date, end_date, vehicle_type, status, payment_method):
            filtered_df = self._filter_data(start_date, end_date, vehicle_type, status, payment_method)
            filtered_df['Route'] = filtered_df['Pickup Location'] + ' → ' + filtered_df['Drop Location']
            route_stats = filtered_df.groupby('Route').agg({
                'Revenue': 'sum',
                'Booking Status': 'count'
            }).reset_index().sort_values('Revenue', ascending=False).head(15)
            route_stats.columns = ['Route', 'Revenue', 'Bookings']
            
            fig = px.bar(route_stats, x='Revenue', y='Route', orientation='h',
                        color='Revenue', color_continuous_scale='Viridis')
            fig.update_layout(
                xaxis_title="Revenue (₹)",
                yaxis_title="Routes (Top 15)",
                height=400
            )
            return fig
        
        # Weekend Analysis Chart
        @self.app.callback(
            Output('weekend-analysis-chart', 'figure'),
            [Input('date-range-picker', 'start_date'),
             Input('date-range-picker', 'end_date'),
             Input('vehicle-filter', 'value'),
             Input('status-filter', 'value'),
             Input('payment-filter', 'value')]
        )
        def update_weekend_analysis(start_date, end_date, vehicle_type, status, payment_method):
            filtered_df = self._filter_data(start_date, end_date, vehicle_type, status, payment_method)
            weekend_stats = filtered_df.groupby('IsWeekend').agg({
                'Revenue': 'sum',
                'Booking Status': 'count',
                'Driver Ratings': 'mean'
            }).reset_index()
            weekend_stats['Day Type'] = weekend_stats['IsWeekend'].map({True: 'Weekend', False: 'Weekday'})
            
            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=weekend_stats['Day Type'],
                y=weekend_stats['Revenue'],
                name='Revenue',
                marker_color=['#007bff', '#28a745']
            ))
            fig.update_layout(
                xaxis_title="Day Type",
                yaxis_title="Revenue (₹)"
            )
            return fig
        
        # Update Data Table
        @self.app.callback(
            Output('data-table', 'data'),
            [Input('date-range-picker', 'start_date'),
             Input('date-range-picker', 'end_date'),
             Input('vehicle-filter', 'value'),
             Input('status-filter', 'value'),
             Input('payment-filter', 'value')]
        )
        def update_data_table(start_date, end_date, vehicle_type, status, payment_method):
            filtered_df = self._filter_data(start_date, end_date, vehicle_type, status, payment_method)
            return filtered_df.head(200).to_dict('records')
    
    def run(self, debug=True, host='127.0.0.1', port=8050):
        """Run the dashboard application"""
        print("🚀 Starting NCR Ride Bookings Professional Dashboard...")
        print(f"📊 Dataset: {len(self.df):,} rides loaded")
        print(f"📈 Success Rate: {self.data_processor.completion_rate:.1f}%")
        print(f"💰 Total Revenue: ₹{self.data_processor.total_revenue/1000000:.1f}M")
        print(f"🌐 Dashboard running at: http://{host}:{port}")
        print("=" * 60)
        
        self.app.run(debug=debug, host=host, port=port)

def main():
    """Main function to run the dashboard"""
    csv_file_path = '/home/ahmed-fayad/Work/DashBoard/cleaned_ncr_ride_bookings.csv'
    
    try:
        dashboard = NCRDashboard(csv_file_path)
        dashboard.run(debug=True)
        
    except FileNotFoundError:
        print(f"❌ Error: CSV file not found at {csv_file_path}")
        print("Please check the file path and try again.")
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()
