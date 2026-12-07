# Teiko Teiknical Bob Loblaw Clinical Trial Data Analysis
## [Usage Instruction](#usage-instructions) | [Pipeline Outputs](#pipeline-outputs) | [Dashboard Usage](#dashboard-usage) | [Statistical Analysis Details](#statistical-analysis-details) | [Subset Analysis Details](#subset-analysis-details) | [Repository Structure](#repository-structure) | [Database Design](#database-design)
### Brief Overview:
This repo contains the code required to run the Teiko Teiknical Bob Loblaw Clinical Trial Data Analysis in GitHub Codespaces. It can create a trial-data.db database from the given .csv file, run a data pipeline to perform analyses on the data, and it can display a dashboard for viewing of the data, with pages corresponding to parts 2-4.
## Usage Instructions
### Setup
Run the following command to install all dependencies needed to run the project.
```
make setup
```
### Running the Pipeline
The following command builds the data pipeline and produces results in the `out` folder.
```
make pipeline
```
### Starting the Dashboard
This command starts the dashboard, and provides a link to it in the terminal.
The link will be http://localhost:8501
```
make dashboard
```
### Extra: Testing
I added tests to make sure code didn't break as I go, and also as some quick checks at the end to make sure certain things worked as I expected they would. They can be run with the following commands.
```
make test
```

## Pipeline Outputs
### trial-data.db
This is the actual database based on the schema detailed at the bottom of the README, created from functions in load_data.py based on data in res/cell-count.csv
### out/2 Initial Analysis - Data Overview.txt
This file contains a brief summary the data, with relative frequencies for each sample included.
### out/3 Statistical Analysis.txt
This file contains the results of the statistical analysis, along with a brief description of the methods uses.
### out/4 Data Subset Analysis.txt
This file contains a brief summary of the Melanoma PBMC samples treated with Miraclib at baseline.
It also details the number of samples per project, number of subjects who responded/didn't respond, and number of subjects per sex.
### out/Avg B-Cell Query.txt
This file displays the average number of b-cells in samples at baseline taken from all melanoma males who responded to treatment.
### out/rel_freq_plots
This folder stores all boxplots, representing the results of the U tests performed in the statistical analysis.

## Dashboard Usage
All tables shown in the dashboard can e sorted by column, have basic statistics shown, etc. by clicking on the three dots in the column.
### Homepage
The homepage provides a brief overview of the project. The left sidebar, when opened, will display tabs to the next pages.
### Data Overview
This page shows a brief overview of the data in a table with the following columns: 
```
sample, total_count, population, count, percentage
```
The percentage represents the relative frequency of the specific immune cell population w.r.t. the total immune cell population, for each sample. Because this is essentialy just a probability mass function for each sample, I felt it was best displayed in this format.
### Statistical Analysis
This page shows the results of the statistical analysis, along with the methods and conclusions. The analysis compares PBMC samples from responders and non-responders to Miraclib treatment from patients with Melanoma. The boxplots containing the results of this analysis are also displayed beneath the details.
### Subset Analysis
This page shows an analysis of a subset of the data: all PBMC samples of Melanoma patients treated with Miraclib at baseline. It displays this subset as a table. Below this, is three tables answering the questions, "how many samples are in each project," "how many subjects responded and how many didn't", and how many subjects were male/female."

## Statistical Analysis Details
### Statistical Analysis Experiment
The null hypothesis I chose for the experiment is: there is no significant difference in sample immune cell counts at time_from_treatment_start = 0 for any cell population between subjects who responded and subjects who didn't respond.
I chose baseline time, because the aim of the test is to see if we can predict subject response based on immune cell counts. If the treatment affects immune cell counts, then using data from after it is administered may influence the conclusions!
### Statistical Analysis Test
Although the data at first appeared normally distributedd, I wasn't convinced that it was close enough, so I chose to use a Mann-Whitney U Test.
For α, I chose 0.05. Because I am doing repeated tests (one for each population), I also used the Benjamini-Hochberg method to adjust α values for each test to reduce the likelihood of any false positives.
### Statistical Analysis Conclusions
I failed to reject the null hypothesis. None of the cell populations showed a significant difference between responders and non-responders.

## Subset Analysis Details
### Subset Data
The data in the subset pertains to all Melanoma PBMC samples at baseline from patients treated with Miraclib.
### Additional Queries
The subset analysis also answers questions about the subset:
- How many samples belong to each project.
- How many subjects are responders and non-responders.
- How many subjects are male and female.

## Repository Structure
```
.
├── Makefile
├── README.md
├── helpers
│   ├── data_analysis.py
│   ├── file_io.py
│   ├── make_boxplot.py
│   ├── params.py
│   └── subset_analysis.py
├── load_data.py
├── out
│   └── rel_freq_plots
├── requirements.txt
├── res
│   ├── SchemaDiagram.png
│   └── cell-count.csv
├── run.py
├── streamlit_dashboard.py
├── streamlit_dashboard_helpers
│   ├── data_overview_page.py
│   ├── homepage.py
│   ├── stat_analysis_page.py
│   └── subset_analysis_page.py
└── testing.py
```


## Database Design
This schema was generated by pasting the CREATE TABLE statements into DrawSQL.
![](res/SchemaDiagram.png)
### Clinical Data Tables
All of these store the information contained in Bob Loblaw's clinical trial.
#### subjects Table
Stores information on every subject, so that it isn't duplicated in every sample produced by the subject.
#### sample_meta Table
Stores information about each sample that isn't used for statistics (identifier and categorical data).
#### sample_cell_counts Table
Each row pertains to an immune cell population for a sample, and contains identifying info and the population count for the sample. This is in a separate table because if at any point I needed to analyze data from more populations, I wouldn't need to add another column! Just another entry per cell, so no need to change the schema.
### Statistical Test Tables
These tables I created with the idea in mind that if I wanted to store statistical test results for use in the future, it would be good to have their results in a table. 
#### stat_tests Table
This stores information on each statistic test done. It contains information on what subject filters were applied and what sample population was tested.
#### test_results Table
This stores the quantitative info and results for each test. It also stores the path to the boxplot diagram for each test.
