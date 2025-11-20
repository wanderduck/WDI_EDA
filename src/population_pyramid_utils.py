"""
Population pyramid visualization utilities for World Development Indicators data.
Based on template from amandaiglesiasmoreno/population_pyramid repository.
"""

import pandas as pd
import plotly.graph_objects as go
import base64
import math
from typing import Optional


def transform_wdi_to_pyramid_format(country_pop_df, top_n=10, year=2024):
    """
    Transform WDI population data to pyramid format.

    Parameters:
    -----------
    country_pop_df : pd.DataFrame
        DataFrame from WDI with population indicators by country and year
    top_n : int
        Number of top countries by population to include
    year : int
        Year to filter data for

    Returns:
    --------
    pd.DataFrame
        DataFrame with columns: Country, Age Group, Sex, Sex/Age Group Population
    """
    # Get top N countries by population for the specified year
    top_countries = country_pop_df[country_pop_df['Year'] == year].sort_values(
        by='Population, total', ascending=False, ignore_index=True
    ).head(top_n)

    # Define age groups
    age_groups = ['00-04', '05-09', '10-14', '15-19', '20-24', '25-29', '30-34',
                  '35-39', '40-44', '45-49', '50-54', '55-59', '60-64',
                  '65-69', '70-74', '75-79', '80+']

    # Initialize list to store all rows
    rows = []

    # Iterate through each country in top N
    for idx, row in top_countries.iterrows():
        country = row['Country']

        # Get total female and male populations
        female_total = row['Population, female']
        male_total = row['Population, male']

        # Skip if missing population data
        if pd.isna(female_total) or pd.isna(male_total):
            print(f"Warning: Skipping {country} - missing population data")
            continue

        # Process each age group
        for age_group in age_groups:
            # Construct column names based on actual DataFrame columns
            if age_group == '80+':
                female_col = 'Population ages 80 and above, female (% of female population)'
                male_col = 'Population ages 80 and above, male (% of male population)'
            else:
                female_col = f'Population ages {age_group}, female (% of female population)'
                male_col = f'Population ages {age_group}, male (% of male population)'

            # Check if columns exist
            if female_col not in row.index or male_col not in row.index:
                print(f"Warning: Age columns not found for {country}, {age_group}")
                continue

            # Calculate female population for this age group
            if pd.notna(row[female_col]) and pd.notna(female_total):
                female_pop = (row[female_col] / 100) * female_total
                rows.append({
                    'Country': country,
                    'Age Group': age_group,
                    'Sex': 'Female',
                    'Sex/Age Group Population': int(female_pop)
                })

            # Calculate male population for this age group
            if pd.notna(row[male_col]) and pd.notna(male_total):
                male_pop = (row[male_col] / 100) * male_total
                rows.append({
                    'Country': country,
                    'Age Group': age_group,
                    'Sex': 'Male',
                    'Sex/Age Group Population': int(male_pop)
                })

    # Create DataFrame from rows
    population_age_sex_df = pd.DataFrame(rows)

    print(f"\nTransformation complete!")
    print(f"Shape: {population_age_sex_df.shape}")
    print(f"Countries: {population_age_sex_df['Country'].nunique()}")

    return population_age_sex_df


def prepare_data_for_pyramid(df, country):
    """
    Prepare data for a specific country in the format needed for population pyramid.

    Parameters:
    -----------
    df : pd.DataFrame
        DataFrame with columns: Country, Age Group, Sex, Sex/Age Group Population
    country : str
        Country name to filter for

    Returns:
    --------
    pd.DataFrame
        Prepared DataFrame with columns: age_group, sex, value
    """
    # Filter for specific country
    country_data = df[df['Country'] == country].copy()

    # Rename columns to match expected format
    country_data = country_data.rename(columns={
        'Age Group': 'age_group',
        'Sex': 'sex',
        'Sex/Age Group Population': 'value'
    })

    # Ensure sex column is lowercase
    country_data['sex'] = country_data['sex'].str.lower()

    # Select only needed columns
    country_data = country_data[['age_group', 'sex', 'value']]

    # Replace NaN with 0 for plotting
    country_data['value'] = country_data['value'].fillna(0)

    return country_data


def create_traces(df, male_color="#4A90E2", female_color="#FF69B4"):
    """
    Create Plotly traces for population pyramid.

    Parameters:
    -----------
    df : pd.DataFrame
        DataFrame with columns: age_group, sex, value
    male_color : str
        Hex color for male bars
    female_color : str
        Hex color for female bars

    Returns:
    --------
    go.Figure
        Plotly figure with bar traces
    """
    # Define age order for sorting
    age_order = [
        '00-04', '05-09', '10-14', '15-19', '20-24', '25-29', '30-34',
        '35-39', '40-44', '45-49', '50-54', '55-59', '60-64',
        '65-69', '70-74', '75-79', '80+'
    ]

    # Set categorical order
    df['age_group'] = pd.Categorical(df['age_group'], categories=age_order, ordered=True)
    df = df.sort_values(by="age_group")

    # Split by sex
    df_female = df[df['sex'] == 'female']
    df_male = df[df['sex'] == 'male']

    # Create figure
    fig = go.Figure()

    # Add female trace (right side)
    fig.add_trace(go.Bar(
        y=df_female['age_group'],
        x=df_female['value'],
        name='Female',
        orientation='h',
        marker=dict(color=female_color),
        hovertemplate='Female<br>Age: %{y}<br>Population: %{x:,.0f}<extra></extra>'
    ))

    # Add male trace (left side - negative values)
    fig.add_trace(go.Bar(
        y=df_male['age_group'],
        x=-df_male['value'],  # Negative to show on left
        name='Male',
        orientation='h',
        marker=dict(color=male_color),
        customdata=df_male['value'],  # Store actual positive values
        hovertemplate='Male<br>Age: %{y}<br>Population: %{customdata:,.0f}<extra></extra>'
    ))

    return fig


def update_layout(fig, df, title):
    """
    Update figure layout for population pyramid.

    Parameters:
    -----------
    fig : go.Figure
        Plotly figure
    df : pd.DataFrame
        Data DataFrame
    title : str
        Chart title

    Returns:
    --------
    go.Figure
        Updated figure
    """
    # Calculate max value for symmetric axis
    max_value = df['value'].max()

    # Round up to nearest million for cleaner axis
    if max_value > 1000000:
        max_value = math.ceil(max_value / 1000000) * 1000000
    elif max_value > 100000:
        max_value = math.ceil(max_value / 100000) * 100000
    else:
        max_value = math.ceil(max_value / 10000) * 10000

    # Create tick values and labels
    tick_interval = max_value // 4
    tickvals = [-max_value, -tick_interval*2, 0, tick_interval*2, max_value]

    # Format tick labels (show as positive numbers in millions if large)
    if max_value >= 1000000:
        ticktext = [f'{abs(val/1000000):.0f}M' for val in tickvals]
    else:
        ticktext = [f'{abs(val/1000):.0f}K' for val in tickvals]

    fig.update_layout(
        title={
            'text': title,
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 18, 'family': 'Arial, sans-serif'}
        },
        width=900,
        height=700,
        xaxis=dict(
            title='Population',
            tickvals=tickvals,
            ticktext=ticktext,
            gridcolor='lightgray',
            showgrid=True
        ),
        yaxis=dict(
            title='Age Group',
            categoryorder='array',
            categoryarray=[
                '00-04', '05-09', '10-14', '15-19', '20-24', '25-29', '30-34',
                '35-39', '40-44', '45-49', '50-54', '55-59', '60-64',
                '65-69', '70-74', '75-79', '80+'
            ]
        ),
        barmode='overlay',
        bargap=0.1,
        template='plotly_white',
        font=dict(family='Arial, sans-serif'),
        showlegend=False,
        margin=dict(l=100, r=100, t=120, b=100)
    )

    return fig


def add_subtitle_footer(fig, subtitle_text, footer_text):
    """
    Add subtitle and footer annotations to figure.

    Parameters:
    -----------
    fig : go.Figure
        Plotly figure
    subtitle_text : str
        Subtitle text
    footer_text : str
        Footer text

    Returns:
    --------
    go.Figure
        Updated figure
    """
    annotations = []

    if subtitle_text:
        annotations.append(dict(
            x=0.5,
            y=1.05,
            xref='paper',
            yref='paper',
            text=subtitle_text,
            showarrow=False,
            font=dict(size=14, color='grey'),
            xanchor='center'
        ))

    if footer_text:
        annotations.append(dict(
            x=0,
            y=-0.15,
            xref='paper',
            yref='paper',
            text=footer_text,
            showarrow=False,
            font=dict(size=11, color='grey'),
            xanchor='left'
        ))

    fig.update_layout(annotations=annotations)
    return fig


def add_local_image_to_plot(fig, image_path, x, y, sizex, sizey):
    """
    Add local image to plot.

    Parameters:
    -----------
    fig : go.Figure
        Plotly figure
    image_path : str
        Path to image file
    x, y : float
        Position coordinates (0-1)
    sizex, sizey : float
        Size of image (0-1)

    Returns:
    --------
    go.Figure
        Updated figure
    """
    try:
        with open(image_path, "rb") as image_file:
            encoded_image = base64.b64encode(image_file.read()).decode('utf-8')

        # Determine image type from extension
        if image_path.endswith('.png'):
            image_type = 'png'
        elif image_path.endswith(('.jpg', '.jpeg')):
            image_type = 'jpeg'
        else:
            image_type = 'png'  # default

        image_data = f'data:image/{image_type};base64,{encoded_image}'

        fig.add_layout_image(
            dict(
                source=image_data,
                xref='paper',
                yref='paper',
                x=x,
                y=y,
                xanchor='center',
                yanchor='middle',
                sizex=sizex,
                sizey=sizey,
                layer='above'
            )
        )
    except FileNotFoundError:
        print(f"Warning: Image file not found: {image_path}")

    return fig


def plot_population_pyramid(df, title, subtitle=None, footer=None,
                           female_icon=None, male_icon=None,
                           show=True, save_html=None):
    """
    Create and display population pyramid.

    Parameters:
    -----------
    df : pd.DataFrame
        DataFrame with columns: age_group, sex, value
    title : str
        Chart title
    subtitle : str, optional
        Subtitle text
    footer : str, optional
        Footer text
    female_icon : str, optional
        Path to female icon image
    male_icon : str, optional
        Path to male icon image
    show : bool
        Whether to display the plot
    save_html : str, optional
        Path to save HTML file

    Returns:
    --------
    go.Figure
        Plotly figure object
    """
    # Create traces
    fig = create_traces(df)

    # Update layout
    fig = update_layout(fig, df, title)

    # Add subtitle and footer
    fig = add_subtitle_footer(fig, subtitle, footer)

    # Add gender icons
    if female_icon:
        fig = add_local_image_to_plot(fig, female_icon, x=0.85, y=0.9, sizex=0.08, sizey=0.08)

    if male_icon:
        fig = add_local_image_to_plot(fig, male_icon, x=0.15, y=0.9, sizex=0.08, sizey=0.08)

    # Save to HTML if specified
    if save_html:
        fig.write_html(save_html)
        print(f"Saved to {save_html}")

    # Show plot
    if show:
        fig.show()

    return fig


def create_all_country_pyramids(population_df, female_icon='images/girl.png',
                                male_icon='images/boy.png', save_dir='outputs'):
    """
    Create population pyramids for all countries in the DataFrame.

    Parameters:
    -----------
    population_df : pd.DataFrame
        DataFrame with columns: Country, Age Group, Sex, Sex/Age Group Population
    female_icon : str
        Path to female icon
    male_icon : str
        Path to male icon
    save_dir : str
        Directory to save HTML files

    Returns:
    --------
    dict
        Dictionary of country names to figure objects
    """
    import os

    # Create output directory if it doesn't exist
    if save_dir and not os.path.exists(save_dir):
        os.makedirs(save_dir)

    # Get unique countries
    countries = population_df['Country'].unique()

    # Store figures
    figures = {}

    for country in countries:
        print(f"Creating pyramid for {country}...")

        # Prepare data
        country_data = prepare_data_for_pyramid(population_df, country)

        # Get total population for subtitle
        total_pop = country_data['value'].sum()

        # Create title and subtitle
        title = f"Population Pyramid: {country} (2024)"
        subtitle = f"Total Population: {total_pop:,.0f}"
        footer = "Source: World Bank World Development Indicators (2024)"

        # Create save path
        save_path = None
        if save_dir:
            save_path = os.path.join(save_dir, f'pyramid_{country.replace(" ", "_").lower()}.html')

        # Create pyramid
        fig = plot_population_pyramid(
            df=country_data,
            title=title,
            subtitle=subtitle,
            footer=footer,
            female_icon=female_icon,
            male_icon=male_icon,
            show=False,  # Don't show each one individually
            save_html=save_path
        )

        figures[country] = fig

    print(f"\nCreated {len(figures)} population pyramids")
    return figures