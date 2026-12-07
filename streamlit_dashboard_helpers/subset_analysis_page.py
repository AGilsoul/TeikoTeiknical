# Subset analysis page

import streamlit as st
import pandas as pd
import sqlite3
from pathlib import Path

from helpers.params import DB_NAME
from helpers.subset_analysis import get_baseline_data


def main():
    st.set_page_config(layout="wide")

    # Connect to db, don't need to check if it exists, done in entry file
    db_path = Path(DB_NAME)
    connection = sqlite3.connect(db_path)
    connection.execute("PRAGMA foreign_keys = ON")


    st.write('# 4 - Data Subset Analysis')

    st.markdown(
    """
    This is a data subset analysis to understand early treatment effects.
    - First displayed is a subset table containing all Melanoma PBMC samples at baseline (time from treatment start = 0)
    - All of the samples are from patients being treated wtih Miraclib.
    - Below the first table are statistic tables
    - The first statistic table shows number of samples per project from the subset table.
    - The second statistic table shows how many subjects responded to treatment vs didn't respond from the subset table.
    - The third statistic table shows how many subjects were male versus female from the subset table.
    """
    )

    # Get the baseline data for the data subset analysis
    df, samples_per_project, subjects_per_response, subjects_per_sex = get_baseline_data('melanoma', 'miraclib', 'PBMC', connection)

    # Display the data as tables
    st.subheader('Data Subset')
    st.dataframe(df)
    st.subheader('Sample Counts Per Project')
    st.dataframe(pd.DataFrame(samples_per_project))
    st.subheader('Subject Counts Responding vs Non-responding')
    st.dataframe(pd.DataFrame(subjects_per_response))
    st.subheader('Subject Counts Male vs Female')
    st.dataframe(pd.DataFrame(subjects_per_sex))

    connection.close()

if __name__ == '__main__':
    main()
