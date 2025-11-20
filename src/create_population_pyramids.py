"""
Create population pyramids for top 10 countries by population.
This script loads WDI data, transforms it, and creates interactive Plotly visualizations.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
from src.population_pyramid_utils import (
    transform_wdi_to_pyramid_format,
    prepare_data_for_pyramid,
    plot_population_pyramid,
    create_all_country_pyramids
)


def main():
    """
    Main function to create population pyramids for top 10 countries.
    """
    print("="*60)
    print("POPULATION PYRAMID GENERATOR")
    print("="*60)

    # Load the WDI population data
    data_path = '/home/wanderduck/000_Duckspace/WanderduckDevelopment/Ducks/WDI_EDA/data/WDI_population_2024-2000.csv'

    if not os.path.exists(data_path):
        print(f"Error: Data file not found at {data_path}")
        print("Please ensure the WDI population data is available.")
        return

    print(f"\n1. Loading data from {data_path}...")
    country_pop_df = pd.read_csv(data_path)
    print(f"   Loaded {len(country_pop_df)} rows")

    # Transform to pyramid format (top 10 countries, year 2024)
    print("\n2. Transforming data to pyramid format...")
    population_age_sex_df = transform_wdi_to_pyramid_format(
        country_pop_df,
        top_n=10,
        year=2024
    )

    # Path to icons
    female_icon = "images/girl.png"
    male_icon = "images/boy.png"

    # Check if icons exist
    if not os.path.exists(female_icon):
        print(f"\nWarning: Female icon not found at {female_icon}")
        female_icon = None
    if not os.path.exists(male_icon):
        print(f"Warning: Male icon not found at {male_icon}")
        male_icon = None

    # Create output directory
    output_dir = "outputs/population_pyramids"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"\n3. Created output directory: {output_dir}")
    else:
        print(f"\n3. Using output directory: {output_dir}")

    # Create pyramids for all countries
    print("\n4. Creating population pyramids...")
    figures = create_all_country_pyramids(
        population_df=population_age_sex_df,
        female_icon=female_icon,
        male_icon=male_icon,
        save_dir=output_dir
    )

    print("\n" + "="*60)
    print(f"SUCCESS! Created {len(figures)} population pyramids")
    print(f"Files saved to: {output_dir}/")
    print("="*60)

    return figures


# Code for Jupyter Notebook
jupyter_code = """
# ============================================
# POPULATION PYRAMID VISUALIZATION
# ============================================
# Run this code in your Jupyter notebook

import sys
import os
import pandas as pd

# Add src to path if running from notebook
if 'src' not in sys.path:
    sys.path.insert(0, 'src')

from population_pyramid_utils import (
    transform_wdi_to_pyramid_format,
    prepare_data_for_pyramid,
    plot_population_pyramid,
    create_all_country_pyramids
)

# Load the WDI population data
country_pop_2024_2000 = pd.read_csv('data/WDI_population_2024-2000.csv')

# Transform to pyramid format (top 10 countries for 2024)
population_age_sex_df = transform_wdi_to_pyramid_format(
    country_pop_2024_2000,
    top_n=10,
    year=2024
)

# Paths to gender icons
female_icon = "images/girl.png"
male_icon = "images/boy.png"

# Method 1: Create and display pyramids for all countries
# This will save each pyramid as an HTML file
figures = create_all_country_pyramids(
    population_df=population_age_sex_df,
    female_icon=female_icon,
    male_icon=male_icon,
    save_dir='outputs/pyramids'
)

print(f"Created {len(figures)} population pyramids")
print("Countries:", list(figures.keys()))

# Method 2: Create and display a single country pyramid interactively
# Choose a country to display
country_name = 'India'  # Change to any country from the top 10

# Prepare data for the specific country
country_data = prepare_data_for_pyramid(population_age_sex_df, country_name)

# Get total population for subtitle
total_pop = country_data['value'].sum()

# Create the pyramid
fig = plot_population_pyramid(
    df=country_data,
    title=f"Population Pyramid: {country_name} (2024)",
    subtitle=f"Total Population: {total_pop:,.0f}",
    footer="Source: World Bank World Development Indicators (2024)",
    female_icon=female_icon,
    male_icon=male_icon,
    show=True  # Display in notebook
)

# Method 3: Create a combined visualization showing all countries
# You can create a subplot figure with all pyramids
from plotly.subplots import make_subplots
import plotly.graph_objects as go

# Get unique countries
countries = population_age_sex_df['Country'].unique()[:4]  # Show first 4 for demo

# Create subplot figure
fig_combined = make_subplots(
    rows=2, cols=2,
    subplot_titles=[f"{country}" for country in countries],
    horizontal_spacing=0.15,
    vertical_spacing=0.15
)

# Add each country's pyramid to the subplot
for idx, country in enumerate(countries):
    row = idx // 2 + 1
    col = idx % 2 + 1

    # Prepare data
    country_data = prepare_data_for_pyramid(population_age_sex_df, country)

    # Sort by age group
    age_order = [
        '00-04', '05-09', '10-14', '15-19', '20-24', '25-29', '30-34',
        '35-39', '40-44', '45-49', '50-54', '55-59', '60-64',
        '65-69', '70-74', '75-79', '80+'
    ]
    country_data['age_group'] = pd.Categorical(country_data['age_group'],
                                               categories=age_order, ordered=True)
    country_data = country_data.sort_values('age_group')

    # Split by sex
    female_data = country_data[country_data['sex'] == 'female']
    male_data = country_data[country_data['sex'] == 'male']

    # Add traces
    fig_combined.add_trace(
        go.Bar(
            y=female_data['age_group'],
            x=female_data['value'],
            name=f'{country} Female',
            orientation='h',
            marker=dict(color='#FF69B4'),
            showlegend=False,
            hovertemplate='Female<br>Age: %{y}<br>Pop: %{x:,.0f}<extra></extra>'
        ),
        row=row, col=col
    )

    fig_combined.add_trace(
        go.Bar(
            y=male_data['age_group'],
            x=-male_data['value'],
            name=f'{country} Male',
            orientation='h',
            marker=dict(color='#4A90E2'),
            showlegend=False,
            customdata=male_data['value'],
            hovertemplate='Male<br>Age: %{y}<br>Pop: %{customdata:,.0f}<extra></extra>'
        ),
        row=row, col=col
    )

# Update layout
fig_combined.update_layout(
    title_text="Population Pyramids: Top Countries by Population (2024)",
    title_x=0.5,
    height=800,
    showlegend=False,
    barmode='overlay',
    template='plotly_white',
    font=dict(family='Arial, sans-serif')
)

# Update axes
for i in range(1, 5):
    # Format x-axis labels to show positive values
    fig_combined.update_xaxes(title_text="Population", row=(i-1)//2+1, col=(i-1)%2+1)
    fig_combined.update_yaxes(title_text="Age", row=(i-1)//2+1, col=(i-1)%2+1)

fig_combined.show()

# Optional: Save the combined figure
# fig_combined.write_html("outputs/combined_pyramids.html")
"""

if __name__ == "__main__":
    # Run the main function to create pyramids
    main()