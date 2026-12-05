# This file contains functions used for analyzing subsets of the data

import sqlite3
import pandas as pd
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from scipy import stats


def get_baseline_data(condition: str, treatment: str, sample_type: str, connection: sqlite3.Connection) -> tuple:
    """Returns a DataFrame of all melanoma PBMC samples at baseline where treatment is miraclib.
    Also returns number of samples per project, responder vs non-responder counts, and male vs female counts

    Args:
        condition (str): Condition to filter on.
        treatment (str): Treatment to filter on.
        sample_type (str): Sample type to filter on.
        connection (sqlite3.Connection): Sqlite3 connection.

    Returns:
        tuple: DataFrame of all (condition) (sample type) samples at baseline where treatment is (treatment), and number of samples per project, responder vs non-responder counts, and male vs female counts
    """
    # Big and Ugly
    # This gets all information pertaining to each sample and population
    # Gets the subject and their info, along with sample metadata
    # Only gets melanoma PBMC samples at baseline treated with miraclib
    df = pd.read_sql_query(
        f"""
        SELECT 
            sample_cell_counts.sample, 
            sample_cell_counts.population, 
            sample_cell_counts.count,
            sample_meta.subject,
            subjects.project,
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
        WHERE subjects.condition = '{condition}' AND sample_meta.sample_type = '{sample_type}' AND sample_meta.time_from_treatment_start = 0 AND subjects.treatment = '{treatment}'
        """, 
        connection)

    project_counts = df.value_counts('project')
    # Don't need to check for null response here, because all subjects were treated with miraclib
    response_counts = df.value_counts('response')
    sex_counts = df.value_counts('sex')

    return df, project_counts, response_counts, sex_counts