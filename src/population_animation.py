"""
Interactive Plotly Horizontal Bar Chart with Animation
Shows top 10 countries by population from 2000-2024
"""

import pandas as pd
import plotly.graph_objects as go
import numpy as np

# Load the data
print("Loading data...")
df = pd.read_csv('/home/wanderduck/000_Duckspace/WanderduckDevelopment/Ducks/WDI_EDA/data/WDI_population_2024-2000.csv')

# Clean the data - remove rows with missing population data
df = df.dropna(subset=['Population, total'])

# Get unique years and sort them
years = sorted(df['Year'].unique())
print(f"Years available: {min(years)} to {max(years)}")

# Calculate the global maximum population to fix the x-axis range
global_max_pop = df['Population, total'].max()
x_range = [0, global_max_pop * 1.05]  # Add 5% padding

# Create frames for animation
frames = []
for year in years:
    # Filter data for current year
    year_data = df[df['Year'] == year].copy()

    # Get top 10 countries by population for this year
    top_10 = year_data.nlargest(10, 'Population, total').sort_values('Population, total', ascending=True)

    # Create frame
    frame = go.Frame(
        data=[
            go.Bar(
                x=top_10['Population, total'],
                y=top_10['Country'],
                orientation='h',
                marker=dict(
                    color=top_10['Population, total'],
                    colorscale='Viridis',
                    showscale=True,
                    colorbar=dict(
                        title="Population",
                        tickformat=',',
                        x=1.15
                    )
                ),
                text=top_10['Population, total'],
                texttemplate='%{text:,.0f}',
                textposition='auto',
                hovertemplate='<b>%{y}</b><br>' +
                             'Population: %{x:,.0f}<br>' +
                             '<extra></extra>'
            )
        ],
        name=str(year),
        layout=go.Layout(
            title_text=f"Top 10 Countries by Population ({year})"
        )
    )
    frames.append(frame)

# Create initial figure with data from first year
initial_year = years[0]
initial_data = df[df['Year'] == initial_year].copy()
top_10_initial = initial_data.nlargest(10, 'Population, total').sort_values('Population, total', ascending=True)

# Create the figure
fig = go.Figure(
    data=[
        go.Bar(
            x=top_10_initial['Population, total'],
            y=top_10_initial['Country'],
            orientation='h',
            marker=dict(
                color=top_10_initial['Population, total'],
                colorscale='Viridis',
                showscale=True,
                colorbar=dict(
                    title="Population",
                    tickformat=',',
                    x=1.15
                )
            ),
            text=top_10_initial['Population, total'],
            texttemplate='%{text:,.0f}',
            textposition='auto',
            hovertemplate='<b>%{y}</b><br>' +
                         'Population: %{x:,.0f}<br>' +
                         '<extra></extra>'
        )
    ],
    frames=frames
)

# Create slider steps
slider_steps = []
for i, year in enumerate(years):
    step = dict(
        method="animate",
        args=[
            [str(year)],
            dict(
                mode="immediate",
                frame=dict(duration=500, redraw=True),
                transition=dict(duration=300)
            )
        ],
        label=str(year)
    )
    slider_steps.append(step)

# Update layout with slider and play button
fig.update_layout(
    title={
        'text': f"Top 10 Countries by Population ({initial_year}-{years[-1]})",
        'x': 0.5,
        'xanchor': 'center',
        'font': {'size': 24, 'family': 'Arial, sans-serif'}
    },
    xaxis=dict(
        title="Population",
        tickformat=',',
        range=x_range,
        fixedrange=False
    ),
    yaxis=dict(
        title="Country",
        automargin=True
    ),
    height=700,
    width=1200,
    showlegend=False,
    hovermode='closest',
    plot_bgcolor='rgba(240,240,240,0.5)',
    paper_bgcolor='white',
    font=dict(size=12),
    sliders=[dict(
        active=0,
        yanchor="top",
        y=-0.15,
        xanchor="left",
        currentvalue=dict(
            prefix="Year: ",
            visible=True,
            xanchor="center",
            font=dict(size=16)
        ),
        pad=dict(b=10, t=50),
        len=0.9,
        x=0.05,
        steps=slider_steps
    )],
    updatemenus=[dict(
        type="buttons",
        direction="left",
        x=0.05,
        y=-0.05,
        xanchor="left",
        yanchor="top",
        showactive=True,
        buttons=[
            dict(
                label="Play",
                method="animate",
                args=[
                    None,
                    dict(
                        frame=dict(duration=500, redraw=True),
                        fromcurrent=True,
                        transition=dict(duration=300, easing="linear")
                    )
                ]
            ),
            dict(
                label="Pause",
                method="animate",
                args=[
                    [None],
                    dict(
                        frame=dict(duration=0, redraw=False),
                        mode="immediate",
                        transition=dict(duration=0)
                    )
                ]
            )
        ]
    )]
)

# Add grid lines for better readability
fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='lightgray')
fig.update_yaxes(showgrid=False)

# Save the figure as an HTML file
output_file = '/home/wanderduck/000_Duckspace/WanderduckDevelopment/Ducks/WDI_EDA/population_top10_animation.html'
fig.write_html(output_file)

print(f"\nVisualization saved to: {output_file}")
print(f"Total years included: {len(years)}")
print(f"Animation frames: {len(frames)}")
print("\nTop 10 countries in 2024:")
top_2024 = df[df['Year'] == 2024].nlargest(10, 'Population, total')[['Country', 'Population, total']]
for idx, row in top_2024.iterrows():
    print(f"  {row['Country']}: {row['Population, total']:,.0f}")
