# Statistical analysis page

import streamlit as st
import pandas as pd
import sqlite3
from pathlib import Path

from helpers.params import DB_NAME, NUM_PLOT_DISP_COLUMNS, POPULATIONS
from helpers.data_analysis import cell_prob_mass


def main():
    st.set_page_config(layout="wide")

    # Connect to db, don't need to check it exists, done at entry file
    db_path = Path(DB_NAME)
    connection = sqlite3.connect(db_path)
    connection.execute("PRAGMA foreign_keys = ON")


    st.write('# 3 - Statistical Analysis')

    st.markdown(
    """
    ## Analysis Overview:
    - The aim of this analysis is to see if Melanoma patient response to Miraclib can be predicted by relative frequency of immmune cell populations.
    - Because we are aiming to predict if they will respond to treatment, all sample immune cell populations are taken at time_since_treatment_start = 0.
    - All samples are PBMC.
    - For this analysis, the null hypothesis is that there is no significant difference in sample immune cell counts at time_since_treatment_start = 0 for any cell population between subjects who responded and subjects who didn't respond.
    \n## Methods Overview:
    - For each immune cell population, a significant difference is determined through a Mann-Whitney U Test.
    - The level of significance, α, is set to 0.05.
    - Because we do 5 U tests (one for each cell population), the chance of a false-positive increase, so α is adjusted with the Benjamini-Hochberg method.
    - As a result, each test shows a different value of α as intended with Benjamini-Hochberg.
    \n## Analysis Conclusions:
    - We fail to reject the null hypothesis. For all immune cell populations, the p-value of the statistic test was greater than α.
    - At this point, there isn't evidence to say there is a significant difference between responders and non-responders in any immune cell population.
    \n## Plot Overview:
    - The boxplots shown in these figures take data from the relative frequencies for each immune cell population.
    - Each figure compares the relative frequency boxplots of subjects who responded to treatment vs those who didn't.
    """
    )

    # Get the amount of tests to show (one for each population)
    test_indices = list(range(len(POPULATIONS)))

    # Get the plot paths from the test_results table
    plot_paths = pd.read_sql_query(
        f"""
    SELECT plot_path FROM test_results
    WHERE test_id IN ({', '.join(str(idx) for idx in test_indices)}) 
    """, connection
    )['plot_path'].tolist()

    # Make sure there are plots to plot
    if len(plot_paths) == 0:
        st.error('No relative frequency plots found, need to run "make pipeline" to view data analysis.')

    cols = st.columns(NUM_PLOT_DISP_COLUMNS)

    # Now display each plot
    for plot_idx in range(len(plot_paths)):
        path = Path(plot_paths[plot_idx])
        if not path.exists():
            st.error('Missing relative frequency plot, need to run "make pipeline" to view data analysis.')
        with cols[plot_idx % NUM_PLOT_DISP_COLUMNS]:
            st.image(plot_paths[plot_idx])

    connection.close()

if __name__ == '__main__':
    main()
