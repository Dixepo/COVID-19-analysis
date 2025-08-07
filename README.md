# COVID-19 Data Pipeline

A comprehensive ETL (Extract, Transform, Load) data engineering pipeline that collects, processes, and stores COVID-19 statistics from a public API.

## 🚀 Features

* **Automated Data Extraction** : Fetches real-time COVID-19 data from disease.sh API
* **Data Transformation** : Cleans, validates, and enriches data with calculated metrics
* **Database Storage** : Stores processed data in SQLite with proper schema design
* **Scheduling** : Automated pipeline execution with configurable intervals
* **Data Quality** : Handles missing values, data validation, and error handling
* **Historical Tracking** : Maintains historical data for trend analysis
* **Risk Classification** : Categorizes countries by risk levels based on case density

## 📁 Project Structure

```
covid-data-pipeline/
├── src/
│   ├── extract.py          # Data extraction from API
│   ├── transform.py        # Data cleaning and transformation
│   ├── load.py            # Database operations
│   └── main.py            # Pipeline orchestrator
├── config/
│   └── config.py          # Configuration settings
├── data/
│   └── covid_data.db      # SQLite database (auto-created)
├── requirements.txt       # Python dependencies
└── README.md             # Project documentation
```

## 🛠 Installation

1. **Clone the repository** :

```bash
git clone <your-repo-url>
cd covid-data-pipeline
```

2. **Create virtual environment** :

```bash
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac
```

3. **Install dependencies** :

```bash
pip install -r requirements.txt
```

## 📊 Database Schema

### Tables

1. **global_stats** : Global COVID-19 statistics
2. **country_stats** : Country-wise statistics with calculated metrics
3. **summary_stats** : Pre-calculated summary statistics

### Key Metrics Calculated

* Death Rate: (deaths/cases) × 100
* Recovery Rate: (recovered/cases) × 100
* Cases per 100k population
* Deaths per 100k population
* Risk category classification

## 🏃‍♂️ Usage

### Run Pipeline Once

```bash
python src/main.py --mode once
```

### Run on Schedule (every 6 hours)

```bash
python src/main.py --mode schedule --interval 6
```

### Check Pipeline Status

```bash
python src/main.py --mode status
```

### Test Individual Components

```bash
# Test extraction
python src/extract.py

# Test transformation
python src/transform.py

# Test complete ETL
python src/load.py
```

## 📈 Sample Outputs

### Top Countries by Cases

```json
[
  {
    "country": "USA",
    "continent": "North America",
    "cases": 111820082
  },
  {
    "country": "India", 
    "continent": "Asia",
    "cases": 45035393
  }
]
```

### Global Statistics

```json
{
  "total_cases": 704753890,
  "total_deaths": 7010681,
  "death_rate": 0.99,
  "recovery_rate": 95.87,
  "affected_countries": 231
}
```

## 🔧 Configuration

Edit `config/config.py` to customize:

* API settings and timeouts
* Database paths
* Logging configuration
* Pipeline schedules
* Risk category thresholds

## 🗃 Data Quality Features

* **Missing Value Handling** : Fills missing numeric values with 0
* **Data Type Validation** : Ensures proper data types for all fields
* **Duplicate Prevention** : Prevents duplicate entries
* **Data Cleanup** : Removes old data to maintain performance
* **Error Handling** : Comprehensive error handling and logging

## 🚦 Risk Categories

Countries are classified into risk levels based on cases per 100k population:

* **Low** : 0-1,000 cases per 100k
* **Medium** : 1,000-5,000 cases per 100k
* **High** : 5,000-10,000 cases per 100k
* **Very High** : 10,000+ cases per 100k

## 📝 Logging

Pipeline activities are logged to:

* Console output
* `covid_pipeline.log` file

Logs include:

* Pipeline execution status
* Error messages and stack traces
* Performance metrics
* Data processing statistics

## 🔮 Future Enhancements

* [ ] Add data visualization dashboard
* [ ] Implement email alerts for anomalies
* [ ] Add data export to CSV/JSON
* [ ] Integration with cloud databases (PostgreSQL, MySQL)
* [ ] Add unit tests and CI/CD pipeline
* [ ] Implement data backup strategies
* [ ] Add real-time monitoring and alerts

## 📊 Portfolio Impact

This project demonstrates:

1. **ETL Pipeline Design** : Complete extract-transform-load architecture
2. **Data Engineering** : Data cleaning, validation, and enrichment
3. **Database Design** : Proper schema design and optimization
4. **Automation** : Scheduled pipeline execution
5. **Error Handling** : Robust error handling and recovery
6. **Code Organization** : Modular, maintainable code structure
7. **Documentation** : Comprehensive project documentation
8. **Production Ready** : Logging, configuration, and monitoring

## 📜 License

This project is created for educational and portfolio purposes.

## 🤝 Contributing

This is a portfolio project, but suggestions for improvements are welcome!

---

 **Built by** : Mirshod Muhammedov

 **Date** : 08.07.

 **Technologies** : Python, SQLite, pandas, requests, schedule
