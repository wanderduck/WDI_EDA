# Code to insert into Jupyter notebook for interactive population bar chart
# This code creates a horizontal bar chart with year slider showing top 10 countries by population

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Load the data if not already loaded
# country_pop_2024_2000 = pd.read_csv('data/WDI_population_2024-2000.csv')

# Prepare the data
df = country_pop_2024_2000[['Country', 'Year', 'Population, total']].copy()
df = df.dropna(subset=['Population, total'])

# Get unique years sorted
years = sorted(df['Year'].unique())

# Find the overall max population for consistent axis range
max_population = df['Population, total'].max()

# Create animation frames for each year
frames = []
for year in years:
    # Get data for this year
    year_data = df[df['Year'] == year].copy()

    # Get top 10 countries for this year
    top10 = year_data.nlargest(10, 'Population, total').sort_values('Population, total', ascending=True)

    # Create frame
    frame = go.Frame(
        data=[
            go.Bar(
                x=top10['Population, total'],
                y=top10['Country'],
                orientation='h',
                text=[f'{pop:,.0f}' for pop in top10['Population, total']],
                textposition='auto',
                marker=dict(
                    color=top10['Population, total'],
                    colorscale='Viridis',
                    cmin=0,
                    cmax=max_population,
                    showscale=True,
                    colorbar=dict(
                        title="Population",
                        thickness=15,
                        len=0.7,
                        x=1.02
                    )
                ),
                hovertemplate='<b>%{y}</b><br>Population: %{x:,.0f}<extra></extra>'
            )
        ],
        name=str(year),
        layout=go.Layout(
            title_text=f"Top 10 Countries by Population - {year}"
        )
    )
    frames.append(frame)

# Create initial data (first year)
initial_year = years[0]
initial_data = df[df['Year'] == initial_year].copy()
initial_top10 = initial_data.nlargest(10, 'Population, total').sort_values('Population, total', ascending=True)

# Create the figure with initial data
fig = go.Figure(
    data=[
        go.Bar(
            x=initial_top10['Population, total'],
            y=initial_top10['Country'],
            orientation='h',
            text=[f'{pop:,.0f}' for pop in initial_top10['Population, total']],
            textposition='auto',
            marker=dict(
                color=initial_top10['Population, total'],
                colorscale='Viridis',
                cmin=0,
                cmax=max_population,
                showscale=True,
                colorbar=dict(
                    title="Population",
                    thickness=15,
                    len=0.7,
                    x=1.02
                )
            ),
            hovertemplate='<b>%{y}</b><br>Population: %{x:,.0f}<extra></extra>'
        )
    ],
    frames=frames
)

# Update layout
fig.update_layout(
    title={
        'text': f"Top 10 Countries by Population - {initial_year}",
        'x': 0.5,
        'xanchor': 'center',
        'font': {'size': 20}
    },
    xaxis=dict(
        title="Population",
        range=[0, max_population * 1.1],  # Fixed range for all frames
        tickformat=',',
        gridcolor='lightgray',
        showgrid=True
    ),
    yaxis=dict(
        title="",
        tickfont={'size': 12},
        automargin=True
    ),
    height=600,
    margin=dict(l=150, r=100, t=80, b=80),
    plot_bgcolor='white',
    paper_bgcolor='white',
    font=dict(family="Arial, sans-serif"),

    # Animation settings
    updatemenus=[
        dict(
            type="buttons",
            showactive=True,
            x=0.05,
            y=-0.15,
            xanchor="left",
            yanchor="top",
            buttons=[
                dict(
                    label="▶ Play",
                    method="animate",
                    args=[None, {
                        "frame": {"duration": 500, "redraw": True},
                        "fromcurrent": True,
                        "transition": {"duration": 300, "easing": "quadratic-in-out"}
                    }]
                ),
                dict(
                    label="⏸ Pause",
                    method="animate",
                    args=[[None], {
                        "frame": {"duration": 0, "redraw": False},
                        "mode": "immediate",
                        "transition": {"duration": 0}
                    }]
                )
            ]
        )
    ],

    # Slider
    sliders=[{
        'active': 0,
        'steps': [
            {
                'args': [
                    [str(year)],
                    {
                        'frame': {'duration': 500, 'redraw': True},
                        'mode': 'immediate',
                        'transition': {'duration': 300}
                    }
                ],
                'label': str(year),
                'method': 'animate'
            }
            for year in years
        ],
        'x': 0.05,
        'len': 0.9,
        'xanchor': 'left',
        'y': -0.07,
        'yanchor': 'top',
        'transition': {'duration': 300, 'easing': 'cubic-in-out'},
        'currentvalue': {
            'font': {'size': 16},
            'prefix': 'Year: ',
            'visible': True,
            'xanchor': 'center'
        }
    }]
)

# Show the figure
fig.show()

# Optional: Save as HTML file
# fig.write_html("population_top10_interactive.html")