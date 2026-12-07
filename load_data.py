# This file is used to load the data in res/cell-count.csv

import sqlite3
import pandas as pd
import numpy as np
from pathlib import Path

from helpers.params import DB_NAME, CSV_FILE_NAME

    
def make_db(database_name: str, reset: bool=True) -> sqlite3.Connection:
    """Creates a database with the following schema:
    subjects stores (subject (primary key), project, condition, age, sex, treatment, response)
    sample_meta stores (sample (primary key), subject (foreign key to subjects), sample_type, time_from_treatment_start)
    sample_cell_counts stores (cell_count_id (primary key), sample (foreign key to samples), population, count)
        this is another table because it allows for an arbitrary number of populations, as opposed to a column for each population
    stat_tests stores (test_id (primary key), condition, treatment, sample_type, population)
    test_results (result_id (primary key), test_id (foreign key), n1, n2, p-value, alpha, significant, plot_path)
    The only value that can be null is response, and that is if no treatment is given, so I am making everythign NOT NULL.

    Args:
        database_name (str): Name of the database to make.
        reset (bool, optional): If we want to override a preexisting database. Defaults to True.

    Returns:
        sqlite3.Connection: The connection to the database.
    """
    # First reset the database if need be (should be true for my case here always)
    db_path = Path(database_name)
    if db_path.exists() and reset:
        Path.unlink(db_path)
    
    connection = sqlite3.connect(db_path)
    connection.execute("PRAGMA foreign_keys = ON")
    cursor = connection.cursor()

    try:
        # subjects stores (subject, project, condition, age, sex, treatment, response)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS subjects (
                subject TEXT PRIMARY KEY NOT NULL,
                project TEXT NOT NULL,
                condition TEXT NOT NULL,
                age INTEGER NOT NULL,
                sex TEXT NOT NULL,
                treatment TEXT NOT NULL,
                response TEXT
            )
        """)
        # sample_meta stores (sample (primary key), subject (foreign key to subjects), sample_type, time_from_treatment_start)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sample_meta (
                sample TEXT PRIMARY KEY NOT NULL,
                subject TEXT NOT NULL,
                sample_type TEXT NOT NULL,
                time_from_treatment_start INTEGER NOT NULL,
                FOREIGN KEY (subject) REFERENCES subjects(subject)
            )
        """)
        # sample_cell_counts stores (cell_count_id (primary key), sample (foreign key to sample_meta), population, count)
        # I make this unique to ensure that no sample can have two cell counts for one cell type
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sample_cell_counts (
                cell_count_id INTEGER PRIMARY KEY AUTOINCREMENT,
                sample TEXT NOT NULL,
                population TEXT NOT NULL,
                count INTEGER NOT NULL,
                FOREIGN KEY (sample) REFERENCES sample_meta(sample),
                UNIQUE (sample, population)
            )
        """)
        # stat_tests stores (test_id (primary key), condition, treatment, sample_type, population)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS stat_tests (
                test_id INTEGER PRIMARY KEY AUTOINCREMENT,
                condition TEXT NOT NULL,
                treatment TEXT NOT NULL,
                sample_type TEXT NOT NULL,
                population TEXT NOT NULL
            )
        """)
        # test_results (result_id (primary key), test_id (foreign key), n1, n2, p-value, alpha, significant, plot_path)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS test_results (
                result_id INTEGER PRIMARY KEY AUTOINCREMENT,
                test_id INTEGER NOT NULL,
                n1 INTERGER NOT NULL,
                n2 INTERGER NOT NULL,
                p_value FLOAT NOT NULL,
                alpha FLOAT NOT NULL,
                significant INTEGER NOT NULL,
                plot_path TEXT NOT NULL,
                FOREIGN KEY (test_id) REFERENCES stat_tests(test_id)
            )
        """)
        connection.commit()
        return connection
    except Exception as e:
        connection.close()
        raise e

def load_csv_to_db(filename: str, connection: sqlite3.Connection):
    """Loads a .csv file into the sqlite3 database in connection.

    Args:
        filename (str): .csv file to load.
        connection (sqlite3.Connection): Connection to the sqlite3 database.

    Raises:
        FileNotFoundError: Raised if the .csv file cannot be found.
    """
    # First make sure the csv file exists
    csv_file = Path(f'res/{filename}')
    if not csv_file.exists():
        raise FileNotFoundError(f'The file: {filename} was not found at the path "res/{filename}"!')

    cursor = connection.cursor()

    # First convert the csv file into a Pandas DataFrame so itll be easier to manipulate
    df = pd.read_csv(csv_file)
    # Now get just the subject data
    subjects_data = df[['subject', 'project', 'condition', 'age', 'sex', 'treatment', 'response']].drop_duplicates().values.tolist()
    cursor.executemany("""
        INSERT INTO subjects 
        (subject, project, condition, age, sex, treatment, response)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, subjects_data)
    
    # Now get just the sample metadata
    sample_meta_data = df[['sample', 'subject', 'sample_type', 'time_from_treatment_start']].drop_duplicates().values.tolist()
    cursor.executemany("""
        INSERT INTO sample_meta
        (sample, subject, sample_type, time_from_treatment_start)
        VALUES (?, ?, ?, ?)
    """, sample_meta_data)

    # Now we need cell counts for every sample and cell type
    cell_types = ['b_cell', 'cd8_t_cell', 'cd4_t_cell', 'nk_cell', 'monocyte']
    for type in cell_types:
        cell_count_data = df[['sample', type]].rename(columns={'sample': 'sample', type: 'count'})
        cell_count_data['population'] = type
        cell_count_data = cell_count_data.values.tolist()
        cursor.executemany("""
            INSERT INTO sample_cell_counts
            (sample, count, population)
            VALUES (?, ?, ?)
        """, cell_count_data)
    connection.commit()

def make_and_fill_db(db_name: str, csv_file: str) -> sqlite3.Connection:
    """Creates the database and fills it from the csv data

    Args:
        db_name (str): Filename of the database to create and fill.
        csv_file (str): Filename of the csv file to load.

    Raises:
        e: Passes forward any exceptions from load_csv_to_db.

    Returns:
        sqlite3.Connection: The created connection.
    """
    # Make the database and create the connection to it
    connection = make_db(db_name)
    # Try to load the csv file to the db
    try:
        load_csv_to_db(csv_file, connection)
        return connection
    except Exception as e:
        connection.close()
        raise e

def main():
    # Get the connection after making and filling the db
    connection = make_and_fill_db(DB_NAME, CSV_FILE_NAME)
    # Close the connection
    connection.close()


if __name__ == '__main__':
    main()