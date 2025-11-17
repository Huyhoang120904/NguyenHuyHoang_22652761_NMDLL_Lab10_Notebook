import dash
from dash import dcc, html, Input, Output, dash_table
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from datetime import datetime

# Load data
df = pd.read_csv("weblogs_full/weblog_full.csv")
df['datetime'] = pd.to_datetime(df['datetime'], format='%d/%b/%Y:%H:%M:%S %z')
df['date'] = df['datetime'].dt.date
df['hour'] = df['datetime'].dt.hour
df['day_of_week'] = df['datetime'].dt.day_name()

# Initialize app
app = dash.Dash(__name__, suppress_callback_exceptions=True)

# Color scheme
colors = {
    'background': '#f8f9fa',
    'text': '#2c3e50',
    'primary': '#3498db',
    'success': '#2ecc71',
    'warning': '#f39c12',
    'danger': '#e74c3c'
}

# Layout
app.layout = html.Div(style={'backgroundColor': colors['background'], 'padding': '20px'}, children=[
    # Header
    html.Div([
        html.H1('📊 Web Log Analytics Dashboard', 
                style={'textAlign': 'center', 'color': colors['text'], 'marginBottom': '10px'}),
    ]),
    
    html.Hr(),
    
    # Filters Row
    html.Div([
        html.Div([
            html.Label('📅 Date Range:', style={'fontWeight': 'bold', 'marginRight': '10px'}),
            dcc.DatePickerRange(
                id='date-range',
                start_date=df['date'].min(),
                end_date=df['date'].max(),
                display_format='YYYY-MM-DD',
                style={'marginRight': '20px'}
            ),
        ], style={'display': 'inline-block', 'marginRight': '30px'}),
        
        html.Div([
            html.Label('📡 Status Code:', style={'fontWeight': 'bold', 'marginRight': '10px'}),
            dcc.Dropdown(
                id='status-filter',
                options=[{'label': 'All', 'value': 'all'}] + 
                        [{'label': str(s), 'value': s} for s in sorted(df['status'].unique())],
                value='all',
                style={'width': '150px'}
            ),
        ], style={'display': 'inline-block', 'marginRight': '30px'}),
        
        html.Div([
            html.Label('🔗 Endpoint:', style={'fontWeight': 'bold', 'marginRight': '10px'}),
            dcc.Dropdown(
                id='endpoint-filter',
                options=[{'label': 'All', 'value': 'all'}] + 
                        [{'label': e, 'value': e} for e in df['endpoint'].unique()[:20]],
                value='all',
                style={'width': '200px'}
            ),
        ], style={'display': 'inline-block'}),
    ], style={'marginBottom': '20px', 'padding': '15px', 'backgroundColor': 'white', 'borderRadius': '10px'}),
    
    # KPI Cards
    html.Div(id='kpi-cards', style={'marginBottom': '20px'}),
    
    # Charts Row 1
    html.Div([
        html.Div([
            dcc.Graph(id='hourly-traffic-chart')
        ], style={'width': '50%', 'display': 'inline-block', 'padding': '10px'}),
        
        html.Div([
            dcc.Graph(id='status-pie-chart')
        ], style={'width': '50%', 'display': 'inline-block', 'padding': '10px'}),
    ]),
    
    # Charts Row 2
    html.Div([
        html.Div([
            dcc.Graph(id='top-urls-chart')
        ], style={'width': '50%', 'display': 'inline-block', 'padding': '10px'}),
        
        html.Div([
            dcc.Graph(id='top-ips-chart')
        ], style={'width': '50%', 'display': 'inline-block', 'padding': '10px'}),
    ]),
    
    # Heatmap
    html.Div([
        dcc.Graph(id='heatmap-chart')
    ], style={'padding': '10px'}),
    
    # Data Table
    html.Div([
        html.H3('📋 Recent Requests', style={'color': colors['text']}),
        html.Div(id='data-table')
    ], style={'padding': '20px', 'backgroundColor': 'white', 'borderRadius': '10px', 'marginTop': '20px'}),
])

# Callbacks
@app.callback(
    [Output('kpi-cards', 'children'),
     Output('hourly-traffic-chart', 'figure'),
     Output('status-pie-chart', 'figure'),
     Output('top-urls-chart', 'figure'),
     Output('top-ips-chart', 'figure'),
     Output('heatmap-chart', 'figure'),
     Output('data-table', 'children')],
    [Input('date-range', 'start_date'),
     Input('date-range', 'end_date'),
     Input('status-filter', 'value'),
     Input('endpoint-filter', 'value')]
)
def update_dashboard(start_date, end_date, status_filter, endpoint_filter):
    # Filter data
    filtered_df = df.copy()
    
    if start_date and end_date:
        filtered_df = filtered_df[(filtered_df['date'] >= pd.to_datetime(start_date).date()) & 
                                  (filtered_df['date'] <= pd.to_datetime(end_date).date())]
    
    if status_filter != 'all':
        filtered_df = filtered_df[filtered_df['status'] == status_filter]
    
    if endpoint_filter != 'all':
        filtered_df = filtered_df[filtered_df['endpoint'] == endpoint_filter]
    
    # KPI Cards
    total_requests = len(filtered_df)
    unique_ips = filtered_df['ip'].nunique()
    success_rate = (filtered_df['status'] == 200).sum() / total_requests * 100 if total_requests > 0 else 0
    error_rate = (filtered_df['status'] >= 400).sum() / total_requests * 100 if total_requests > 0 else 0
    
    kpi_cards = html.Div([
        # Card 1
        html.Div([
            html.H4('Total Requests', style={'color': colors['text'], 'fontSize': '14px', 'marginBottom': '5px'}),
            html.H2(f'{total_requests:,}', style={'color': colors['primary'], 'margin': '0'}),
        ], style={'backgroundColor': 'white', 'padding': '20px', 'borderRadius': '10px', 
                 'width': '23%', 'display': 'inline-block', 'marginRight': '2%', 'textAlign': 'center'}),
        
        # Card 2
        html.Div([
            html.H4('Unique IPs', style={'color': colors['text'], 'fontSize': '14px', 'marginBottom': '5px'}),
            html.H2(f'{unique_ips:,}', style={'color': colors['success'], 'margin': '0'}),
        ], style={'backgroundColor': 'white', 'padding': '20px', 'borderRadius': '10px', 
                 'width': '23%', 'display': 'inline-block', 'marginRight': '2%', 'textAlign': 'center'}),
        
        # Card 3
        html.Div([
            html.H4('Success Rate', style={'color': colors['text'], 'fontSize': '14px', 'marginBottom': '5px'}),
            html.H2(f'{success_rate:.1f}%', style={'color': colors['success'], 'margin': '0'}),
        ], style={'backgroundColor': 'white', 'padding': '20px', 'borderRadius': '10px', 
                 'width': '23%', 'display': 'inline-block', 'marginRight': '2%', 'textAlign': 'center'}),
        
        # Card 4
        html.Div([
            html.H4('Error Rate', style={'color': colors['text'], 'fontSize': '14px', 'marginBottom': '5px'}),
            html.H2(f'{error_rate:.1f}%', style={'color': colors['danger'], 'margin': '0'}),
        ], style={'backgroundColor': 'white', 'padding': '20px', 'borderRadius': '10px', 
                 'width': '23%', 'display': 'inline-block', 'textAlign': 'center'}),
    ])
    
    # Chart 1: Hourly Traffic
    hourly_data = filtered_df.groupby('hour').size().reset_index(name='requests')
    fig_hourly = px.line(hourly_data, x='hour', y='requests', markers=True,
                         title='📈 Hourly Traffic Pattern')
    fig_hourly.update_traces(line_color=colors['primary'], marker_size=8)
    fig_hourly.update_layout(paper_bgcolor='white', plot_bgcolor='#f8f9fa')
    
    # Chart 2: Status Codes
    status_data = filtered_df['status'].value_counts().reset_index()
    status_data.columns = ['status', 'count']
    fig_status = px.pie(status_data, values='count', names='status',
                        title='🥧 Status Code Distribution')
    fig_status.update_layout(paper_bgcolor='white')
    
    # Chart 3: Top URLs
    top_urls = filtered_df['endpoint'].value_counts().head(10).reset_index()
    top_urls.columns = ['endpoint', 'count']
    fig_urls = px.bar(top_urls, x='count', y='endpoint', orientation='h',
                      title='🔗 Top 10 URLs', color='count', color_continuous_scale='Blues')
    fig_urls.update_layout(paper_bgcolor='white', plot_bgcolor='#f8f9fa', showlegend=False)
    
    # Chart 4: Top IPs
    top_ips = filtered_df['ip'].value_counts().head(10).reset_index()
    top_ips.columns = ['ip', 'count']
    fig_ips = px.bar(top_ips, x='count', y='ip', orientation='h',
                     title='🌐 Top 10 IPs', color='count', color_continuous_scale='Reds')
    fig_ips.update_layout(paper_bgcolor='white', plot_bgcolor='#f8f9fa', showlegend=False)
    
    # Chart 5: Heatmap
    heatmap_data = filtered_df.groupby(['date', 'hour']).size().reset_index(name='requests')
    pivot_data = heatmap_data.pivot(index='hour', columns='date', values='requests').fillna(0)
    fig_heatmap = go.Figure(data=go.Heatmap(
        z=pivot_data.values,
        x=[str(d) for d in pivot_data.columns],
        y=pivot_data.index,
        colorscale='YlOrRd',
        colorbar=dict(title="Requests")
    ))
    fig_heatmap.update_layout(title='🔥 Request Heatmap: Hour vs Date',
                             paper_bgcolor='white', height=400)
    
    # Data Table
    recent_data = filtered_df.head(50)[['ip', 'datetime', 'method', 'endpoint', 'status']].copy()
    recent_data['datetime'] = recent_data['datetime'].dt.strftime('%Y-%m-%d %H:%M:%S')
    
    data_table = dash_table.DataTable(
        data=recent_data.to_dict('records'),
        columns=[{'name': col, 'id': col} for col in recent_data.columns],
        style_cell={'textAlign': 'left', 'padding': '10px'},
        style_header={'backgroundColor': colors['primary'], 'color': 'white', 'fontWeight': 'bold'},
        style_data={'backgroundColor': 'white'},
        style_data_conditional=[
            {'if': {'filter_query': '{status} >= 400'}, 'backgroundColor': '#fee', 'color': colors['danger']}
        ],
        page_size=10,
    )
    
    return kpi_cards, fig_hourly, fig_status, fig_urls, fig_ips, fig_heatmap, data_table

if __name__ == '__main__':
    print("🚀 Starting Dashboard on http://127.0.0.1:8050")
    app.run(debug=True, host='0.0.0.0', port=8050)