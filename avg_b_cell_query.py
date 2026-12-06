# This file gets the average number of b cells for all melanoma males at baseline time

import sqlite3
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

from helpers.data_analysis import cell_prob_mass, u_test, db_store_u_test
from helpers.subset_analysis import get_baseline_data
from helpers.file_io import write_str_to_file
from load_data import make_and_fill_db
from helpers.params import DB_NAME, CSV_FILE_NAME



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

    # Gets b cell counts for all melanoma males at baseline time
    df = pd.read_sql_query(
        """
        SELECT 
            sample_cell_counts.count
        FROM sample_cell_counts
        INNER JOIN sample_meta on sample_meta.sample = sample_cell_counts.sample
        INNER JOIN subjects on subjects.subject = sample_meta.subject
        WHERE subjects.sex = 'M' AND subjects.condition = 'melanoma' AND sample_meta.time_from_treatment_start = 0 AND sample_cell_counts.population = 'b_cell'
        """, 
        connection)

    # Then jsut compute the mean
    print(df['count'].mean())

    connection.close()
    return

if __name__ == '__main__':
    main()