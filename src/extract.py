import requests
import json
from datetime import datetime
import pandas as pd

class CovidDataExtractor:
    def __init__(self):
        self.base_url = "https://disease.sh/v3/covid-19"
    
    def extract_global_data(self):
        """Extract global COVID-19 statistics"""
        try:
            response = requests.get(f"{self.base_url}/all")
            response.raise_for_status()
            data = response.json()
            
            # Add timestamp
            data['extracted_at'] = datetime.now().isoformat()
            
            print("✅ Global data extracted successfully")
            return data
        
        except requests.exceptions.RequestException as e:
            print(f"❌ Error extracting global data: {e}")
            return None
    
    def extract_country_data(self):
        """Extract country-wise COVID-19 statistics"""
        try:
            response = requests.get(f"{self.base_url}/countries")
            response.raise_for_status()
            data = response.json()
            
            # Add timestamp to each country record
            for country in data:
                country['extracted_at'] = datetime.now().isoformat()
            
            print(f"✅ Data for {len(data)} countries extracted successfully")
            return data
        
        except requests.exceptions.RequestException as e:
            print(f"❌ Error extracting country data: {e}")
            return None

if __name__ == "__main__":
    # Test the extractor
    extractor = CovidDataExtractor()
    
    # Test global data
    global_data = extractor.extract_global_data()
    if global_data:
        print("\nSample global data:")
        print(json.dumps(global_data, indent=2))
    
    # Test country data (first 3 countries only for testing)
    country_data = extractor.extract_country_data()
    if country_data:
        print(f"\nSample country data (first 3 countries):")
        print(json.dumps(country_data[:3], indent=2))