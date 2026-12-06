import streamlit as st
import pandas as pd
import sqlite3
from pathlib import Path

from helpers.params import DB_NAME
from helpers.data_analysis import cell_prob_mass

st.set_page_config(layout="wide")

db_path = Path(DB_NAME)
if not db_path.exists():
    raise FileNotFoundError('Database not found, need to run "make pipeline" to view data analysis.')
    
connection = sqlite3.connect(db_path)
connection.execute("PRAGMA foreign_keys = ON")

st.write('# 2 - Data Overview')

st.markdown(
    """This is a data overview of all populations in all samples.
Each row contains the following:
 - sample: sample ID
 - total_count: total cell count in the sample
 - population: immune cell population name
 - count: count of cells in population in sample
 - percentage: relativey frequency of the population in percentage\n
Hover over a column and press the three dots to sort by that column, get basic statistics for the column, etc.
"""
)

pmf = cell_prob_mass(connection)
pmf = pmf[['sample', 'total_count', 'population', 'count', 'percentage']]

st.dataframe(pmf)

connection.close()