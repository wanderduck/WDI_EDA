#!/usr/bin/env python3
"""
World Bank API Tutorial - Direct API and wbgapi Package Methods
This script demonstrates how to pull World Development Indicators data using the World Bank API
"""

import requests
import pandas as pd
import json
from typing import Dict, List, Optional
import time

# ============================================================================
# PART 1: DIRECT API APPROACH (No additional packages needed)
# ============================================================================

class WorldBankAPI:
    """Direct API wrapper for World Bank data"""

    BASE_URL = "https://api.worldbank.org/v2"

    def __init__(self):
        self.session = requests.Session()

    def get_indicators(self,
                      indicator: str,
                      countries: str = "all",
                      start_year: int = 1990,
                      end_year: int = 2024,
                      per_page: int = 10000) -> pd.DataFrame:
        """
        Fetch indicator data from World Bank API

        Parameters:
        -----------
        indicator : str
            Indicator code (e.g., 'SP.POP.TOTL' for population)
        countries : str
            Country codes separated by ; or 'all' for all countries
        start_year : int
            Start year for data
        end_year : int
            End year for data
        per_page : int
            Results per page (max 10000)

        Returns:
        --------
        pd.DataFrame : Data in pandas DataFrame format
        """

        # Construct API URL
        url = f"{self.BASE_URL}/country/{countries}/indicator/{indicator}"

        # Parameters
        params = {
            'format': 'json',
            'per_page': per_page,
            'date': f'{start_year}:{end_year}'
        }

        print(f"Fetching {indicator} data from {start_year} to {end_year}...")

        try:
            response = self.session.get(url, params=params)
            response.raise_for_status()

            data = response.json()

            # World Bank API returns [metadata, data]
            if len(data) > 1 and data[1]:
                df = pd.DataFrame(data[1])
                print(f"✓ Retrieved {len(df)} data points")
                return df
            else:
                print("No data returned")
                return pd.DataFrame()

        except Exception as e:
            print(f"Error fetching data: {e}")
            return pd.DataFrame()

    def get_indicator_metadata(self, indicator: str) -> Dict:
        """Get metadata for a specific indicator"""
        url = f"{self.BASE_URL}/indicator/{indicator}"
        params = {'format': 'json'}

        try:
            response = self.session.get(url, params=params)
            response.raise_for_status()
            data = response.json()

            if len(data) > 1 and data[1]:
                return data[1][0]
            return {}
        except Exception as e:
            print(f"Error fetching metadata: {e}")
            return {}

    def search_indicators(self, keyword: str) -> pd.DataFrame:
        """Search for indicators by keyword"""
        url = f"{self.BASE_URL}/indicator"
        params = {
            'format': 'json',
            'per_page': 100,
            'query': keyword
        }

        try:
            response = self.session.get(url, params=params)
            response.raise_for_status()
            data = response.json()

            if len(data) > 1 and data[1]:
                df = pd.DataFrame(data[1])
                return df[['id', 'name', 'source', 'sourceNote']]
            return pd.DataFrame()
        except Exception as e:
            print(f"Error searching indicators: {e}")
            return pd.DataFrame()

    def get_countries(self) -> pd.DataFrame:
        """Get list of all countries and regions"""
        url = f"{self.BASE_URL}/country"
        params = {'format': 'json', 'per_page': 500}

        try:
            response = self.session.get(url, params=params)
            response.raise_for_status()
            data = response.json()

            if len(data) > 1 and data[1]:
                df = pd.DataFrame(data[1])
                return df[['id', 'iso2Code', 'name', 'region', 'incomeLevel', 'capitalCity']]
            return pd.DataFrame()
        except Exception as e:
            print(f"Error fetching countries: {e}")
            return pd.DataFrame()


# ============================================================================
# PART 2: USING WBGAPI PACKAGE (Recommended approach)
# ============================================================================

def setup_wbgapi():
    """Install and setup wbgapi package"""
    print("\n" + "="*60)
    print("Setting up wbgapi (World Bank's official Python package)")
    print("="*60)

    try:
        import wbgapi as wb
        print("✓ wbgapi already installed")
    except ImportError:
        print("Installing wbgapi...")
        import subprocess
        subprocess.run(['pip', 'install', 'wbgapi'], check=True)
        import wbgapi as wb
        print("✓ wbgapi installed successfully")

    return wb


def wbgapi_examples():
    """Examples using the wbgapi package"""

    wb = setup_wbgapi()

    print("\n" + "="*60)
    print("WBGAPI Examples")
    print("="*60)

    # Example 1: Get population data for BRICS countries
    print("\n1. Fetching population data for BRICS countries (2015-2024):")
    try:
        data = wb.data.DataFrame(
            'SP.POP.TOTL',  # Population indicator
            economy=['BRA', 'RUS', 'IND', 'CHN', 'ZAF'],  # BRICS countries
            time=range(2015, 2025)  # Years
        )
        print(data)
    except Exception as e:
        print(f"Error: {e}")

    # Example 2: Search for education indicators
    print("\n2. Searching for education-related indicators:")
    try:
        education_indicators = wb.series.list(q='education expenditure')
        for indicator in list(education_indicators)[:5]:  # Show first 5
            print(f"  - {indicator['id']}: {indicator['value']}")
    except Exception as e:
        print(f"Error: {e}")

    # Example 3: Get multiple indicators at once
    print("\n3. Fetching multiple indicators for a single country:")
    try:
        indicators = [
            'SP.POP.TOTL',     # Population
            'NY.GDP.MKTP.CD',  # GDP
            'SE.XPD.TOTL.GD.ZS'  # Education expenditure (% of GDP)
        ]
        data = wb.data.DataFrame(
            indicators,
            economy='USA',
            time=range(2019, 2024)
        )
        print(data.T)  # Transpose for better readability
    except Exception as e:
        print(f"Error: {e}")

    # Example 4: Get all available databases
    print("\n4. Available World Bank databases:")
    try:
        databases = wb.source.list()
        for db in list(databases)[:10]:  # Show first 10
            print(f"  - {db['id']}: {db['value']}")
    except Exception as e:
        print(f"Error: {e}")

    return wb


# ============================================================================
# PART 3: PRACTICAL EXAMPLES - REBUILDING YOUR WDI DATASET
# ============================================================================

def rebuild_wdi_dataset():
    """
    Rebuild the WDI dataset that was potentially corrupted
    This fetches the same education expenditure indicator from your files
    """

    print("\n" + "="*60)
    print("Rebuilding WDI Dataset from API")
    print("="*60)

    api = WorldBankAPI()

    # The indicator from your corrupted files
    indicator = 'SE.XPD.CTOT.ZS'  # Current education expenditure

    # Get indicator metadata
    metadata = api.get_indicator_metadata(indicator)
    if metadata:
        print(f"\nIndicator: {metadata.get('name', 'Unknown')}")
        print(f"Source: {metadata.get('sourceNote', 'No description')[:200]}...")

    # Fetch data for all countries from 1990 to 2024
    df = api.get_indicators(
        indicator=indicator,
        countries='all',
        start_year=1990,
        end_year=2024,
        per_page=10000
    )

    if not df.empty:
        # Reshape the data to match your file format
        print("\nReshaping data to wide format...")

        # Clean up the dataframe
        df_clean = df[['country', 'countryiso3code', 'date', 'value']].copy()
        df_clean['date'] = df_clean['date'].astype(str)
        df_clean['value'] = pd.to_numeric(df_clean['value'], errors='coerce')

        # Pivot to wide format
        df_wide = df_clean.pivot_table(
            index=['country', 'countryiso3code'],
            columns='date',
            values='value'
        ).reset_index()

        # Rename columns to match WDI format
        df_wide.columns.name = None
        year_cols = [col for col in df_wide.columns if col.isdigit()]
        for col in year_cols:
            df_wide.rename(columns={col: f'{col} [YR{col}]'}, inplace=True)

        # Add indicator columns
        df_wide.insert(0, 'Series Code', indicator)
        df_wide.insert(0, 'Series Name', metadata.get('name', 'Unknown'))

        # Rename country columns
        df_wide.rename(columns={
            'country': 'Country Name',
            'countryiso3code': 'Country Code'
        }, inplace=True)

        print(f"\n✓ Data retrieved successfully!")
        print(f"  Shape: {df_wide.shape}")
        print(f"  Countries: {df_wide['Country Code'].nunique()}")
        print(f"  Years: {len(year_cols)}")

        # Save to CSV
        output_file = f'WDI_{indicator}_from_api.csv'
        df_wide.to_csv(output_file, index=False)
        print(f"\n✓ Saved to: {output_file}")

        # Display sample
        print("\nSample data (first 5 rows, selected columns):")
        display_cols = ['Series Name', 'Country Name', 'Country Code'] + \
                      [col for col in df_wide.columns if '2020' in col or '2024' in col]
        print(df_wide[display_cols].head())

        return df_wide

    return pd.DataFrame()


def fetch_multiple_indicators(indicators: List[str],
                             countries: Optional[List[str]] = None,
                             start_year: int = 1990,
                             end_year: int = 2024) -> pd.DataFrame:
    """
    Fetch multiple indicators and combine them into a single dataset

    Parameters:
    -----------
    indicators : List[str]
        List of indicator codes to fetch
    countries : List[str], optional
        List of country codes. If None, fetches all countries
    start_year : int
        Start year for data
    end_year : int
        End year for data

    Returns:
    --------
    pd.DataFrame : Combined dataset
    """

    api = WorldBankAPI()
    all_data = []

    countries_str = ';'.join(countries) if countries else 'all'

    for indicator in indicators:
        print(f"\nFetching {indicator}...")

        # Get metadata
        metadata = api.get_indicator_metadata(indicator)
        indicator_name = metadata.get('name', indicator)

        # Fetch data
        df = api.get_indicators(
            indicator=indicator,
            countries=countries_str,
            start_year=start_year,
            end_year=end_year
        )

        if not df.empty:
            # Add indicator information
            df['indicator_code'] = indicator
            df['indicator_name'] = indicator_name
            all_data.append(df)
            print(f"  ✓ Retrieved {len(df)} data points")
        else:
            print(f"  ✗ No data available")

        # Be nice to the API
        time.sleep(0.5)

    if all_data:
        # Combine all data
        combined = pd.concat(all_data, ignore_index=True)

        # Clean and reshape
        combined_clean = combined[[
            'indicator_name', 'indicator_code',
            'country', 'countryiso3code',
            'date', 'value'
        ]].copy()

        print(f"\n✓ Combined dataset: {len(combined_clean)} total data points")
        print(f"  Indicators: {combined_clean['indicator_code'].nunique()}")
        print(f"  Countries: {combined_clean['countryiso3code'].nunique()}")

        return combined_clean

    return pd.DataFrame()


# ============================================================================
# MAIN EXECUTION
# ============================================================================

if __name__ == "__main__":

    print("World Bank API Tutorial")
    print("="*60)

    # 1. Basic API usage
    print("\n1. BASIC API USAGE")
    print("-"*40)
    api = WorldBankAPI()

    # Search for education indicators
    print("\nSearching for education indicators...")
    education_indicators = api.search_indicators('education')
    if not education_indicators.empty:
        print(f"Found {len(education_indicators)} indicators")
        print("\nFirst 5 indicators:")
        print(education_indicators.head())

    # Get countries list
    print("\n\nFetching country list...")
    countries = api.get_countries()
    if not countries.empty:
        print(f"Found {len(countries)} countries/regions")
        print("\nSample countries:")
        print(countries.head())

    # 2. Rebuild the corrupted dataset
    print("\n\n2. REBUILDING YOUR WDI DATASET")
    print("-"*40)
    rebuilt_data = rebuild_wdi_dataset()

    # 3. Fetch multiple indicators example
    print("\n\n3. FETCHING MULTIPLE INDICATORS")
    print("-"*40)

    # Common WDI indicators
    common_indicators = [
        'SP.POP.TOTL',      # Population
        'NY.GDP.MKTP.CD',   # GDP (current US$)
        'SE.XPD.TOTL.GD.ZS', # Education expenditure (% of GDP)
        'SH.XPD.CHEX.GD.ZS', # Health expenditure (% of GDP)
        'IT.NET.USER.ZS'     # Internet users (% of population)
    ]

    # Fetch for specific countries (G7 as example)
    g7_countries = ['USA', 'GBR', 'FRA', 'DEU', 'ITA', 'CAN', 'JPN']

    print("\nFetching common WDI indicators for G7 countries (2019-2024)...")
    multi_data = fetch_multiple_indicators(
        indicators=common_indicators,
        countries=g7_countries,
        start_year=2019,
        end_year=2024
    )

    if not multi_data.empty:
        # Save the combined dataset
        multi_data.to_csv('WDI_multiple_indicators_g7.csv', index=False)
        print("\n✓ Saved to: WDI_multiple_indicators_g7.csv")

    # 4. Try wbgapi package (if available)
    print("\n\n4. WBGAPI PACKAGE EXAMPLES")
    print("-"*40)
    try:
        wb = wbgapi_examples()
    except Exception as e:
        print(f"wbgapi examples skipped: {e}")

    print("\n" + "="*60)
    print("Tutorial complete! Check the generated CSV files for your data.")
    print("="*60)