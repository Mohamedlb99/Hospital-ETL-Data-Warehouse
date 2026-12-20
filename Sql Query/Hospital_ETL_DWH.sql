
-- 1. Create Database
CREATE DATABASE Hospital_ETL_DWH;

-- 2. Use Database
USE Hospital_ETL_DWH;

-- 3. Create Schema
CREATE SCHEMA gold;

-- 4. Create DimPatients
CREATE TABLE gold.DimPatients
(
    patient_key INT IDENTITY(1,1) PRIMARY KEY,
    patient_id VARCHAR(100) NOT NULL UNIQUE,

    first_name NVARCHAR(100),
    second_name NVARCHAR(100),
    last_name NVARCHAR(100),

    gender VARCHAR(20),
    city NVARCHAR(100),
    [state] NVARCHAR(100),
    country NVARCHAR(100),

    marital_status NVARCHAR(50),
    [language] NVARCHAR(100),
    birth_date DATE
);

-- 5. Create FactEncounters
CREATE TABLE gold.FactEncounters
(
    encounter_key INT IDENTITY(1,1) PRIMARY KEY,
    encounter_id VARCHAR(100) NOT NULL UNIQUE,

    patient_key INT NOT NULL,

    visit_reason NVARCHAR(500),
    doctor_name NVARCHAR(200),
    start_time DATETIME2,
    end_time DATETIME2,
    service_provider NVARCHAR(200),

    CONSTRAINT FK_FactEncounters_DimPatients
    FOREIGN KEY (patient_key)
    REFERENCES gold.DimPatients(patient_key)
);

-- 6. Create FactConditions
CREATE TABLE gold.FactConditions
(
    condition_key INT IDENTITY(1,1) PRIMARY KEY,
    condition_id VARCHAR(100) NOT NULL UNIQUE,

    patient_key INT NOT NULL,
    encounter_key INT NOT NULL,

    clinical_status NVARCHAR(50),
    Verification_status NVARCHAR(50),
    Category NVARCHAR(200),
    condition_name NVARCHAR(500),

    onset_datetime DATETIME2,
    abatement_datetime DATETIME2,
    recorded_date DATETIME2,

    CONSTRAINT FK_FactConditions_DimPatients
    FOREIGN KEY (patient_key)
    REFERENCES gold.DimPatients(patient_key),

    CONSTRAINT FK_FactConditions_FactEncounters
    FOREIGN KEY (encounter_key)
    REFERENCES gold.FactEncounters(encounter_key)
);

-- 7. Create FactObservation
CREATE TABLE gold.FactObservation
(
    observation_key INT IDENTITY(1,1) PRIMARY KEY,
    observation_id VARCHAR(100) NOT NULL,

    patient_key INT NOT NULL,
    encounter_key INT NOT NULL,

    category NVARCHAR(200),
    observation_name NVARCHAR(500),

    measurment_value VARCHAR(200),
    measurment_unit NVARCHAR(100),

    CONSTRAINT FK_FactObservation_DimPatients
    FOREIGN KEY (patient_key)
    REFERENCES gold.DimPatients(patient_key),

    CONSTRAINT FK_FactObservation_FactEncounters
    FOREIGN KEY (encounter_key)
    REFERENCES gold.FactEncounters(encounter_key)
);
