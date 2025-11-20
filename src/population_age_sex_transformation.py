"""
Transform population data to show age group and sex breakdown for top 10 countries.
This script converts percentage-based age/sex data to actual population numbers.
"""

import pandas as pd
import numpy as np

def transform_population_age_sex(top_ten_pop, age_groups, sex):
    """
    Transform population data from wide format with percentages to long format with actual populations.

    Parameters:
    -----------
    top_ten_pop : pd.DataFrame
        DataFrame with top 10 countries by population, including percentage columns
    age_groups : list
        List of age group labels ['00-04', '05-09', ...]
    sex : list
        List of sex categories ['female', 'male']

    Returns:
    --------
    pd.DataFrame
        Transformed DataFrame with columns: Country, Age Group, Sex, Sex/Age Group Population
    """

    # Initialize list to store all rows
    rows = []

    # Iterate through each country
    for idx, row in top_ten_pop.iterrows():
        country = row['Country']

        # Get total female and male populations
        female_total = row['Population, female']
        male_total = row['Population, male']

        # Process each age group
        for age_group in age_groups:
            # Handle the 80+ special case
            if age_group == '80+':
                female_col = 'Population ages 80 and above, female (% of female population)'
                male_col = 'Population ages 80 and above, male (% of male population)'
            else:
                female_col = f'Population ages {age_group}, female (% of female population)'
                male_col = f'Population ages {age_group}, male (% of male population)'

            # Calculate female population for this age group
            if female_col in row.index and pd.notna(row[female_col]) and pd.notna(female_total):
                female_pop = (row[female_col] / 100) * female_total
                rows.append({
                    'Country': country,
                    'Age Group': age_group,
                    'Sex': 'Female',
                    'Sex/Age Group Population': int(female_pop)
                })
            else:
                # Handle missing data
                rows.append({
                    'Country': country,
                    'Age Group': age_group,
                    'Sex': 'Female',
                    'Sex/Age Group Population': np.nan
                })

            # Calculate male population for this age group
            if male_col in row.index and pd.notna(row[male_col]) and pd.notna(male_total):
                male_pop = (row[male_col] / 100) * male_total
                rows.append({
                    'Country': country,
                    'Age Group': age_group,
                    'Sex': 'Male',
                    'Sex/Age Group Population': int(male_pop)
                })
            else:
                # Handle missing data
                rows.append({
                    'Country': country,
                    'Age Group': age_group,
                    'Sex': 'Male',
                    'Sex/Age Group Population': np.nan
                })

    # Create DataFrame from rows
    result_df = pd.DataFrame(rows)

    # Sort by Country, Age Group (as they appear in the list), and Sex
    # Create a mapping for age group order
    age_order = {age: i for i, age in enumerate(age_groups)}
    result_df['age_order'] = result_df['Age Group'].map(age_order)
    result_df = result_df.sort_values(['Country', 'age_order', 'Sex'])
    result_df = result_df.drop('age_order', axis=1)
    result_df = result_df.reset_index(drop=True)

    return result_df


# Example usage in Jupyter notebook:
"""
# Load the data
country_pop_2024_2000 = pd.read_csv('data/WDI_population_2024-2000.csv')

# Get top 10 countries by population in 2024
top_ten_pop = country_pop_2024_2000[country_pop_2024_2000['Year'] == 2024].sort_values(
    by='Population, total',
    ascending=False,
    ignore_index=True
).head(10)

# Define age groups and sex categories
age_groups = [
    '00-04', '05-09', '10-14', '15-19', '20-24', '25-29', '30-34',
    '35-39', '40-44', '45-49', '50-54', '55-59', '60-64',
    '65-69', '70-74', '75-79', '80+'
]

sex = ['female', 'male']

# Transform the data
population_age_sex_df = transform_population_age_sex(top_ten_pop, age_groups, sex)

# Display the result
print(population_age_sex_df.head(20))

# Optional: Save to CSV
# population_age_sex_df.to_csv('data/top10_population_by_age_sex_2024.csv', index=False)
"""