# This file has code to make a boxplot comparing two series

import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path


def make_boxplot(data1: pd.Series, data2:pd.Series, label1: str, label2: str, 
                 title: str, ylabel: str, stat_text: str, res_text: str, plot_path: Path):
    """Makes a boxplot comparing two series used in a statistical test, saves it to a file specified by plot_path.

    Args:
        data1 (pd.Series): Series 1.
        data2 (pd.Series): Series 2.
        label1 (str): Label for series 1.
        label2 (str): Label for series 2.
        title (str): Title of the plot.
        ylabel (str): Label for the y-axis.
        stat_text (str): Text describing the statistic values from the test.
        res_text (str): Text describing any results from the test.
        plot_path (Path): Path to save the plot to.
    """
    # Create the boxplot
    plt.boxplot([data1, data2], widths=[0.5, 0.5], tick_labels=[label1, label2])
    
    # Labeling 
    plt.title(title, wrap=True)
    plt.ylabel(ylabel)

    # Show the critical value, p value, and significance of each population comparison
    plt.text(0.5, 0.935, 
                stat_text,
                ha='center', va='center', 
                verticalalignment='top',
                horizontalalignment='right',
                transform=plt.gca().transAxes,
                bbox=dict(
                    facecolor='white',
                    edgecolor='black',
                    alpha=0.25
                ))
    plt.text(0.5, 0.6,
                res_text,
                ha='center', va='center',
                transform=plt.gca().transAxes)
    
    # Now save the plot!
    plt.savefig(plot_path, dpi=300)
    # Clear the figure for the next plot to save
    plt.clf()