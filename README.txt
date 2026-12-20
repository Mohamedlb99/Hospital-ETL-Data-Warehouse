# Hospital ETL Data Warehouse

## Project Overview

This project is an ETL pipeline built to process healthcare data from Synthea using FHIR JSON files and load the cleaned data into a SQL Server Data Warehouse.

The main goal of this project is to build a complete ETL pipeline, starting from raw healthcare data extraction and ending with structured data stored in a relational database.

## Data Source

The project uses locally generated healthcare data from Synthea in FHIR JSON format.

The pipeline processes four types of resources:

- Patient
- Encounter
- Condition
- Observation

## ETL Process

The pipeline consists of three main stages:

### 1. Extract

Extracted the required resources from raw FHIR JSON files.

The extraction process focuses on:

- Reading FHIR Bundles and their entries.
- Extracting Patient, Encounter, Condition, and Observation resources.
- Selecting the required fields from each resource.
- Handling different FHIR structures during extraction.

### 2. Transform

Cleaned and prepared the extracted data using Python and Pandas.

The transformation process includes:

- Handling missing and invalid values.
- Removing duplicate records.
- Standardizing column names.
- Converting date and time fields into appropriate formats.
- Handling Observation components and measurement fields.
- Validating relationships between patients and encounters.
- Saving the cleaned data into CSV files.

### 3. Load

Loaded the cleaned CSV files into SQL Server using SQLAlchemy and Pandas.

Implemented incremental loading by checking source IDs against existing records before inserting new data.

Used primary and foreign keys to maintain relationships between the loaded tables.

## Data Warehouse Design

The Data Warehouse uses a relational design with four tables:

- **DimPatients:** Stores patient demographic information.
- **FactEncounters:** Stores patient encounter details, including visit reason, doctor, and encounter dates.
- **FactConditions:** Stores patient conditions and their related encounter information.
- **FactObservation:** Stores observations and measurement information associated with patients and encounters.

The tables are connected using Primary Keys and Foreign Keys to maintain data relationships.

## Data Validation

Implemented data quality checks during the extraction and transformation stages to verify the processed data.

These checks include:

- Checking for missing and blank values.
- Detecting duplicate records.
- Validating patient references in encounter records.
- Validating patient and encounter references in conditions and observations.
- Checking encounter start and end date consistency.
- Checking date and time formats.
- Validating required fields before loading.

## Logging

Implemented logging to track the ETL pipeline execution.

- Recorded extraction and loading operations.
- Captured errors during the ETL process.
- Stored log messages in log files.
- Used logs to monitor pipeline execution and troubleshoot issues.

## Technologies Used

- Python
- Pandas
- SQL Server
- SQLAlchemy
- FHIR JSON
- CSV

## Project Structure

```text
Hospital_etl_project/
│
├── data/
│   ├── raw/
│   │   └── synthea/
│   ├── patients_cleaned.csv
│   ├── encounters_cleaned.csv
│   ├── conditions_cleaned.csv
│   └── observations_cleaned.csv
│
├── Scripts/
│   ├── extract2.py
│   ├── profiling.py
│   ├── cleaning.py
│   ├── validation.py
│   └── load.py
│
├── Log/
│   ├── extract.log
│   └── load.log
│
└── SQL/
    ├── diagram.sql
    └── Hospital_ETL_DWH.sql
     
```

## How to Run

1. Install the required Python libraries.
2. Make sure SQL Server is installed and running.
3. Create the Hospital_ETL_DWH database and its tables using the SQL script.
4. Configure the SQL Server connection in load.py.
5. Place the raw Synthea FHIR JSON files in the data/raw/synthea directory.
6. Run extract2.py to extract, clean, and prepare the data.
7. Run load.py to load the cleaned data into SQL Server.

## What I Learned

Through this project, I gained practical experience working with healthcare data in FHIR JSON format.

I also practiced building ETL pipelines using Python and Pandas, handling complex JSON structures, performing data quality checks, designing relational database tables, managing primary and foreign key relationships, and implementing incremental loading into SQL Server.

This project helped me improve my understanding of how raw data is transformed into structured data ready for further analysis.