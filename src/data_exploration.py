"""
Data Exploration Module

Handles data loading and SQL-based exploratory analysis for A/B testing.

Functions:
    load_data(): Reads CSV and creates SQLite database table
    get_table_info(conn): Retrieves table schema and summary statistics
    show_sample_data(conn): Returns first 4 rows in legible format
    campaign_summary(conn): Shows values and counts of relevant columns
    get_range(conn, col_list, table): Shows range of values for specified columns
    null_proportion(conn, col_list, table): Returns null value counts for specified columns
    logic_check(conn, table): Validates conversion rate ≤ click-through rate

Author: Griffin Greene
Date: November 2025
"""



import pandas as pd
import sqlite3




def load_data():                                                                    #Converts data from CSV to DF and then to Sqlite3 database
    df = pd.read_csv('data/raw/digital_marketing_campaign_dataset.csv')             #Loads data from hardcoded path to DataFrame
    conn = sqlite3.connect('data/processed/digital_marketing.db')                   #Creates Sqlit3 database
    df.to_sql('marketing_results', conn, if_exists='replace', index=False)    #Stores data in database

    return conn, df



def get_table_info(conn):                                                           #Retreives basic info on table
    cursor = conn.cursor()                                                          #Cursor object

    cursor.execute("""SELECT name FROM sqlite_master WHERE type='table';""")        #Gets table names
    tables = cursor.fetchone()[0]                                                   #Extracts tables from cursor

    col_types = {}                                                                  #Initialize empty dictionary for column name and type
    cursor.execute("PRAGMA table_info(marketing_results)")                          #Get table info using PRAGMA and hard coded table name
    column_info = cursor.fetchall()
    for col in column_info:                                                         #For loop on PRAGMA output
        col_name = col[1]                                                           #Extract column name
        col_type = col[2]                                                           #Extract column type
        col_types[col_name] = col_type                                              #Add column name[type] key-value pair to dictionary
    col_count = len(column_info)                                                    #Len() for number of columns

    cursor.execute("""SELECT COUNT(*) FROM marketing_results;""")                   #Get number of rows from SQL statement
    row_count = cursor.fetchone()[0]                                                #Extract row number from cursor

    return tables, col_types, row_count, col_count



def show_sample_data(conn):                                                             #Quick access first 4 of table in legible format
    cursor = conn.cursor()
    sample = pd.read_sql("""SELECT * FROM marketing_results LIMIT 4""", conn).T
    print(sample)



def campaign_summary(conn):                                                                                                 #Extracts counts of values in relevant columnts
    cursor = conn.cursor()

    cursor.execute("""SELECT DISTINCT AdvertisingPlatform FROM marketing_results""")                                        #AdvertisingPlatform had one value, was not used in further analysis
    ad_platform = cursor.fetchall()

    cursor.execute("""SELECT CampaignChannel, COUNT(CampaignChannel) FROM marketing_results GROUP BY CampaignChannel""")    #Extracts possible values and number of occurances of CampaignChannel, the first IV
    channel_count = cursor.fetchall()

    cursor.execute("""SELECT CampaignType, COUNT(*) FROM marketing_results GROUP BY CampaignType""")                        #Extracts possible values and number of occurances of CampaignType, the second IV
    channel_type_count = cursor.fetchall()

    cursor.execute("""SELECT COUNT(DISTINCT CustomerID) FROM marketing_results""")                                          #Checking for repeating CustomerID
    ID_count = cursor.fetchone()[0]

    cursor.execute("""SELECT Conversion, COUNT(*) FROM marketing_results GROUP BY Conversion""")                            #Conversion is a binary field 1 or 0
    conversion = cursor.fetchall()

    return (ad_platform, channel_count,
            channel_type_count, ID_count, conversion)



def get_range(conn, col_list, table):                                                                                       #Takes a sqlite3 connection, list of column names and, table name

    results_dict = {}                                                                                                       #Intializing empty dictionary to stor results
    cursor = conn.cursor()
    for col in col_list:                                                                                                    #For loop itteration list of column names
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
    return results_dict

def null_proportion(conn, col_list, table):                                                                                 #Takes a sqlite3 connection, list of column names and, table name
    null_dict = {}                                                                                                          #dict to store count of Null values in each column
    cursor = conn.cursor()
    for col in col_list:                                                                                                    #For loop of columns
        cursor.execute(f"""SELECT COUNT(*)
                            FROM {table}
                            WHERE {col} IS NULL""")                                                                         #Query for count of null values in column
        null_count = cursor.fetchone()[0]                                                                                   #Extract from cursor
        null_dict[col] = null_count                                                                                         #Store as key:value in null_dict

    return null_dict                                                                                                        #Return dict of columns and the count of null values in them


def logic_check(conn, table):                                                                                               #Takes connection and table name
    cursor = conn.cursor()
    cursor.execute(f"""SELECT COUNT(*)
                       FROM {table}
                       WHERE ConversionRate > ClickThroughRate""")                                                          #Query for count of rows where click through is less than conversion which may indicate a logical problem in the data
    violations = cursor.fetchone()[0]                                                                                       #Extract from cursor and stor to violations variable
    if violations > 0:                                                                                                      #Print warning if logical violations appear
        print(f"WARRNING: {violations} rows have ConversionRate > ClickThroughRate")
        cursor.execute(f"""SELECT CustomerID, ClickThroughRate, ConversionRate
                           FROM {table}
                           WHERE ConversionRate > ClickThroughRate
                           LIMIT 10""")                                                                                     #Query sample of rows with violations
        problems = cursor.fetchall()
        print("Sample problematic rows:", problems)
    else:
        print("All conversion rates are ≤ click-through rates")

    return violations                                                                                                       #Returns the rows with logical concerns