import pandas as pd
import json, os, sys, logging
import profiling, cleaning, validation
logging.basicConfig(
    filename="Hospital_etl_project/Log/extarct.log",
    filemode='w',
    level=logging.INFO,
    format="%(asctime)s - %(message)s - %(levelname)s"
)

sys.stdout.reconfigure(encoding="utf-8")

resources_need = ['Patient', 'Condition', 'Observation', 'Encounter']
patients =   []
conditions =  []
Observations = []
encounters =  []
## main folder have all patient files
folder = 'Hospital_etl_project/data/raw/synthea'
for filename in os.listdir(folder):
    filebath = os.path.join(folder, filename)
    try:
        with open(filebath,'r',encoding= 'utf-8') as file:
            data = json.load(file)
            logging.info(f"{filename}: open json file")

        # patients data
        resources = data["entry"]   ##all entries
        encounter_count = 0
        observation_counter = 0
        patient_id = resources[0]['resource']['id']
        for entry in resources:
            resource = entry["resource"]  
            resource_type = resource["resourceType"]
            ### patient entry information data 
            # id = resource["id"]
            first_name = None
            second_name = None
            last_name = None
            city = None
            state= None 
            country = None
            gender = None 
            martial_state = None
            birth_date = None
            language = None
            patient_phone = None
            
            
            
############ cheak patient entry            
            if resource_type == resources_need[0]:
                extensions = resource["extension"]
                name  = resource["name"]
                telephone = resource["telecom"]
                gender = resource["gender"]
                birth_date = resource["birthDate"]
                martial_state = resource["maritalStatus"]["text"]
                language = resource["communication"][0]["language"]["text"]
                last_name = name[0]["family"] 
                first_name = name[0]["given"][0] 
                if len(name[0]["given"]) > 1:
                    second_name = name[0]["given"][1]
                patient_phone = telephone[0]["value"]
                for item in extensions:
                    if "valueAddress" in item:
                        city = item["valueAddress"]["city"]
                        state = item["valueAddress"]["state"]
                        country = item["valueAddress"]["country"]        
                patient = {
                            'patient_id': patient_id,
                            'first_name':first_name,
                            'second_name':second_name,
                            'last_name':last_name,
                            'gender': gender,
                            'city' : city,
                            'state' : state,
                            'country' : country,
                            'maritalStatus':martial_state,
                            'language' : language,
                            'birthDate':birth_date
                        } 
                patients.append(patient)
        #### cheak encounter entry        
            if resource_type == resources_need[3]: 
                ### enconter intial data
                encounter_id = None
                visit_reason = None
                doctor_name = None
                start_time = None
                End_time = None
                service_provider = None
                encounter_id = resource['id']
                doctor_name =resource["participant"][0]["individual"]["display"]
                start_time =  resource["period"]["start"]
                end_time =  resource["period"]["end"]
                service_provider =  resource["serviceProvider"]["display"]
                if "reasonCode" in resource:
                    visit_reason = resource["reasonCode"][0]["coding"][0]["display"]
                else:   
                    visit_reason = resource["type"][0]['text']    
                    
                encounter = {
                    'encounter_id': encounter_id,
                    'patient_id': patient_id,
                    'visit_reason': visit_reason,
                    'doctor_name' : doctor_name,
                    'start_time' : start_time,
                    'end_time' : end_time,
                    'service_provider' : service_provider
                }
                encounters.append(encounter)
            #cheak observations entry  
               
            if resource_type == resources_need[2]   :
            # Exclude PRAPARE observations (LOINC code 93025-5) because they are not relevant to the intended clinical analysis.        
                    if resource['code']['coding'][0]['code'] != "93025-5":    
                        ### observations intial value
                        measurement_value = []
                        measurement_unit = []
                        observation_id = resource['id']
                        encounter_id_Observation = resource['encounter']['reference'].split(':')
                        category = resource['category'][0]['coding'][0]['display']
                        observation_name = []
                        if category != "Social history":
                            if "valueQuantity" in resource :
                                observation_name = [resource['code']['text']]
                                measurement_value.append(float(resource["valueQuantity"]["value"]))   
                                measurement_unit.append(resource["valueQuantity"]["unit"])
                            elif "component" in resource:
                                codes = resource["component"]
                                for code in  codes:
                                    if "valueQuantity" not in code:
                                        continue  
                                    observation_name.append(code['code']['text'])
                                    measurement_value.append(float(code["valueQuantity"]["value"]))
                                    measurement_unit.append(code["valueQuantity"]["unit"]) 
                            elif "valueQuantity" not in resource:
                                continue          
                            Observation = {
                                'observation_id' : observation_id, 
                                'encounter_id' :encounter_id_Observation[2] , 
                                'patient_id' : patient_id,
                                'category' :category,
                                'observation_name': observation_name,
                                'measurement_value': measurement_value,
                                'measurement_unit': measurement_unit
                                            }
                            Observations.append(Observation)        
            if resource_type == resources_need[1]:
                ### condition intial value
                abatementDateTime = None
                onsetDateTime = None
                condition_id = resource['id']
                clinicalStatus = resource['clinicalStatus']['coding'][0]['code']
                verificationStatus = resource["verificationStatus"]['coding'][0]['code']
                category = resource["category"][0]['coding'][0]['display']
                condition_name =resource['code']['coding'][0]['display']
                encounter_id = resource['encounter']['reference'].split(':')
                if "onsetDateTime" in resource:
                    onsetDateTime = resource["onsetDateTime"]
                if 'abatementDateTime' in resource: 
                    abatementDateTime = resource["abatementDateTime"]
                recordedDate = resource["recordedDate"]

                condition = {
                    'condition_id': condition_id,
                    'patient_id':patient_id,
                    'encounter_id':encounter_id[2],
                    'clinicalStatus': clinicalStatus,
                    'verificationStatus':verificationStatus,
                    'category':category,
                    'condition_name': condition_name,
                    'onsetDateTime': onsetDateTime,
                    'abatementDateTime': abatementDateTime,
                    'recordedDate': recordedDate
                }
                conditions.append(condition)
    except FileNotFoundError as e:
        logging.exception(f"{filename} extraction failed")
    logging.info(f"{filename} : data extracted from json file and stored in suitable data frame")        
df_patients = pd.DataFrame(patients)  
df_encounters = pd.DataFrame(encounters)
df_observations = pd.DataFrame(Observations)
df_conditions = pd.DataFrame(conditions)


### copies of all data frames
copy_patients = df_patients.copy() 
copy_encounters = df_encounters.copy()
copy_observations = df_observations.copy()
copy_conditions = df_conditions.copy()

#######
# 1-patient profiling
#######
# 1- cheek missing values

patient_missing = profiling.missing_values(copy_patients).to_dict()

logging.info(f"Patients - profiling: missing values:\n{patient_missing}")

# 2- check "", "  " in strings

patient_blank_spaces , patient_empty_string = profiling.count_blank_string(copy_patients)
logging.info(f"patients - profiling: total string spaces in  {patient_blank_spaces} \nand patient_empty_string{patient_empty_string}")

## 3 - check total duplication in all data frame
patient_duplicated = profiling.cheek_duplication(copy_patients)
if patient_duplicated > 0:
    logging.warning(f"Patients - profiling: {patient_duplicated} duplicate rows found")
else :
    logging.info("Patients - profiling: No duplicate rows found")   
## 4 - check patients_id col dublication 
patient_id_duplication = profiling.check_unique_key(copy_patients, "patient_id") 

if patient_id_duplication > 0:
    logging.warning(f"Patients - profiling: patient_id column {patient_id_duplication} duplicate rows found")
else:
    logging.info("Patients - profiling: patient_id is unique")    

##4- check datatyps 
patients_dataType = profiling.check_datatypes(copy_patients)

logging.info(f"patients - profiling: {patients_dataType}")

##5- check value count (gender, maritalStatus)
patient_gender_count = profiling.check_value_distribution(copy_patients, 'gender')
patient_maritialStatus = profiling.check_value_distribution(copy_patients,"maritalStatus")

logging.info(f"patients - profiling : gender have {patient_gender_count} ")
logging.info(f"patients - profiling: maritalStatus have {patient_maritialStatus} ")

#### 
#2- patients cleaning
####

##1- convert birthdate column from str to datetime type
patient_date = ["birthDate"]
copy_patients = cleaning.convert_to_datetime(copy_patients, patient_date)
logging.info("patients - cleaning: convert birthdate column to datetime ")

##2- clean white space from all string colunms
copy_patients = cleaning.strip_whitespace(copy_patients)

logging.info("Patients - cleaning: whitespace trimmed from all string columns")

######
### 3- Patients validations
######

##1- check values in gender and matialStatus are in the values
gender_values = ['male','female']
check_patients_gender = validation.check_values(copy_patients, 'gender',gender_values )
if check_patients_gender:
    message_g = "All gender values are valid"
    logging.info(f"Patients-Validations: {message_g}")
else:
    message_g = " Unexpected gender values found"
    logging.warning(f"Patients-Validations: {message_g}")  
##2- check values in maritalStatus are valid or not
marital_values = ['Never Married', 'Married', 'Divorced', 'Widowed']    
check_patients_martial = validation.check_values(copy_patients,'maritalStatus', marital_values)
if check_patients_martial:
    message_m ="all martial values are valid"
    logging.info(f"Patients - Validations: {message_m}")
else:
    message_m = "Unexpected martial status values found" 
    logging.warning(f"Patients - Validations: {message_m}")
##3- validate that patients_id is unique
patient_id_is_string = validation.check_string(copy_patients, 'patient_id') 
if patient_id_is_string:
    patient_id_message = "all Patient_id values are string type"
    logging.info(f"Patients - validations: {patient_id_message}")
else:
    patient_id_message = "some Patient_id values are not string type"
    logging.warning(f"Patients - validations: {patient_id_message}")   

##4- validate that birthDate column is datetime type
birth_date_is_string = validation.check_Date(copy_patients, 'birthDate') 
if patient_id_is_string:
    birth_date_message = "all birthDate values are datetime type"
    logging.info(f"Patients - validations: {birth_date_message}")
else:
    birth_date_message = "some birthDate values are not datetime type"
    logging.warning(f"Patients - validations: {birth_date_message}")     
### copy_patients data frame is readey to load      
logging.info("Patients: DataFrame cleaned and validated successfully, ready for loading")

########
### encounters - Profiling
########
#1- check missing values 
encounters_missing_values = profiling.missing_values(copy_encounters).to_dict()
logging.info(f"Encounters - profiling: missing values: {encounters_missing_values}")

#2- check whitespace, "" 
encounters_whiteSpace_count, encounters_empty_string = profiling.count_blank_string(copy_encounters)
logging.info(f"Encounters - profiling: total white space in: {encounters_whiteSpace_count}\n total empty string in {encounters_empty_string} ")

#3 -check duplications in encounters
encounters_duplication_counter = profiling.cheek_duplication(copy_encounters)
if encounters_duplication_counter > 0:
    encounters_dupications_message = f"Encounters have {encounters_duplication_counter} total duplicated rows "
    logging.warning(f"Encouners - profiling: {encounters_dupications_message}")
else:
    encounters_dupications_message = "all rows doesnt have any duplication rows"  
    logging.info(f"encounter - profiling: {encounters_dupications_message}")

#4- check encounters_id is unique 
encounter_id_unique = profiling.check_unique_key(copy_encounters, 'encounter_id')
if encounter_id_unique == 0:
    message_id_unique = 'Encounter_ids are not duplicated '
    logging.info(f"Encounter - profiling: {message_id_unique}")
else:    
    message_id_unique = 'Encounter_ids have duplicated values'
    logging.warning(f"Encounter - profiling: {message_id_unique}")
# 5- check data types of encounter  
encounter_check_dateTypes = profiling.check_datatypes(copy_encounters)
logging.info(f'Encounters - profiling: Encounters data types are {encounter_check_dateTypes}')

logging.info("Encounters - profiling: all profiling function are checked")

####
# 2- encounters - cleaning
####
#1- trim white space from string
copy_encounters = cleaning.strip_whitespace(copy_encounters)
logging.info("Encounters - cleaning: all white spaces in string values are removed from encounters data frame ")

#2- change start, end column to datetime date
encounter_date_colmns = ['start_time','end_time']  
copy_encounters = cleaning.convert_to_datetimeutc(copy_encounters, encounter_date_colmns)

logging.info(f"Encounters - cleaning: {encounter_date_colmns} are converted to datetime types")

logging.info("Encounters - cleaning: all cleaning function are made")

####
#3-encounters validations
####

#1- validate start_time, end_time are datetime64[us, UTC] types

validate_encounters_StartDates = validation.check_Date(copy_encounters, 'start_time')
validate_encounters_endDates = validation.check_Date(copy_encounters, 'end_time')
if validate_encounters_StartDates and validate_encounters_endDates:
    logging.info("encounters - validations: both start_time, end_time columns are datatime types")
elif  validate_encounters_StartDates:
    logging.info("encounters - validations: start_time column is datatime types")
elif  validate_encounters_endDates:
    logging.info("encounters - validations: end_time column is datatime types")
else:
    logging.warning("encounters - validations: both start_time, end_time columns are not datatime types") 

#2- validate relations between encounter[patient_id] , patient_id
encounter_fk = "patient_id"
patient_pk = "patient_id" 
encounter_validate_fk_pk = validation.check_referential_integrity(copy_encounters,copy_patients,encounter_fk,patient_pk)
if encounter_validate_fk_pk:
    logging.info("Encounters - validations: all patient_id values exist in Patients dataframe")
else:
    logging.warning("Encounters - validations: some patient_id values doesnt exist in Patients dataframe")

#3- validate that encounter end_time is bigger than start_time 
encounter_check_date_quality = validation.check_datetime_order(copy_encounters, 'start_time','end_time')
if encounter_check_date_quality :
    logging.info("Encounters - validation: all end_time values are after start_time")
else:
    logging.warning("Encounters - validation: all end_time values are not  after start_time") 

logging.info("Encounters: DataFrame cleaned and validated successfully, ready for loading")
  
######
# observations - profiling
######       

#1- check nan values in obsertvations
missing_values_observations = profiling.missing_values(copy_observations).to_dict()
logging.info(f"Observations - profiling: count of  Nane value in observations {missing_values_observations}")

#2- Check white space
    
observation_whiteSpace, observation_empty = profiling.count_blank_string(copy_observations)
logging.info(f"Observations -profiling: total white space in {observation_whiteSpace}\n total empty string in {observation_empty}")

#3- check full dublication in copy observations
observations_copy1 = df_observations.copy()
col_list = ["observation_name",
            "measurement_value",
            "measurement_unit"]
for col in col_list:
   observations_copy1[col]= observations_copy1[col].apply(tuple)

observation_tot_duplication = profiling.cheek_duplication(observations_copy1)

if observation_tot_duplication == 0:
    logging.info("Observations - profiling: does not have any Duplication")
else:
    logging.warning(f"Observations - profiling: have {observation_tot_duplication} duplicated row")  

#4- check duplications in Observations_id
Observations_id_duplication = profiling.check_unique_key(copy_observations, 'observation_id')

if Observations_id_duplication == 0:
    logging.info("Observations - profiling: observations_id is unique column ")
else:
    logging.warning(f"Observations - profiling: observations_id have {Observations_id_duplication} duplicated values in column")    
##
logging.info("Observations - profiling: we are checked[none values- white space- empty string-full duplication - column dublication]")
logging.info("Observations - profiling: no data quality issues detected")

###
#2- observation validation
##
#1-validate foreign key data fram are primary in  another dataframe 
# check encounter_id in copy_observation found in copy_encounters, patient_id is copy_observation is found in copy_patient
# validate relations between encounter[patient_id] , patient_id
observations_fk1 = "encounter_id"
observations_fk = "patient_id"
encounter_pk = "encounter_id"
#patient_pk = "patient_id" 
observation_fk_ref_pk_patient = validation.check_referential_integrity(copy_observations,copy_patients,observations_fk, patient_pk)
observation_fk_ref_pk_encounter = validation.check_referential_integrity(copy_observations,copy_encounters,observations_fk1, encounter_pk)

if observation_fk_ref_pk_patient:
    logging.info("Observations - validations: all patient_id in Observations founded in patients")
else:
    logging.warning("Observations - validations: some patient_id not in Observations founded in patients")    

if observation_fk_ref_pk_encounter:
    logging.info("Observations - validations: all encounter_id in Observations founded in encounters")
else:
    logging.warning("Observations - validations: some encounter_id not in Observations founded in encounters") 

#####
# profiling conditions
#####
logging.info("Conditions: start profiling - cleaning - validations process")
#1- check missing values(None) in copy conditions

conditions_na_val = profiling.missing_values(copy_conditions).to_dict()
logging.info(f"Conditions - profiling: all Na values {conditions_na_val}")

#2- check white space'  ' , empty string''
conditions_white_space, conditions_empty = profiling.count_blank_string(copy_conditions)

logging.info(f"Conditions - profiling: total of white space are {conditions_white_space}\n total of empty strings are {conditions_empty} ")

#3- check duplication in all rows
conditions_Duplications = profiling.cheek_duplication(copy_conditions)

if conditions_Duplications == 0:
    logging.info("Conditions - profiling: Conditions does not have any duplication row")
else:
    logging.warning(f"Conditions - profiling: Conditions does have any duplication row in {conditions_Duplications} row")   

#4- check unique key (conditions_id)

conditions_DUP_id = profiling.check_unique_key(copy_conditions, 'condition_id')

if conditions_DUP_id == 0:
    logging.info("Conditions - profiling: Conditions_id does not have any duplication row")
else:
    logging.warning(f"Conditions - profiling: Conditions_id does have any duplication row in {conditions_Duplications} row")  

#5- check data types of all data frame

conditions_dataType = profiling.check_datatypes(copy_conditions)
logging.info(f"Conditions - profiling: all columns data types are {conditions_dataType}")

#6- check clinicalStatus values (active - resolved)

conditions_clinicalStatus = profiling.check_value_distribution(copy_conditions,'clinicalStatus')
logging.info(f"Conditions - profiling: clinicalStatus  values is {conditions_clinicalStatus }")

logging.info("Conditions - profiling: we are checked[none values- white space- empty string-full duplication - column dublication]")
logging.info("Conditions - profiling: no data quality issues detected only missing in abatementDateTime due to status is still active")

######
#2- cleaning
##### 

#-1 change all column date to datetiem utc
conditions_date = ["onsetDateTime", "abatementDateTime", "recordedDate"]
copy_conditions = cleaning.convert_to_datetimeutc(copy_conditions,conditions_date)   
logging.info("Conditions - cleanning: all (onsetDateTime, abatementDateTime, recordedDate) are converted to datetime utc ")

######
# 2- validate
######
#1- validate datetime types 

conditions_onsetDateTime_validate = validation.check_Date(copy_conditions,conditions_date[0])
conditions_abatementDateTime_validate = validation.check_Date(copy_conditions,conditions_date[1])
conditions_recordedDate_validate = validation.check_Date(copy_conditions,conditions_date[2])

if(conditions_onsetDateTime_validate and conditions_abatementDateTime_validate and conditions_recordedDate_validate) :
    logging.info("Conditions - validatoins: all datetime types is correct")
else:
    logging.warning("Conditions - validatoins: one of the three columns is not datetime utc")  

#2-validate foreign key data fram are primary in  another dataframe 
# check encounter_id in copy_conditions found in copy_encounters, patient_id is copy_conditions is found in copy_patient
# validate relations between encounter[patient_id] , patient_id     

conditions_fk = 'patient_id'
conditions_fk1 = 'encounter_id'
conditions_fk_ref_pk_patient = validation.check_referential_integrity(copy_conditions,copy_patients,conditions_fk, patient_pk)
conditions_fk_ref_pk_encounter = validation.check_referential_integrity(copy_conditions,copy_encounters,conditions_fk1, encounter_pk)

if conditions_fk_ref_pk_patient:
    logging.info("conditions - validations: all patient_id in conditions founded in patients")
else:
    logging.warning("conditions - validations: some patient_id not in conditions founded in patients")    

if conditions_fk_ref_pk_encounter:
    logging.info("conditions - validations: all encounter_id in conditions founded in encounters")
else:
    logging.warning("conditions - validations: some encounter_id not in conditions founded in encounters") 

logging.info("hospital: all data frame ready to be stored in csv file")

copy_patients.to_csv("Hospital_etl_project/data/patients_cleaned.csv", index=False)
logging.info("copy_patients are saved in patients_cleaned.csv")
copy_encounters.to_csv("Hospital_etl_project/data/encounters_cleaned.csv", index=False)
logging.info("copy_encounters are saved in encounters_cleaned.csv")
copy_observations.to_csv("Hospital_etl_project/data/observations_cleaned.csv", index=False)
logging.info("copy_observations are saved in observations_cleaned.csv")
copy_conditions.to_csv("Hospital_etl_project/data/conditions_cleaned.csv", index=False)
logging.info("copy_conditions are saved in conditions_cleaned.csv")