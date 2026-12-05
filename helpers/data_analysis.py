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

def stat_data(data: pd.Series) -> dict:
    """Returns a dictionary containing mean, median, variance, and quartiles for a Pandas Series.

    Args:
        data (pd.Series): Series to compute statistics of.

    Returns:
        dict: Statistics of data.
    """
    stats = {
        'mean': data.mean(), 
        'quartiles': data.quantile([0, 0.25, 0.5, 0.75, 1]),
        'variance': data.var(),
        'median': data.median(),
        'size': len(data)
    }
    return stats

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
            'significant': i < index + 1
        }
    return u_test_results

def u_test(pmf: pd.DataFrame) -> tuple:
    """Perfoms u tests on the cell count data.
    Performs a u test based on the gathered PMFs to determine if there is a significant difference between yes and no reponses in cell counts for each population.
    Adjusts significance level with benjamini hochberg method.

    Args:
        pmf (pd.DataFrame): The probability mass function over population types for each sample gathered
        connection (sqlite3.Connection): Database connection.

    Returns:
        tuple: Returns a dictionary keyed by population for u test results, along with lists of the pmfs for yes and no data for each population
    """
    # Only get the PMFs for samples where the patient has melanoma, they are treated with miraclib, and the sample type is PBMC
    pmf_filtered = pmf[(pmf['condition'] == 'melanoma') & (pmf['treatment'] == 'miraclib') & (pmf['sample_type'] == 'PBMC')]

    # Split the data based population and whether they responded to treatment or not, and get the percentages 
    pmf_yes = {pop: pmf_filtered[(pmf_filtered['response'] == 'yes') & (pmf_filtered['population'] == pop)]['percentage'] for pop in POPULATIONS}
    pmf_no = {pop: pmf_filtered[(pmf_filtered['response'] == 'no') & (pmf_filtered['population'] == pop)]['percentage'] for pop in POPULATIONS}

    # Data kinda looks normal, one bit looked bimodal though!
    # So I will use a mann whitney u test
    u_test_yes_no = {pop: stats.mannwhitneyu(pmf_yes[pop], pmf_no[pop], alternative='two-sided') for pop in POPULATIONS}

    # Now use benjamini hochberg because with multiple u tests, could get false positives
    u_test_results = benjamini_hochberg(u_test_yes_no)

    
    return u_test_results, pmf_yes, pmf_no

def db_store_u_test(test_res: dict, condition: str, treatment: str, sample_type: str, connection: sqlite3.Connection):
    # Now get just the sample metadata
    cursor = connection.cursor()
    cursor.execute("""
        INSERT INTO stat_tests
        (condition, treatment, sample_type)
        VALUES (?, ?, ?)
    """, [condition, treatment, sample_type])
    connection.commit()
    test_id = cursor.lastrowid

    result_vals = [[test_id, pop, test_res[pop]['p-value'], test_res[pop]['crit-value'], 1 if test_res[pop]['significant'] else 0] for pop in test_res.keys()]
    cursor.executemany("""
        INSERT INTO test_results
            (test_id, population, p_value, alpha, significant)
            VALUES (?, ?, ?, ?, ?)
    """, result_vals)
    connection.commit()