import streamlit as st

page = st.navigation(
    [
        st.Page('streamlit_dashboard/homepage.py', title='Homepage'),
        st.Page('streamlit_dashboard/data_overview_page.py', title='Data Overview'),
        st.Page('streamlit_dashboard/stat_analysis_page.py', title='Statistical Analysis'),
        st.Page('streamlit_dashboard/subset_analysis_page.py', title='Data Subset Analysis')
    ]
)

page.run()
