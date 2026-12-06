# This file contains functions used for analyzing the data

import sqlite3
import pandas as pd
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from scipy import stats


from helpers.params import ALPHA, POPULATIONS


def cell_prob_mass(connection: sqlite3.Connection) -> pd.DataFrame:
    """Returns a data frame containing the probability mass function of cell populations for each sample!

    Args:
        connection (sqlite3.Connection): Sqlite3 connection.

    Returns:
        pd.DataFrame: Dataframe containing, for each sample and population, all information pertaining to the sample and the subject  
    """
    # Big and Ugly
    # This gets all information pertaining to each sample and population
    # Gets the subject and their info, along with sample metadata
    df = pd.read_sql_query(
        """
        SELECT 
            sample_cell_counts.sample, 
            sample_cell_counts.population, 
            sample_cell_counts.count,
            sample_meta.subject,
            subjects.condition,
            subjects.age,
            subjects.sex,
            subjects.treatment,
            subjects.response,
            sample_meta.sample_type,
            sample_meta.time_from_treatment_start
        FROM sample_cell_counts
        INNER JOIN sample_meta on sample_cell_counts.sample = sample_meta.sample
        INNER JOIN subjects on sample_meta.subject = subjects.subject
        """, 
        connection)
    # Set the total_count column by grouping by sample, and summing the count values
    df['total_count'] = df.groupby('sample')['count'].transform('sum')

    # Set the percentage by diving the count divided by the total count, multiplied by 100
    # axis=1 applies this to each row
    df['percentage'] = df.apply(lambda x: x['count'] / x['total_count'] * 100, axis=1)
    
    return df


def benjamini_hochberg(u_test_results: dict) -> dict:
    """Determines significance of each test with the benjamini hochberg method.

    Args:
        u_test_results (dict): dictionary of all u tests, keyed by their label.

    Returns:
        dict: Results for each test, keyed by label.
    """
    # Get the p values for each population
    p_value_yes_no = {label: test.pvalue for label, test in u_test_results.items()}

    # Sort each p value
    sorted_p_values = sorted(list(tuple(p_value_yes_no.items())), key=lambda x: x[1])
    crit_values = [ALPHA*(i+1)/len(sorted_p_values) for i in range(len(sorted_p_values))]
    
    # Find max p value smaller than critical value
    index = 0
    # If the first value is greater than the critical value, there are no significant differences
    if sorted_p_values[index][1] > crit_values[index]:
        index = -1
    else:
        # We are dealing with a small number of tests, so O(n) approach probably fine
        while index < len(crit_values):
            if sorted_p_values[index][1] > crit_values[index]:
                break
            index += 1

    # Put the results in a dictionary
    u_test_results = {}
    for i in range(len(sorted_p_values)):
        pop, p_value = sorted_p_values[i]
        crit_value = crit_values[i]
        u_test_results[pop] = {
            'p-value': p_value,
            'crit-value': crit_value,
            'significant': i < index + 1,
            'index': i
        }
    return u_test_results

def u_test(pmf_1: dict, pmf_2: dict) -> dict:
    """Performs a u test based on the gathered PMFs to determine if there is a significant difference between them.
    Adjusts significance level with benjamini hochberg method.

    Args:
        pmf_1 (pd.DataFrame): The probability mass function for the first dataset.
        pmf_2 (pd.DataFrame): The probability mass function for the second dataset.

    Returns:
        dict: Returns a dictionary keyed by population for u test results.
    """
    
    # Data kinda looks normal, one bit looked bimodal though!
    # So I will use a mann whitney u test
    u_test_stats = {key: stats.mannwhitneyu(pmf_1[key], pmf_2[key], alternative='two-sided') for key in pmf_1.keys()}

    # Now use benjamini hochberg because with multiple u tests, could get false positives
    u_test_results = benjamini_hochberg(u_test_stats)
    
    return u_test_results

def db_store_u_test(test_res: dict, plot_files: dict, condition: str, treatment: str, sample_type: str, n: dict, connection: sqlite3.Connection):
    """Stores a collection of U tests split by population into the databse.

    Args:
        test_res (dict): Test results from U test.
        plot_files (dict): Output plot file locations.
        condition (str): Condition of subjects.
        treatment (str): Treatment applied to subjects.
        sample_type (str): Type of sample.
        n (dict): Number of datapoints for each test for each group (responding vs not responding)
        connection (sqlite3.Connection): Database connection.
    """
    cursor = connection.cursor()
    
    test_id = 0
    # Do this for every population
    # Easier to determine test_id this way by executing one at a time
    # I sort by index just so it isn't weird and p-values aren't in order, I like the way it looks like that
    for pop in sorted(POPULATIONS, key=lambda pop: test_res[pop]['index']):
        # Insert test overview into db
        cursor.execute("""
            INSERT INTO stat_tests
            (test_id, condition, treatment, sample_type, population)
            VALUES (?, ?, ?, ?, ?)
        """, [test_id, condition, treatment, sample_type, pop])
        connection.commit()

        # Insert the test results into the db
        result_vals = [test_id, n[pop][0], n[pop][1], test_res[pop]['p-value'], test_res[pop]['crit-value'], 1 if test_res[pop]['significant'] else 0, plot_files[pop]]
        cursor.execute("""
            INSERT INTO test_results
                (test_id,n1, n2, p_value, alpha, significant, plot_path)
                VALUES (?, ?, ?, ?, ?, ?, ?)
        """, result_vals)
        connection.commit()
        test_id += 1
    