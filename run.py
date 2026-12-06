# This file runs all the parts in order, and writes the outputs to files

import sqlite3
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

from helpers.data_analysis import cell_prob_mass, u_test, db_store_u_test
from helpers.subset_analysis import get_baseline_data
from helpers.file_io import write_str_to_file
from load_data import make_and_fill_db
from helpers.params import DB_NAME, CSV_FILE_NAME, POPULATIONS


def data_overview(pmf: pd.DataFrame) -> str:
    """Prints out an overview of the data to the console.

    Args:
        pmf (pd.DataFrame): DataFrame with PMFs to print out.
    
    Returns:
        str: The output string of the overview.
    """
    print('-------------------------------------------')
    out_str = f'Data Overview:'
    data_overview = pmf[['sample', 'total_count', 'population', 'count', 'percentage']].sort_values(by='sample')
    out_str += f'\n{data_overview}'
    print(out_str)
    return out_str

def statistical_analysis(pmf: pd.DataFrame, connection: sqlite3.Connection) -> str:
    """This outputs data and plots of the relative frequencies for PBMC samples receiving Miraclib treatment for Melanoma
    and compares responders with non-responders,and shows if there is a significant difference or not.

    Args:
        pmf (pd.DataFrame): Probability mass functions of relative cell frequencies for each sample.

    Returns:
        str: Summary of the statistical analysis
    """
    print('-------------------------------------------')
    out_str =f'Statistical Analysis:'
    out_str += f'\n Significant difference between responding and non-responding groups determined with a Mann-Whitney U Test.'
    out_str += f'\n Samples are of type PBMC, taken from Melanoma subjects receiving Miraclib treatment.'
    out_str += f'\n α values adjusted with the Benjamini Hochberg method to account for false positives from consecutive tests.'
    out_str += f'\n Results:'
    
    # Only get the PMFs for samples where the patient has melanoma, they are treated with miraclib, and the sample type is PBMC
    pmf_filtered = pmf[(pmf['condition'] == 'melanoma') & (pmf['treatment'] == 'miraclib') & (pmf['sample_type'] == 'PBMC')]

    # Split the data based population and whether they responded to treatment or not, and get the percentages 
    pmf_yes = {pop: pmf_filtered[(pmf_filtered['response'] == 'yes') & (pmf_filtered['population'] == pop)]['percentage'] for pop in POPULATIONS}
    pmf_no = {pop: pmf_filtered[(pmf_filtered['response'] == 'no') & (pmf_filtered['population'] == pop)]['percentage'] for pop in POPULATIONS}
    
    # Get the stats
    u_test_results = u_test(pmf_yes, pmf_no)
    
    # Write the test results to the database
    db_store_u_test(u_test_results, 'miraclib', 'melanoma', 'PBMC', connection)
    print(f'U-test results stored in database.')

    # Get all subplots, set title
    fig, ax, = plt.subplots(1, len(u_test_results), figsize=(20,5), layout='constrained')
    fig.suptitle('Relative Frequency Boxplots of Responders vs Non-responders for Cell Population Types\nFor Miraclib Treatment of Melanoma From PBMC Samples\nBenjamini-Hochberg Adjusted α for False Discovery')

    # For every population, make the subplot comparing boxplots of responding and non-responding groups
    ax_idx = 0
    max_pop_text_len = max([len(pop) for pop in u_test_results.keys()])
    for pop in u_test_results.keys():
        # Also print information on the comparison for the population
        out_str += f'\n  {pop:{max_pop_text_len}} p-value: {u_test_results[pop]['p-value']:.3f}, α: {u_test_results[pop]['crit-value']:.3f}, {'sig. diff (p <= α)' if u_test_results[pop]['significant'] else 'no sig. diff (p > α)'}'

        # Make the boxplot
        ax[ax_idx].boxplot([pmf_yes[pop], pmf_no[pop]], widths=[0.5, 0.5])
        # Labeling 
        ax[ax_idx].set_title(f'{pop} rel. freq.')
        ax[ax_idx].set_xticklabels(['Responding', 'Non-responding'])
        ax[ax_idx].set_ylabel('Percentage')
        # Show the critical value, p value, and significance of each population comparison
        ax[ax_idx].text(0.5, 0.935, 
                        f'BH α: {u_test_results[pop]['crit-value']:.3f}\np-value: {u_test_results[pop]['p-value']:.3f}',
                        ha='center', va='center', 
                        verticalalignment='top',
                        horizontalalignment='right',
                        transform=ax[ax_idx].transAxes,
                        bbox=dict(
                            facecolor='white',
                            edgecolor='black',
                            alpha=0.25
                        ))
        ax[ax_idx].text(0.5, 0.6,
                        f'{'Sig. diff\n(p <= α)' if u_test_results[pop]['significant'] else 'No sig. diff\n(p > α)'}',
                        ha='center', va='center',
                        transform=ax[ax_idx].transAxes)
        ax_idx += 1

    # Now save the plot!
    print(out_str)
    plot_path = Path('out/rel_freq_boxplots.png')
    plt.savefig(plot_path)
    return out_str

def data_subset_analysis(connection: sqlite3.Connection) -> str:
    """Prints out the results of the Data Subset Analysis.

    Args:
        connection (sqlite3.Connection): Connection to db.

    Returns:
        str: String containing the results of the Data Subset Analysis
    """
    print('-------------------------------------------')
    out_str = f'Data Subset Analysis:\n All Melanoma PBMC Samples Treated with Miraclib at Baseline:'
    # Get all the baseline data
    df, proj_count, resp_count, sex_count = get_baseline_data('melanoma', 'miraclib', 'PBMC', connection)
    # Now print it all out
    out_str += f'\n{df}\n Samples per project:'

    for proj in proj_count.index:
        out_str += f'\n  {proj}: {proj_count[proj]}'
    out_str += f'\n Samples per response:'
    for resp in resp_count.index:
        out_str += f'\n  {resp}: {resp_count[resp]}'
    out_str += f'\n Samples per sex:'
    for sex in sex_count.index:
        out_str += f'\n  {sex}: {sex_count[sex]}'
    print(out_str)
    return out_str

def main():
    # Pandas options for better writing of data to output files
    pd.set_option('display.max_columns', None)
    pd.set_option('display.expand_frame_repr', False)
    try:
        connection = make_and_fill_db(DB_NAME, CSV_FILE_NAME)
    except Exception as e:
        # Don't need to close the connection here cus it is closed in make_and_fill_db in case of errors
        print(f'Failed to make database with exception: {e}')
        return

    # Get the PMFs for each sample
    pmf = cell_prob_mass(connection)

    # Run the data overview
    overview_res = data_overview(pmf)
    write_str_to_file('2 Initial Analysis - Data Overview.txt', overview_res)

    # Run the statistical analysis
    analysis_res = statistical_analysis(pmf, connection)
    write_str_to_file('3 Statistical Analylsis.txt', analysis_res)

    # Run the subset analysis
    subset_res = data_subset_analysis(connection)
    write_str_to_file('4 Data Subset Analysis.txt', subset_res)
    
    connection.close()
    return

if __name__ == '__main__':
    main()