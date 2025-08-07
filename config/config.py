# COVID-19 Data Pipeline Configuration

# API Configuration
API_CONFIG = {
    'base_url': 'https://disease.sh/v3/covid-19',
    'timeout': 30,
    'retry_attempts': 3,
    'retry_delay': 5  # seconds
}

# Database Configuration
DATABASE_CONFIG = {
    'path': 'data/covid_data.db',
    'backup_enabled': True,
    'backup_path': 'data/backups/',
    'cleanup_days': 30  # Keep data for 30 days
}

# Logging Configuration
LOGGING_CONFIG = {
    'level': 'INFO',
    'format': '%(asctime)s - %(levelname)s - %(message)s',
    'file_path': 'logs/covid_pipeline.log',
    'max_file_size': 10 * 1024 * 1024,  # 10MB
    'backup_count': 5
}

# Pipeline Configuration
PIPELINE_CONFIG = {
    'default_schedule_hours': 6,
    'max_countries': 250,  # Maximum countries to process
    'required_columns': [
        'country', 'continent', 'cases', 'deaths', 
        'recovered', 'active', 'population'
    ]
}

# Risk Categories
RISK_CATEGORIES = {
    'low': {'min': 0, 'max': 1000, 'color': 'green'},
    'medium': {'min': 1000, 'max': 5000, 'color': 'yellow'},
    'high': {'min': 5000, 'max': 10000, 'color': 'orange'},
    'very_high': {'min': 10000, 'max': float('inf'), 'color': 'red'}
}

# Email Alerts (for future enhancement)
EMAIL_CONFIG = {
    'enabled': False,
    'smtp_server': 'smtp.gmail.com',
    'smtp_port': 587,
    'sender_email': '',
    'sender_password': '',
    'recipients': []
}