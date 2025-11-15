"""
Statistical Analysis Module

Implementation of ANOVA and post-hoc testing for A/B test analysis.

Functions:
    descriptive_stats(): Summary statistics by group
    test_normality(): Shapiro-Wilk normality tests
    test_equal_variances(): Levene's test for homogeneity
    one_way_anova(): One-way ANOVA test
    tukey_post_hoc(): Tukey's HSD pairwise comparisons

Author: Griffin Greene
Date: November 2025
"""

import pandas as pd
import sqlite3
from scipy import stats
import numpy as np
from statsmodels.stats.multicomp import pairwise_tukeyhsd


def descriptive_stats(conn, ind_var, dep_var, table):                                                                       #Takes sqlite3 connection, column of independant variable, column of dependant variable, table name
    cursor = conn.cursor()
    cursor.execute(f"""SELECT 
                        {ind_var},
                        COUNT(*) as sample_size,
                        AVG({dep_var}) as mean,
                        SQRT(AVG({dep_var} * {dep_var}) - AVG({dep_var}) * AVG({dep_var})) as stand_dev,
                        MIN({dep_var}) as min,
                        MAX({dep_var}) as max
                        FROM {table}
                        GROUP BY {ind_var}""")                                                                              #Query for summary statistics of DV grouped by IV
    results = cursor.fetchall()                                                                                             #Extract results from cursor
    return results

def fetch_handling(fetch_all):                                                                                              #Takes cursor.fetchall
    results = [item[0] for item in fetch_all]                                                                               #Extracts results in list format
    return results                                                                                                          #Returns list

def test_normality(conn, ind_var, dep_var, table):                                                                          #Takes sqlite3 connection, column of independant variable, column of dependant variable, table name
    cursor = conn.cursor()
    cursor.execute(f"""SELECT DISTINCT {ind_var} FROM {table}""")                                                           #Query for distint IV values
    groups = fetch_handling(cursor.fetchall())                                                                              #Extract values in list from cursor
    print(groups)                                                                                                           #Print IV values for visibility

    for group in groups:                                                                                                    #Itterate of IV values
        cursor.execute(f"""SELECT {dep_var} FROM {table} WHERE {ind_var} = '{group}'""")                                    #Query for DV values for that IV value
        group_data = fetch_handling(cursor.fetchall())                                                                      #Extract the DV data in a list
        test_statistic, p_value = stats.shapiro(group_data)                                                                 #Get test stat and p value of the shapiro normality test
        print(f"Sample size for {group}: {len(group_data)}")                                                                #Print sample size for that value of IV
        print(f" {group}: W={test_statistic:.3f}, p-value={p_value:.3f}")                                                   #Display IV value, test stat, and p value

        if p_value > 0.05:                                                                                                  #Print message for normal distibution
            print(f"{group} appears normally distributed")

        else:                                                                                                               #Print message for none normally distibuted data
            print(f"{group} does NOT appear normally distributed")





def extract_and_group(conn, ind_var, dep_var, table):                                                                       #Takes sqlite3 connection, column of independant variable, column of dependant variable, table name
    cursor = conn.cursor()
    cursor.execute(f"""SELECT {ind_var}, {dep_var} FROM {table}""")                                                         #Query for IV and DV
    data = cursor.fetchall()

    grouped_data = {}                                                                                                       #Empty dict for results
    for row in data:                                                                                                        #Itterate over cursor data
        group_name = row[0]                                                                                                 #Assign IV row value to variable
        value = row[1]                                                                                                      #Assign DV row value to variable

        if group_name not in grouped_data:                                                                                  #Check for existing IV key in dictionary
            grouped_data[group_name] = []                                                                                   #Initialize IV key as an empty list
        grouped_data[group_name].append(value)                                                                              #Append DV ro value to list for correponding IV

    return grouped_data                                                                                                     #Return dictionary of grouped data


def test_equal_variances(conn, ind_var, dep_var, table):                                                                    #Takes sqlite3 connection, column of independant variable, column of dependant variable, table name

    grouped_data = extract_and_group(conn, ind_var, dep_var, table)                                                         #Get dictionary of grouped data

    group_arrays = list(grouped_data.values())                                                                              #Convert lists in dictionary values to nested list
    test_stat, p_val = stats.levene(*group_arrays)                                                                          #Get test stat and p value of levens test of variance

    print(f"Levene's test: Statistic={test_stat:.3f}, p-value={p_val:.3f}")                                                 #Deplay test stat and p value
    if p_val > 0.05:                                                                                                        #Message if equal variance met
        print("Equal variances assumption met")
    else:                                                                                                                   #Message if equal variance not met
        print("Equal variances assumption violated")






def one_way_anova(conn, ind_var, dep_var, table):                                                                           #Takes sqlite3 connection, column of independant variable, column of dependant variable, table name

    grouped_data = extract_and_group(conn, ind_var, dep_var, table)                                                         #Get dictionary of grouped data

    group_arrays = list(grouped_data.values())                                                                              #Convert lists in dictionary values to nested list
    test_stat, p_val = stats.f_oneway(*group_arrays)                                                                        #Get test stat and p value of one-way ANOVA

    print(f"F-Oneway test: Statistic={test_stat:.3f}, p-value={p_val:.3f}")                                                 #Deplay test stat and p value
    if p_val < 0.05:                                                                                                        #Message if a statistical difference is detected
        print("Statistical Difference Detected")
    else:                                                                                                                   #Message if a statistical difference is NOT detected
        print("No significant variation Was found in any group")


def tukey_post_hoc(conn, ind_var, dep_var, table):                                                                          #Takes sqlite3 connection, column of independant variable, column of dependant variable, table name
    cursor = conn.cursor()
    cursor.execute(f"""SELECT {ind_var}, {dep_var} FROM {table}""")                                                         #Query for IV and DV columns
    data = cursor.fetchall()
    ind_list = [row[0] for row in data]                                                                                     #Get IV column as flat list
    dep_list = [row[1] for row in data]                                                                                     #Get DV column as flat list## Rework as retrun from extract_and_group function, add agrument specifiying return type, dict or list

    results =  pairwise_tukeyhsd(endog=dep_list, groups=ind_list, alpha=0.05)
    return results



