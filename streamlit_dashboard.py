import streamlit as st
from pathlib import Path

from helpers.params import DB_NAME

db_path = Path(DB_NAME)
if not db_path.exists():
    st.error('Database not found, need to run "make pipeline" to view data analysis.')
    st.stop()

page = st.navigation(
    [
        st.Page('streamlit_dashboard_helpers/homepage.py', title='Homepage'),
        st.Page('streamlit_dashboard_helpers/data_overview_page.py', title='Data Overview'),
        st.Page('streamlit_dashboard_helpers/stat_analysis_page.py', title='Statistical Analysis'),
        st.Page('streamlit_dashboard_helpers/subset_analysis_page.py', title='Data Subset Analysis')
    ]
)

page.run()
