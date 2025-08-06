import pandas as pd
import numpy as np
from datetime import datetime
import json

class CovidDataTransformer:
    def __init__(self):
        self.required_columns = [
            'country', 'continent', 'cases', 'deaths', 'recovered', 
            'active', 'critical', 'population', 'extracted_at'
        ]
    
    def transform_global_data(self, global_data):
        """Transform global COVID-19 data"""
        if not global_data:
            return None
        
        try:
            # Create a clean global summary
            transformed = {
                'record_type': 'global',
                'total_cases': global_data.get('cases', 0),
                'total_deaths': global_data.get('deaths', 0),
                'total_recovered': global_data.get('recovered', 0),
                'active_cases': global_data.get('active', 0),
                'critical_cases': global_data.get('critical', 0),
                'total_tests': global_data.get('tests', 0),
                'affected_countries': global_data.get('affectedCountries', 0),
                'death_rate': round((global_data.get('deaths', 0) / global_data.get('cases', 1)) * 100, 2),
                'recovery_rate': round((global_data.get('recovered', 0) / global_data.get('cases', 1)) * 100, 2),
                'extracted_at': global_data.get('extracted_at'),
                'last_updated': datetime.fromtimestamp(global_data.get('updated', 0) / 1000).isoformat()
            }
            
            print("✅ Global data transformed successfully")
            return transformed
        
        except Exception as e:
            print(f"❌ Error transforming global data: {e}")
            return None
    
    def transform_country_data(self, country_data):
        """Transform country-wise COVID-19 data"""
        if not country_data:
            return None
        
        try:
            # Convert to DataFrame for easier processing
            df = pd.DataFrame(country_data)
            
            # Clean and standardize data
            df_clean = self._clean_country_data(df)
            
            # Add calculated metrics
            df_clean = self._add_calculated_metrics(df_clean)
            
            # Filter and select important columns
            df_final = self._select_final_columns(df_clean)
            
            print(f"✅ Country data transformed: {len(df_final)} countries processed")
            
            # Return as list of dictionaries
            return df_final.to_dict('records')
        
        except Exception as e:
            print(f"❌ Error transforming country data: {e}")
            return None
    
    def _clean_country_data(self, df):
        """Clean the country data"""
        # Handle missing values
        numeric_columns = ['cases', 'deaths', 'recovered', 'active', 'critical', 'population', 'tests']
        for col in numeric_columns:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
        
        # Clean country names
        df['country'] = df['country'].astype(str).str.strip()
        
        # Handle continent data
        df['continent'] = df['continent'].fillna('Unknown')
        
        # Convert timestamp
        df['last_updated'] = pd.to_datetime(df['updated'], unit='ms', errors='coerce')
        
        return df
    
    def _add_calculated_metrics(self, df):
        """Add calculated metrics"""
        # Death rate (deaths/cases * 100)
        df['death_rate'] = np.where(df['cases'] > 0, 
                                   round((df['deaths'] / df['cases']) * 100, 2), 0)
        
        # Recovery rate (recovered/cases * 100)
        df['recovery_rate'] = np.where(df['cases'] > 0,
                                      round((df['recovered'] / df['cases']) * 100, 2), 0)
        
        # Cases per 100k population
        df['cases_per_100k'] = np.where(df['population'] > 0,
                                       round((df['cases'] / df['population']) * 100000, 2), 0)
        
        # Deaths per 100k population
        df['deaths_per_100k'] = np.where(df['population'] > 0,
                                        round((df['deaths'] / df['population']) * 100000, 2), 0)
        
        # Risk category based on cases per 100k
        df['risk_category'] = pd.cut(df['cases_per_100k'], 
                                    bins=[0, 1000, 5000, 10000, float('inf')],
                                    labels=['Low', 'Medium', 'High', 'Very High'],
                                    include_lowest=True)
        
        return df
    
    def _select_final_columns(self, df):
        """Select and order final columns"""
        final_columns = [
            'country', 'continent', 'cases', 'deaths', 'recovered', 'active',
            'critical', 'population', 'death_rate', 'recovery_rate',
            'cases_per_100k', 'deaths_per_100k', 'risk_category',
            'last_updated', 'extracted_at'
        ]
        
        # Only select columns that exist in the dataframe
        available_columns = [col for col in final_columns if col in df.columns]
        
        return df[available_columns]
    
    def generate_summary_stats(self, country_data):
        """Generate summary statistics"""
        if not country_data:
            return None
        
        try:
            df = pd.DataFrame(country_data)
            
            summary = {
                'total_countries': len(df),
                'continents': df['continent'].nunique(),
                'top_5_cases': df.nlargest(5, 'cases')[['country', 'cases']].to_dict('records'),
                'top_5_deaths': df.nlargest(5, 'deaths')[['country', 'deaths']].to_dict('records'),
                'by_continent': df.groupby('continent').agg({
                    'cases': 'sum',
                    'deaths': 'sum',
                    'recovered': 'sum'
                }).to_dict('index'),
                'risk_distribution': df['risk_category'].value_counts().to_dict() if 'risk_category' in df.columns else {}
            }
            
            print("✅ Summary statistics generated")
            return summary
        
        except Exception as e:
            print(f"❌ Error generating summary stats: {e}")
            return None

if __name__ == "__main__":
    # Test the transformer
    from extract import CovidDataExtractor
    
    print("🔄 Testing Data Transformation...")
    
    # Extract data first
    extractor = CovidDataExtractor()
    global_data = extractor.extract_global_data()
    country_data = extractor.extract_country_data()
    
    # Transform data
    transformer = CovidDataTransformer()
    
    # Transform global data
    transformed_global = transformer.transform_global_data(global_data)
    if transformed_global:
        print("\n📊 Transformed Global Data:")
        print(json.dumps(transformed_global, indent=2))
    
    # Transform country data
    transformed_countries = transformer.transform_country_data(country_data)
    if transformed_countries:
        print(f"\n📊 Transformed Country Data Sample (first 3):")
        print(json.dumps(transformed_countries[:3], indent=2, default=str))
        
        # Generate summary
        summary = transformer.generate_summary_stats(transformed_countries)
        if summary:
            print(f"\n📈 Summary Statistics:")
            print(json.dumps(summary, indent=2, default=str))