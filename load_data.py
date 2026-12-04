# This file is used to load the data in res/cell-count.csv

import sqlite3
import csv
from pathlib import Path


CSV_FILE_NAME = 'cell-count.csv'
DB_NAME = 'trial-data.db'
    
def make_db(database_name: str, reset: bool=True) -> sqlite3.Connection:
    """Creates a database with the following schema:
    subjects stores (subject (primary key), project, condition, age, sex, treatment, response)
    samples stores (sample (primary key), subject (foreign key to subjects), sample_type, time_from_treatment_start)
    sample_cell_counts stores (cell_count_id (primary key), sample (foreign key to samples), cell_type, count)
    The only value that can be null is response, and that is if no treatment is given, so I am making everythign NOT NULL.

    Args:
        database_name (str): Name of the database to make
        reset (bool, optional): If we want to override a preexisting database. Defaults to True.

    Returns:
        sqlite3.Connection: The connection to the database.
    """
    db_path = Path(database_name)
    if db_path.exists() and reset:
        Path.unlink(db_path)
    
    connection = sqlite3.connect(db_path)
    cursor = connection.cursor()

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
    # samples stores (sample (primary key), subject (foreign key to subjects), sample_type, time_from_treatment_start)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS samples (
            sample TEXT PRIMARY KEY NOT NULL,
            subject TEXT NOT NULL,
            sample_type TEXT NOT NULL,
            time_from_treatment_start INTEGER NOT NULL,
            FOREIGN KEY (subject) REFERENCES subjects(subject)
        )
    """)
    # sample_cell_counts stores (cell_count_id (primary key), sample (foreign key to samples), cell_type, count)
    # I make this unique to ensure that no sample can have two cell counts for one cell type
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sample_cell_counts (
            cell_count_id INTEGER PRIMARY KEY AUTOINCREMENT,
            sample TEXT NOT NULL,
            cell_type TEXT NOT NULL,
            count INTEGER NOT NULL,
            FOREIGN KEY (sample) REFERENCES samples(sample),
            UNIQUE (sample, cell_type)
        )
    """)
    connection.commit()
    return connection


def load_csv_to_db(filename: str, connection: sqlite3.Connection):
    return

def main():
    connection = make_db(DB_NAME)
    load_csv_to_db(CSV_FILE_NAME, connection)
    return


if __name__ == '__main__':
    main()