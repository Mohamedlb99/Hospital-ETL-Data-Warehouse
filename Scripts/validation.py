
## check values in the recomended values

def check_values(df, col, values):
    return df[col].isin(values).all()

## check unique values columns
def check_unique(df, col):
    duplicated = df[col].duplicated().sum()
    if duplicated == 0:
        return True
    else:
        return False
## check is string columns
def check_string(df, col):
    is_string = df[col].dtype
    if is_string == "string":
        return True
    else:
        return False
## validate datetime types  one column 
def check_Date(df, col):
    is_string = str(df[col].dtype)
    if is_string == "datetime64[us]" or is_string == 'datetime64[us, UTC]':
        return True
    else:
        return False
 
    
## validate foreign key data fram are primary in  another dataframe

def check_referential_integrity(df_x, df_y, col_x, col_y) :
    return df_x[col_x].isin(df_y[col_y]).all()

## validate that the end point are bigger than start point 
def check_datetime_order(df, start_col, end_col):
    if (df[end_col] > df[start_col]).all():
        return True
    else:
        return False
        