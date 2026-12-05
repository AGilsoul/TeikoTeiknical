# This file contains functions used for analyzing the data

import sqlite3
import pandas as pd
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from scipy import stats

DB_NAME = 'trial-data.db'
ALPHA = 0.05
POPULATIONS = ['b_cell', 'cd8_t_cell', 'cd4_t_cell', 'nk_cell', 'monocyte']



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

def statistical_analysis(connection: sqlite3.Connection) -> tuple:
    """Perfoms statistical analysis on the cell count data.
    Gets the probability mass function for each sample.
    Performs a u test to determine if there is a significant difference between yes and no reponses in cell counts for each population.
    Adjusts significance level with benjamini hochberg method.

    Args:
        connection (sqlite3.Connection): Database connection.

    Returns:
        tuple: Returns a dictionary keyed by population for each of the following: u test results, yes response quartiles, no response quartiles.
    """
    # Get the PMFs for each sample
    pmf = cell_prob_mass(connection)
    # Only get the PMFs for samples where the patient has melanoma, they are treated with miraclib, and the sample type is PBMC
    pmf = pmf[(pmf['condition'] == 'melanoma') & (pmf['treatment'] == 'miraclib') & (pmf['sample_type'] == 'PBMC')]

    # Split the data based population and whether they responded to treatment or not, and get the percentages 
    pmf_yes = {pop: pmf[(pmf['response'] == 'yes') & (pmf['population'] == pop)]['percentage'] for pop in POPULATIONS}
    pmf_no = {pop: pmf[(pmf['response'] == 'no') & (pmf['population'] == pop)]['percentage'] for pop in POPULATIONS}

    # Data kinda looks normal, one bit looked bimodal though!
    # So I will use a mann whitney u test
    u_test_yes_no = {pop: stats.mannwhitneyu(pmf_yes[pop], pmf_no[pop], alternative='two-sided') for pop in POPULATIONS}

    # Now use benjamini hochberg because with multiple u tests, could get false positives
    u_test_results = benjamini_hochberg(u_test_yes_no)

    # Gets the quartiles for each population in the yes and no response categories
    yes_quartiles = {pop: data.quantile([0, 0.25, 0.5, 0.75, 1]) for pop, data in pmf_yes.items()}
    no_quartiles = {pop: data.quantile([0, 0.25, 0.5, 0.75, 1]) for pop, data in pmf_no.items()}
    
    return u_test_results, yes_quartiles, no_quartiles




db_path = Path(DB_NAME)
connection = sqlite3.connect(db_path)
statistical_analysis(connection)
connection.close