# Homepage for the dashboard

import streamlit as st


def main():
    st.set_page_config(layout="wide")

    st.write(f'# Loblaw Bio Clinical Trial Data Analysis')

    st.markdown(
        """
    This dashboard is for viewing the Loblaw Bio Clinical Trial Data.
    The column on the left has tabs to view three different sections:
    - Data overview of relative frequency of each cell population in a sample.
    - Statistical analysis of Melanoma patients receiving Miraclib to predict response to treatment (PBMC samples only).
    - Data subset analysis of PBMC samples at baseline for subjects with melanoma treated with miraclib.
    """
    )

if __name__ == '__main__':
    main()
