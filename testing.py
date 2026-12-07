# This file contains tests to make sure I don't break anything as I go

import pytest
import load_data
import pandas as pd
import sqlite3

from helpers.data_analysis import cell_prob_mass, u_test


TEST_SUBJECT1 = {
    'subject': 'sbj106',
    'project': 'prj1',
    'condition': 'melanoma',
    'age': 62,
    'sex': 'M',
    'treatment': 'miraclib',
    'response': 'yes'
}
TEST_SUBJECT2 = {
    'subject': 'sbj1059',
    'project': 'prj1',
    'condition': 'healthy',
    'age': 59,
    'sex': 'M',
    'treatment': 'none',
    'response': None
}
TEST_SAMPLE_META = {
    'sample': 'sample00489',
    'subject': 'sbj1057',
    'sample_type': 'PBMC',
    'time_from_treatment_start': 0
}
TEST_SAMPLE_CELL_COUNTS = {
    'sample': 'sample00489',
    'b_cell': 10756, 
    'cd8_t_cell': 20758, 
    'cd4_t_cell': 37886, 
    'nk_cell': 17573, 
    'monocyte': 15605,
    'total_count': 102578
}

NUM_SAMPLES = 10500
NUM_SUBJECTS = 3500
TABLE_NAMES = ['subjects', 'sample_meta', 'sample_cell_counts']
POPULATIONS = ['b_cell', 'cd8_t_cell', 'cd4_t_cell', 'nk_cell', 'monocyte']

# This contains all the tests for load_data.py
class TestsLoadData:
    # Check that all tables are made
    def test_tables_made(self):
        load_data.main()
        connection = sqlite3.connect(load_data.DB_NAME)
        # Just make sure they aren't empty
        for name in TABLE_NAMES:
            df = pd.read_sql_query(f'SELECT * FROM {name}', connection)
            assert not df.empty
        connection.close()

    # Check that all tables have the right number of entries
    def test_table_amts(self):
        load_data.main()
        connection = sqlite3.connect(load_data.DB_NAME)

        # Check all the lengths
        subject_df = pd.read_sql_query('SELECT * FROM subjects', connection)
        assert len(subject_df) == NUM_SUBJECTS

        sample_meta_df = pd.read_sql_query('SELECT * FROM sample_meta', connection)
        assert len(sample_meta_df) == NUM_SAMPLES

        sample_cell_counts_df = pd.read_sql_query('SELECT * FROM sample_cell_counts', connection)
        assert len(sample_cell_counts_df) == 5 * NUM_SAMPLES

        connection.close()

    # Check that subject table values are stored right in the db
    def test_subject_values(self):
        load_data.main()
        connection = sqlite3.connect(load_data.DB_NAME)

        # Check all values match
        test_sbj = TEST_SUBJECT1['subject']
        subject_df = pd.read_sql_query(
            f'SELECT * FROM subjects WHERE subject = "{test_sbj}"', connection)
        assert len(subject_df) == 1
        for key in TEST_SUBJECT1.keys():
            assert subject_df[key][0] == TEST_SUBJECT1[key]

        connection.close()

    # Check that subject with NULL table values are stored right in the db
    def test_null_subject_values(self):
        load_data.main()
        connection = sqlite3.connect(load_data.DB_NAME)

        # Check all values match
        test_sbj = TEST_SUBJECT2['subject']
        subject_df = pd.read_sql_query(
            f'SELECT * FROM subjects WHERE subject = "{test_sbj}"', connection)
        assert len(subject_df) == 1
        for key in TEST_SUBJECT2.keys():
            assert subject_df[key][0] == TEST_SUBJECT2[key]

        connection.close()

    # Check that sample metadata values are stored right in the db
    def test_sample_meta_values(self):
        load_data.main()
        connection = sqlite3.connect(load_data.DB_NAME)

        # Check all values match
        test_sample = TEST_SAMPLE_META['sample']
        sample_df = pd.read_sql_query(
            f'SELECT * FROM sample_meta WHERE sample = "{test_sample}"', connection)
        assert len(sample_df) == 1
        for key in TEST_SAMPLE_META.keys():
            assert sample_df[key][0] == TEST_SAMPLE_META[key]

        connection.close()

    # Check that sample cell count values are stored right in the db
    def test_sample_cell_counts_values(self):
        load_data.main()
        connection = sqlite3.connect(load_data.DB_NAME)

        # Check all values match
        test_sample = TEST_SAMPLE_CELL_COUNTS['sample']
        sample_df = pd.read_sql_query(
            f'SELECT * FROM sample_cell_counts WHERE sample = "{test_sample}"', connection)
        assert len(sample_df) == 5
        print(sample_df)
        for type in POPULATIONS:
            sample_df = pd.read_sql_query(
                f'SELECT * FROM sample_cell_counts WHERE sample = "{test_sample}" AND population = "{type}"', connection)
            assert sample_df['count'][0] == TEST_SAMPLE_CELL_COUNTS[type]

        connection.close()

# Contains tests for data_analysis.py
class TestDataAnalysis:
    # Ensures that the pmf data is calculated and gathered correctly
    def test_pmf(self):
        load_data.main()
        connection = sqlite3.connect(load_data.DB_NAME)

        # Get the PMF data, sort by sample
        pmf = cell_prob_mass(connection)
        pmf = pmf[pmf['sample'] == TEST_SAMPLE_CELL_COUNTS['sample']]
        # Now check that total counts, population counts, and percentages are correct
        for pop in POPULATIONS:
            assert pmf[pmf['population'] == pop]['total_count'].values[0] == TEST_SAMPLE_CELL_COUNTS['total_count']
            assert pmf[pmf['population'] == pop]['count'].values[0] == TEST_SAMPLE_CELL_COUNTS[pop]
            assert round(pmf[pmf['population'] == pop]['percentage'].values[0], 2) == round(TEST_SAMPLE_CELL_COUNTS[pop] / TEST_SAMPLE_CELL_COUNTS['total_count'] * 100, 2)

        connection.close()

    # Tests that two same datasets have no significant difference
    def test_u_same(self):
        data = {'group': [1, 2, 3, 4, 5]}
        result = u_test(data, data)
        assert not result['group']['significant']

    # Tests that two obviously different datasets have a significant difference
    def test_u_diff(self):
        data1 = {'group': [1, 2, 3, 4, 5]}
        data2 = {'group': [-1, -2, -3, -4, -5]}
        result = u_test(data1, data2)
        assert result['group']['significant']
