import schedule
import time
import logging
from datetime import datetime
import json
import argparse
import sys
import os

# Add src directory to path so we can import our modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from extract import CovidDataExtractor
from transform import CovidDataTransformer
from load import CovidDataLoader

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('covid_pipeline.log'),
        logging.StreamHandler()
    ]
)

class CovidDataPipeline:
    def __init__(self, db_path="data/covid_data.db"):
        self.extractor = CovidDataExtractor()
        self.transformer = CovidDataTransformer()
        self.loader = CovidDataLoader(db_path)
        self.logger = logging.getLogger(__name__)
    
    def run_etl_pipeline(self):
        """Run the complete ETL pipeline"""
        pipeline_start = datetime.now()
        self.logger.info("🚀 Starting COVID-19 Data Pipeline")
        
        try:
            # EXTRACT
            self.logger.info("📥 Starting data extraction...")
            global_data = self.extractor.extract_global_data()
            country_data = self.extractor.extract_country_data()
            
            if not global_data or not country_data:
                self.logger.error("❌ Data extraction failed")
                return False
            
            # TRANSFORM
            self.logger.info("🔄 Starting data transformation...")
            transformed_global = self.transformer.transform_global_data(global_data)
            transformed_countries = self.transformer.transform_country_data(country_data)
            summary_stats = self.transformer.generate_summary_stats(transformed_countries)
            
            if not transformed_global or not transformed_countries or not summary_stats:
                self.logger.error("❌ Data transformation failed")
                return False
            
            # LOAD
            self.logger.info("💾 Starting data loading...")
            success_global = self.loader.load_global_data(transformed_global)
            success_countries = self.loader.load_country_data(transformed_countries)
            success_summary = self.loader.load_summary_stats(summary_stats)
            
            if not all([success_global, success_countries, success_summary]):
                self.logger.error("❌ Data loading failed")
                return False
            
            # CLEANUP (keep only last 30 days of data)
            self.loader.cleanup_old_data(days_to_keep=30)
            
            # SUCCESS
            pipeline_end = datetime.now()
            duration = (pipeline_end - pipeline_start).total_seconds()
            
            self.logger.info(f"✅ Pipeline completed successfully in {duration:.2f} seconds")
            
            # Log summary
            db_summary = self.loader.get_data_summary()
            if db_summary:
                self.logger.info(f"📊 Database now contains: "
                               f"{db_summary['global_records']} global records, "
                               f"{db_summary['country_records']} country records")
            
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Pipeline failed with error: {e}")
            return False
    
    def get_pipeline_status(self):
        """Get current pipeline status and recent data"""
        try:
            db_summary = self.loader.get_data_summary()
            top_countries = self.loader.query_top_countries('cases', 5)
            
            status = {
                'database_summary': db_summary,
                'top_countries_by_cases': top_countries,
                'last_check': datetime.now().isoformat()
            }
            
            return status
        except Exception as e:
            self.logger.error(f"❌ Error getting pipeline status: {e}")
            return None

def run_scheduled_pipeline():
    """Function to run the pipeline on schedule"""
    pipeline = CovidDataPipeline()
    success = pipeline.run_etl_pipeline()
    
    if success:
        logging.info("✅ Scheduled pipeline run completed successfully")
    else:
        logging.error("❌ Scheduled pipeline run failed")

def main():
    parser = argparse.ArgumentParser(description='COVID-19 Data Pipeline')
    parser.add_argument('--mode', choices=['once', 'schedule', 'status'], 
                       default='once', help='Run mode')
    parser.add_argument('--interval', type=int, default=6, 
                       help='Hours between scheduled runs (default: 6)')
    
    args = parser.parse_args()
    
    pipeline = CovidDataPipeline()
    
    if args.mode == 'once':
        print("🔥 Running pipeline once...")
        success = pipeline.run_etl_pipeline()
        if success:
            status = pipeline.get_pipeline_status()
            if status:
                print("\n📊 Current Status:")
                print(json.dumps(status, indent=2, default=str))
        sys.exit(0 if success else 1)
    
    elif args.mode == 'status':
        print("📊 Getting pipeline status...")
        status = pipeline.get_pipeline_status()
        if status:
            print(json.dumps(status, indent=2, default=str))
        else:
            print("❌ Could not get pipeline status")
        sys.exit(0)
    
    elif args.mode == 'schedule':
        print(f"⏰ Starting scheduled pipeline (every {args.interval} hours)")
        print("Press Ctrl+C to stop...")
        
        # Schedule the pipeline
        schedule.every(args.interval).hours.do(run_scheduled_pipeline)
        
        # Run once immediately
        print("🚀 Running initial pipeline execution...")
        run_scheduled_pipeline()
        
        # Keep the scheduler running
        try:
            while True:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
        except KeyboardInterrupt:
            print("\n⛔ Stopping scheduled pipeline...")
            sys.exit(0)

if __name__ == "__main__":
    main()