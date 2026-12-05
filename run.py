import sqlite3
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

from data_analysis import cell_prob_mass, collect_stats
from load_data import make_and_fill_db

from params import DB_NAME, CSV_FILE_NAME

def data_overview(pmf: pd.DataFrame):
    """Prints out an overview of the data to the console.

    Args:
        pmf (pd.DataFrame): DataFrame with PMFs to print out.
    """
    print('-------------------------------------------')
    print(f'Data Overview:')
    data_overview = pmf[['sample', 'total_count', 'population', 'count', 'percentage']].sort_values(by='sample')
    print(data_overview)

def statistical_analysis(pmf: pd.DataFrame):
    """This outputs data and plots of the relative frequencies for PBMC samples receiving Miraclib treatment for Melanoma
    and compares responders with non-responders,and shows if there is a significant difference or not.

    Args:
        pmf (pd.DataFrame): Probability mass functions of relative cell frequencies for each sample.
    """
    print('-------------------------------------------')
    print(f'Statistical Analysis:')
    print(f' Significant difference between responding and non-responding groups determined with a Mann-Whitney U Test.')
    print(f' Samples are of type PBMC, taken from Melanoma subjects receiving Miraclib treatment.')
    print(f' α values adjusted with the Benjamini Hochberg method to account for false positives from consecutive tests.')
    print(f' Results:')
    # Get the stats
    u_test_results, yes_pmfs, no_pmfs = collect_stats(pmf)

    # Get all subplots, set title
    fig, ax, = plt.subplots(1, len(u_test_results), figsize=(20,5), layout='constrained')
    fig.suptitle('Relative Frequency Boxplots of Responders vs Non-responders for Cell Population Types\nFor Miraclib Treatment of Melanoma From PBMC Samples\nBenjamini-Hochberg Adjusted α for False Discovery')

    # For every population, make the subplot comparing boxplots of responding and non-responding groups
    ax_idx = 0
    max_pop_text_len = max([len(pop) for pop in u_test_results.keys()])
    for pop in u_test_results.keys():
        # Also print information on the comparison for the population
        print(f'  {pop:{max_pop_text_len}} p-value: {u_test_results[pop]['p-value']:.3f}, α: {u_test_results[pop]['crit-value']:.3f}, {'sig. diff (p <= α)' if u_test_results[pop]['significant'] else 'no sig. diff (p > α)'}')

        # Make the boxplot
        ax[ax_idx].boxplot([yes_pmfs[pop], no_pmfs[pop]], widths=[0.5, 0.5])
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
    plot_path = Path('out/rel_freq_boxplots.png')
    plt.savefig(plot_path)
    plt.show()


def main():
    try:
        connection = make_and_fill_db(DB_NAME, CSV_FILE_NAME)
    except Exception as e:
        # Don't need to close the connection here cus it is closed in make_and_fill_db in case of errors
        print(f'Failed to make database with exception: {e}')
        return

    # Get the PMFs for each sample
    pmf = cell_prob_mass(connection)

    # Run the data overview
    data_overview(pmf)
    # Run the statistical analysis
    statistical_analysis(pmf)
    
    connection.close()
    return

if __name__ == '__main__':
    main()