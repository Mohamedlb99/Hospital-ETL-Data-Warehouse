import pandas  as pd
import logging
from urllib.parse import quote_plus
from  sqlalchemy import create_engine


logging.basicConfig(
    filename ="Hospital_etl_project/log/load.log",
    filemode = "w",
    level =  logging.INFO,
    format= "%(asctime)s - %(message)s - %(levelname)s"
)

## make connection string detail (description configuraion in string )
connection_string = (
    "DRIVER={ODBC Driver 18 for SQL Server};"
    "SERVER=PERCY\\SQLEXPRESS;"
    "DATABASE=Hospital_ETL_DWH;"
    "Trusted_Connection=yes;"
    "TrustServerCertificate=yes;"
)
logging.info("connection_string: has been made successfull ")

# 
parm = quote_plus(connection_string)
#create engine
engine = create_engine(
    f"mssql+pyodbc://?odbc_connect={parm}"
)

## connect to the sql server

with engine.connect() as conn:
        logging.info("Connected successfully")

# read patient data from cleaned csv file 
df_patient_csv = pd.read_csv(r"Hospital_etl_project/data/patients_cleaned.csv")
logging.info("Patients: load cleaned file successfully from csv file")
#rename he column which is need to be changed to be same as DimPatients
df_patient_csv.rename(columns={
       "maritalStatus" : "marital_status",
       "birthDate" : "birth_date"
},
inplace= True
)

# read data from gold.DimPatients
df_patient_sql = pd.read_sql(
       "SELECT * FROM gold.DimPatients;",
       con= engine
)
logging.info("Patients: load cleaned file successfully from Data base ")
# to load only new data 
df_new_patients = df_patient_csv[~df_patient_csv["patient_id"].isin(df_patient_sql["patient_id"])]
logging.info(f"New Patients to load: {len(df_new_patients)}")
if len(df_new_patients) > 0:
    try:
            df_new_patients.to_sql(
                    name="DimPatients",
                    schema='gold',
                    con = engine,
                    if_exists= "append",
                    index= False
            )
            logging.info(f"Patients: load Patients data in sql Server is successfull")
    except Exception as e:
        logging.error(f"Faild to load Patients data in sql Server : {e}")  
else:              
    logging.info("Patients: no new records to load")
# laod encounter cleaned file as a data frame
df_encounter_csv = pd.read_csv(r"Hospital_etl_project/data/encounters_cleaned.csv")
logging.info("Encounters: load cleaned file successfully from csv file ")

# load encounter data from data base to compare it with the data in the csv file
df_encounter_sql = pd.read_sql(
       "SELECT * FROM gold.FactEncounters;",
       con= engine
)
logging.info("Encounters: load cleaned file successfully from Data base ")
# create data frame to (patient_id, patient_key) to know all patient_key and connect it with the patient_id the encounter
df_patient_keys = pd.read_sql(
    "SELECT patient_id, patient_key FROM gold.DimPatients",
    con=engine
)

# merage df_patient_keys and df_encounter_csv on paitent_id 
df_encounter_csv=df_encounter_csv.merge(
       df_patient_keys,
       on= "patient_id",
       how= "left",    
)

# print(df_encounter_csv["patient_key"].isna().sum())
# print(df_encounter_csv.columns.tolist())
# remove encounder["patient_id"] no colunm need in the tables FactEncounters
df_encounter_csv.drop(columns=["patient_id"],inplace =True)
#re order the column in csv file
df_encounter_csv = df_encounter_csv[
    [
        "encounter_id",
        "patient_key",
        "visit_reason",
        "doctor_name",
        "start_time",
        "end_time",
        "service_provider"
    ]
]

# create new encounters data fram only 
df_new_encounter = df_encounter_csv[~df_encounter_csv["encounter_id"].isin(df_encounter_sql["encounter_id"])]
logging.info(f"New encounters to load: {len(df_new_encounter)}")
# store data in the FactEncounters 
if len(df_new_encounter) > 0:
    try:
        df_new_encounter.to_sql(
                name= "FactEncounters",
                schema='gold',
                con= engine,
                if_exists= "append",
                index= False
        )
        logging.info("encounters : data frame is loaded successfully")
    except Exception as e:
        logging.exception("Encounter loading failed")
        raise  
else:
     logging.info("Encounters: no record loaded")   

## load conditions data file from csv

df_conditions_csv = pd.read_csv(r"Hospital_etl_project/data/conditions_cleaned.csv")   

logging.info("Conditions: load cleaned csv file ")
# load conditions data file from data base

df_conditions_sql = pd.read_sql(
     "SELECT * FROM gold.FactConditions",
     con= engine
)
logging.info("Conditions: load cleaned gold.FactConditions table in hospital data base ")

df_conditions_csv.rename(columns={
                    "clinicalStatus" : "clinical_status",
                    "verificationStatus":"Verification_status",
                    "category":"Category",
                    "onsetDateTime":"onset_datetime" ,
                    "abatementDateTime":"abatement_datetime",
                    "recordedDate":"recorded_date"   
}, inplace=True
)


df_encounter_key = pd.read_sql(
     "SELECT encounter_id, encounter_key FROM gold.FactEncounters;",
     con= engine
)


# merge Patient_key on condition data frame
df_conditions_csv = df_conditions_csv.merge(
     df_patient_keys,
     on='patient_id',
     how= "left",
     validate= "many_to_one")
logging.info("Conditions: data merged between conditions_csv and df_patient_keys")
# merge encounter_key on condition data frame
df_conditions_csv = df_conditions_csv.merge(
     df_encounter_key,
     on= "encounter_id",
     how= "left",
     validate= "many_to_one"
)
logging.info("Conditions: data merged between conditions_csv and df_encounter_key")

# drop patient_id, encounter_id from condition data frame
df_conditions_csv.drop(columns=["patient_id", "encounter_id"], inplace= True)
# load only new conditions data 
df_conditions_new = df_conditions_csv[~df_conditions_csv["condition_id"].isin(df_conditions_sql["condition_id"])]
logging.info("Conditions: data checked to collect new conditions row")
if len(df_conditions_new)> 0:
     df_conditions_new.to_sql(
          name="FactConditions",
          schema= 'gold',
          con= engine,
          if_exists= "append",
          index= False
     )
     logging.info("Conditions: new data have been loaded to the conditions table")
else:
     logging.info("Conditions: no data have been loaded to the conditions table")     

# load Observation.csv 
df_observation_csv = pd.read_csv(r"Hospital_etl_project/data/observations_cleaned.csv")
logging.info("Observation: load cleaned csv file")

#load observation from SQL Server
df_observation_sql = pd.read_sql(
     "SELECT * FROM gold.FactObservation",
     con= engine
)
logging.info("Observation: load from SQL SERVER ")



#MERAGE OBSERVATION WITH ENCOUNTER_KEY
df_observation_csv = df_observation_csv.merge(
     df_encounter_key,
     on = "encounter_id"
)
#MERAGE OBSERVATION WITH patient_KEY
df_observation_csv = df_observation_csv.merge(
     df_patient_keys,
     on = "patient_id"
)

# drop the columns does not found in the sql observation table
df_observation_csv.drop(columns=["encounter_id","patient_id"], inplace= True)

df_observation_csv.rename(
     columns = {
          "measurement_value":"measurment_value",
          "measurement_unit": "measurment_unit"
     },
     inplace=True
)
df_new_observation = df_observation_csv[~df_observation_csv["observation_id"].isin(df_observation_sql["observation_id"])]
observation_rows_no = len(df_new_observation)

print(len(df_observation_csv))

# print(type(df_new_observation.iloc[0]["measurment_value"]))
# print(df_new_observation.iloc[0]["measurment_value"])

# print(df_observation_csv["observation_name"].str.len().max())
if len(df_new_observation) > 0:
     df_new_observation.to_sql(
          name = "FactObservation",
          schema = "gold",
          con = engine,
          if_exists = "append",
          index = False
     )
     logging.info(f"Observation: {observation_rows_no} rows has been added to FactObservation table ") 
else:
     logging.info("Observation: no rows has been added to FactObservation table ")  
  
# print(df_observation_csv.columns.to_list())
# print(df_observation_sql.columns.to_list())
