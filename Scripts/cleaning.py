import pandas as pd

## convert type to date time date only
def convert_to_datetime(df, cols):
     for col in cols:
       df[col]= pd.to_datetime(df[col])
     return df
## convert type to date time date and time
def convert_to_datetimeutc(df, cols):
     for col in cols:
        df[col]= pd.to_datetime(df[col], utc=True)
     return df


## delete white space from string
def strip_whitespace(df):
     for col in df.columns:
          if df[col].dtype == 'string':
             df[col] = df[col].str.strip()
     return df        