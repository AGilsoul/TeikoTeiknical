# This file contains functions used for analyzing the data

import sqlite3
import pandas as pd
from pathlib import Path

DB_NAME = 'trial-data.db'

def cell_prob_mass(connection: sqlite3.Connection) -> pd.DataFrame:
    """Returns a data frame containing the probability mass function of cell populations for each sample!

    Args:
        connection (sqlite3.Connection): Sqlite3 connection.

    Returns:
        pd.DataFrame: Dataframe containing, for each sample and population, the sample, population, total cell count, population cell count, and relative frequency of the population.  
    """
    # Just get what is needed from the sample_cell_counts table
    df = pd.read_sql_query('SELECT sample, population, count FROM sample_cell_counts', connection)
    # Set the total_count column by grouping by sample, and summing the count values
    df['total_count'] = df.groupby('sample')['count'].transform('sum')

    # Set the percentage by diving the count divided by the total count, multiplied by 100
    # axis=1 applies this to each row
    df['percentage'] = df.apply(lambda x: x['count'] / x['total_count'] * 100, axis=1)
    return df

db_path = Path(DB_NAME)
connection = sqlite3.connect(db_path)
cell_prob_mass(connection)
connection.close