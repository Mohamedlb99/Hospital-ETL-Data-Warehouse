

## 1- check empty values in all dataframe
def missing_values(df):
    missing_values_n = df.isna().sum()
    return missing_values_n

## 2- check blank string , and empty string
def count_blank_string (df):
## first will check  total space value
    empty_string = {}
    whitespace_only = {}
    for col in df.columns:
        empty_string[col] = int((df[col] == '').sum())
        whitespace_only[col] = int((df[col].str.strip() == "").sum()) - empty_string[col]
    return whitespace_only ,empty_string   

## 3- check duplication in all rows
def cheek_duplication (df):
    return df.duplicated().sum()

## 4- check duplications in unique column:
def check_unique_key(df, col):
    return df[col].duplicated().sum()

## 5- check data types
def check_datatypes(df):
    return df.dtypes.to_dict()

## 6- check value count 
def check_value_distribution(df, col):
    return df[col].value_counts().to_dict()

        