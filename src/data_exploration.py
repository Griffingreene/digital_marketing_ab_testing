"""
Data Exploration Module

Handles data loading and SQL-based exploratory analysis for A/B testing.

Functions:
    load_data(data_path, db_path, table_name): Reads CSV and creates SQLite database table
    get_table_info(conn): Retrieves table schema and summary statistics
    show_sample_data(conn, table_name): Returns first 4 rows in legible format
    ind_var_summary(conn, IV_col_list, table_name): Shows values and counts of independent variable columns
    dep_var_summary(conn, dep_var_list, table): Shows range of values for dependent variable columns
    null_proportion(conn, col_list, table): Returns null value counts for specified columns
    logic_check(conn, table, conversion_col, clickthrough_col, ID_col): Validates conversion rate ≤ click-through rate

Author: Griffin Greene
Date: November 2025
"""



import pandas as pd
import sqlite3




def load_data(data_path, db_path, table_name):                                                                              #Converts data from CSV to DF and then to Sqlite3 database
    df = pd.read_csv(data_path)                                                                                             #Loads data from designated path to DataFrame
    conn = sqlite3.connect(db_path)                                                                                         #Creates Sqlit3 database
    df.to_sql(table_name, conn, if_exists='replace', index=False)                                                           #Stores data in database

    return conn, df



def get_table_info(conn):                                                                                                   #Retreives basic info on table
    cursor = conn.cursor()                                                                                                  #Cursor object

    cursor.execute("""SELECT name FROM sqlite_master WHERE type='table';""")                                                #Gets table names
    tables = cursor.fetchone()[0]                                                                                           #Extracts tables from cursor
    print(f"Table Names: {tables}")                                                                                         #Prints table names
    table_name = input("Enter table name from above list: ")                                                                #Prompts user to pick table they want info on
    col_types = {}                                                                                                          #Initialize empty dictionary for column name and type
    cursor.execute(f"PRAGMA table_info({table_name})")                                                                      #Get table info using PRAGMA and selected table name
    column_info = cursor.fetchall()
    for col in column_info:                                                                                                 #For loop on PRAGMA output
        col_name = col[1]                                                                                                   #Extract column name
        col_type = col[2]                                                                                                   #Extract column type
        col_types[col_name] = col_type                                                                                      #Add column name[type] key-value pair to dictionary
    cursor.execute(f"""SELECT COUNT(*) FROM {table_name};""")                                                               #Get number of rows from SQL statement
    row_count = cursor.fetchone()[0]                                                                                        #Extract row number from cursor

    col_count = len(column_info)                                                                                            #Len() for number of columns
    print(f"Number of Columns: {col_count}")                                                                                #Print number of columns
    print(f"Number of Rows: {row_count}")                                                                                   #Print number of rows
    print(f" {'Column Name':<25} {'Column Type':>10}")                                                                      #Print a header for column info to be displayed
    print("-" * 40)
    for name, type in col_types.items():                                                                                    #Itterate and print column name and type
        print(f" {name:<25} {type:>10}")


    return tables, col_types, row_count, col_count



def show_sample_data(conn, table_name):                                                                                     #Quick access first 4 rows of table in legible format
    cursor = conn.cursor()
    print("\nRetrieving Sample Data...")
    sample = pd.read_sql(f"""SELECT * FROM {table_name} LIMIT 4""", conn).T                                             #Select statement tranformed using .T for easier reading in output
    print(sample)



def ind_var_summary(conn, IV_col_list, table_name):                                                                         #Extracts counts of values in specified independant variable columns
    print("Counting Idependant Variable Values...")
    cursor = conn.cursor()
    summary = {}                                                                                                            #Initialize dictionary to store values and counts for each column
    for col in IV_col_list:                                                                                                 #Itterate over list of column names of IVs
        cursor.execute(f"""SELECT DISTINCT {col}, COUNT({col}) FROM {table_name} GROUP BY {col}""")                         #Query destinct values in column and count how many times they occur
        value_count = cursor.fetchall()                                                                                     #Fetch query results from cursor object
        summary[col] = value_count                                                                                          #Key value pair of column value and number of time it occurs

        print(f"\n{col}:")
        print("-" * 40)
        for value, count in value_count:                                                                                    #Print each column value and its count
            print(f" {value:<25} {count:>10,}")


    return summary



def dep_var_summary(conn, dev_var_list, table):                                                                             #Takes a sqlite3 connection, list of column names and, table name
    print("Summarizing Dependant Variables...")
    results_dict = {}                                                                                                       #Intializing empty dictionary to store results
    cursor = conn.cursor()
    for col in dev_var_list:                                                                                                #For loop itterate over list of column names
        cursor.execute(f"""SELECT                                                                                           
                           MIN({col}) AS min_value,
                           MAX({col}) AS max_value,
                           AVG({col}) AS avg_value
                           FROM {table}""")
        result= cursor.fetchone()                                                                                           #Query Min, Max, and Avg of the column and extract info from cursor

        results_dict[col] = {                                                                                               #Set column name as key in dictionary
            "Min": result[0],                                                                                               #Store Min, Max, and Avg as value in nested deictionary
            "Max": result[1],
            "Avg": result[2],
                }

    for col in results_dict:                                                                                                #Itterate over results dictionary
        print(col)                                                                                                          #Print name of current column in loop
        for stat in results_dict[col]:                                                                                      #Itterate over nested dictionary of reults and print descriptive stats
            print(stat, ": ",results_dict[col][stat])
        print("\n")
    return results_dict

def null_proportion(conn, col_list, table):                                                                                 #Takes a sqlite3 connection, list of column names and, table name
    print("Checking for Null values...")
    null_dict = {}                                                                                                          #Dict to store count of Null values in each column
    cursor = conn.cursor()
    for col in col_list:                                                                                                    #For loop of columns
        cursor.execute(f"""SELECT COUNT(*)                                                                                  
                            FROM {table}
                            WHERE {col} IS NULL""")                                                                         #Query for count of null values in column
        null_count = cursor.fetchone()[0]                                                                                   #Extract from cursor
        null_dict[col] = null_count                                                                                         #Store as key:value in null_dict

    for col in null_dict:                                                                                                   #Print column and Null values for each column
        print(f"Column: {col}; Null Values: {null_dict[col]}")

    return null_dict                                                                                                        #Return dict of columns and the count of null values in them


def logic_check(conn, table, conversion_col, clickthrough_col, ID_col):                                                    #Takes connection and table name
    cursor = conn.cursor()
    cursor.execute(f"""SELECT COUNT(*)
                       FROM {table}
                       WHERE {conversion_col} > {clickthrough_col}""")                                                      #Query for count of rows where click through is less than conversion which may indicate a logical problem in the data
    violations = cursor.fetchone()[0]                                                                                       #Extract from cursor and stor to violations variable
    if violations > 0:                                                                                                      #Print warning if logical violations appear
        print(f"WARRNING: {violations} rows have {conversion_col} > {clickthrough_col}")
        cursor.execute(f"""SELECT {ID_col}, {clickthrough_col}, {conversion_col}
                           FROM {table}
                           WHERE {conversion_col} > {clickthrough_col}
                           LIMIT 10""")                                                                                     #Query sample of rows with violations
        problems = cursor.fetchall()
        print("Sample problematic rows:")
        print(f"\n  {ID_col:<15} {clickthrough_col:<20} {conversion_col:>15}")
        print("-" * 55)
        for row in problems:                                                                                                #Print smaple of rows wher logic is violated
            print(f"{row[0]:<15} {row[1]:<20} {row[2]:>15}")
    else:
        print("All conversion rates are ≤ click-through rates")

    return violations                                                                                                       #Returns the rows with logical concerns