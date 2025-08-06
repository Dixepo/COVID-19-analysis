import sqlite3
import pandas as pd
import json
from datetime import datetime
import os

class CovidDataLoader:
    def __init__(self, db_path="data/covid_data.db"):
        self.db_path = db_path
        # Ensure data directory exists
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.init_database()
    
    def init_database(self):
        """Initialize database with required tables"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Create global_stats table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS global_stats (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        total_cases INTEGER,
                        total_deaths INTEGER,
                        total_recovered INTEGER,
                        active_cases INTEGER,
                        critical_cases INTEGER,
                        total_tests INTEGER,
                        affected_countries INTEGER,
                        death_rate REAL,
                        recovery_rate REAL,
                        last_updated DATETIME,
                        extracted_at DATETIME
                    )
                ''')
                
                # Create country_stats table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS country_stats (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        country TEXT NOT NULL,
                        continent TEXT,
                        cases INTEGER,
                        deaths INTEGER,
                        recovered INTEGER,
                        active INTEGER,
                        critical INTEGER,
                        population INTEGER,
                        death_rate REAL,
                        recovery_rate REAL,
                        cases_per_100k REAL,
                        deaths_per_100k REAL,
                        risk_category TEXT,
                        last_updated DATETIME,
                        extracted_at DATETIME
                    )
                ''')
                
                # Create summary_stats table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS summary_stats (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        stat_type TEXT,
                        stat_data TEXT,
                        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                conn.commit()
                print("✅ Database initialized successfully")
        
        except Exception as e:
            print(f"❌ Error initializing database: {e}")
    
    def load_global_data(self, global_data):
        """Load global statistics into database"""
        if not global_data:
            return False
        
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT INTO global_stats 
                    (total_cases, total_deaths, total_recovered, active_cases, 
                     critical_cases, total_tests, affected_countries, death_rate, 
                     recovery_rate, last_updated, extracted_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    global_data['total_cases'],
                    global_data['total_deaths'],
                    global_data['total_recovered'],
                    global_data['active_cases'],
                    global_data['critical_cases'],
                    global_data['total_tests'],
                    global_data['affected_countries'],
                    global_data['death_rate'],
                    global_data['recovery_rate'],
                    global_data['last_updated'],
                    global_data['extracted_at']
                ))
                
                conn.commit()
                print("✅ Global data loaded successfully")
                return True
        
        except Exception as e:
            print(f"❌ Error loading global data: {e}")
            return False
    
    def load_country_data(self, country_data):
        """Load country statistics into database"""
        if not country_data:
            return False
        
        try:
            with sqlite3.connect(self.db_path) as conn:
                # Convert to DataFrame for easier bulk insert
                df = pd.DataFrame(country_data)
                
                # Select columns that match our table schema
                columns_to_insert = [
                    'country', 'continent', 'cases', 'deaths', 'recovered', 
                    'active', 'critical', 'population', 'death_rate', 
                    'recovery_rate', 'cases_per_100k', 'deaths_per_100k', 
                    'risk_category', 'last_updated', 'extracted_at'
                ]
                
                # Only use columns that exist in the DataFrame
                available_columns = [col for col in columns_to_insert if col in df.columns]
                df_to_insert = df[available_columns]
                
                # Convert risk_category to string if it exists
                if 'risk_category' in df_to_insert.columns:
                    df_to_insert['risk_category'] = df_to_insert['risk_category'].astype(str)
                
                # Insert data
                df_to_insert.to_sql('country_stats', conn, if_exists='append', index=False)
                
                print(f"✅ Country data loaded: {len(df_to_insert)} records")
                return True
        
        except Exception as e:
            print(f"❌ Error loading country data: {e}")
            return False
    
    def load_summary_stats(self, summary_data):
        """Load summary statistics into database"""
        if not summary_data:
            return False
        
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Store different types of summary data
                summary_items = [
                    ('total_countries', json.dumps(summary_data.get('total_countries'))),
                    ('continents', json.dumps(summary_data.get('continents'))),
                    ('top_5_cases', json.dumps(summary_data.get('top_5_cases', []))),
                    ('top_5_deaths', json.dumps(summary_data.get('top_5_deaths', []))),
                    ('by_continent', json.dumps(summary_data.get('by_continent', {}))),
                    ('risk_distribution', json.dumps(summary_data.get('risk_distribution', {})))
                ]
                
                for stat_type, stat_data in summary_items:
                    cursor.execute('''
                        INSERT INTO summary_stats (stat_type, stat_data)
                        VALUES (?, ?)
                    ''', (stat_type, stat_data))
                
                conn.commit()
                print("✅ Summary statistics loaded successfully")
                return True
        
        except Exception as e:
            print(f"❌ Error loading summary stats: {e}")
            return False
    
    def get_data_summary(self):
        """Get summary of data in database"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Count records in each table
                cursor.execute("SELECT COUNT(*) FROM global_stats")
                global_count = cursor.fetchone()[0]
                
                cursor.execute("SELECT COUNT(*) FROM country_stats")
                country_count = cursor.fetchone()[0]
                
                cursor.execute("SELECT COUNT(*) FROM summary_stats")
                summary_count = cursor.fetchone()[0]
                
                # Get latest extraction time
                cursor.execute('''
                    SELECT MAX(extracted_at) FROM country_stats
                ''')
                latest_extraction = cursor.fetchone()[0]
                
                summary = {
                    'global_records': global_count,
                    'country_records': country_count,
                    'summary_records': summary_count,
                    'latest_extraction': latest_extraction,
                    'database_path': self.db_path
                }
                
                return summary
        
        except Exception as e:
            print(f"❌ Error getting data summary: {e}")
            return None
    
    def query_top_countries(self, metric='cases', limit=10):
        """Query top countries by specified metric"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                query = f'''
                    SELECT country, continent, {metric}, extracted_at
                    FROM country_stats 
                    WHERE extracted_at = (SELECT MAX(extracted_at) FROM country_stats)
                    ORDER BY {metric} DESC 
                    LIMIT ?
                '''
                
                df = pd.read_sql_query(query, conn, params=(limit,))
                return df.to_dict('records')
        
        except Exception as e:
            print(f"❌ Error querying top countries: {e}")
            return None
    
    def cleanup_old_data(self, days_to_keep=7):
        """Remove data older than specified days"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Calculate cutoff date
                cutoff_date = (datetime.now() - pd.Timedelta(days=days_to_keep)).isoformat()
                
                # Clean old records
                tables = ['global_stats', 'country_stats', 'summary_stats']
                for table in tables:
                    if table == 'summary_stats':
                        cursor.execute(f'DELETE FROM {table} WHERE created_at < ?', (cutoff_date,))
                    else:
                        cursor.execute(f'DELETE FROM {table} WHERE extracted_at < ?', (cutoff_date,))
                
                conn.commit()
                print(f"✅ Cleaned data older than {days_to_keep} days")
                return True
        
        except Exception as e:
            print(f"❌ Error cleaning old data: {e}")
            return False

if __name__ == "__main__":
    # Test the loader
    from extract import CovidDataExtractor
    from transform import CovidDataTransformer
    
    print("🔄 Testing Complete ETL Pipeline...")
    
    # Extract
    extractor = CovidDataExtractor()
    global_data = extractor.extract_global_data()
    country_data = extractor.extract_country_data()
    
    # Transform
    transformer = CovidDataTransformer()
    transformed_global = transformer.transform_global_data(global_data)
    transformed_countries = transformer.transform_country_data(country_data)
    summary_stats = transformer.generate_summary_stats(transformed_countries)
    
    # Load
    loader = CovidDataLoader()
    
    # Load all data
    loader.load_global_data(transformed_global)
    loader.load_country_data(transformed_countries)
    loader.load_summary_stats(summary_stats)
    
    # Get summary
    db_summary = loader.get_data_summary()
    if db_summary:
        print(f"\n📊 Database Summary:")
        print(json.dumps(db_summary, indent=2))
    
    # Query top countries by cases
    top_countries = loader.query_top_countries('cases', 5)
    if top_countries:
        print(f"\n🏆 Top 5 Countries by Cases:")
        print(json.dumps(top_countries, indent=2, default=str))