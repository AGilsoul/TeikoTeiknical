# Teiko Teiknical Bob Loblaw Clinical Trial Data Analysis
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
```
make dashboard
```

## Dasbhoard Usage
### Homepage
The homepage provides a brief overview of the project. The left sidebar, when opened, will display tabs to the next pages.
### Data Overview
This page shows a brief overview of the data in a table with the following columns: 
```
sample, total_count, population, count, percentage
```
The percentage represents the relative frequency of the specific immune cell population w.r.t. the total immune cell population, for each sample. Because this is essentialy just a probability mass function for each sample, I felt it was best displayed in this format.
### Statistical Analysis
This page shows the results of a statistical analysis. The analysis compares PBMC samples from responders and non-responders to Miraclib treatment from patients with Melanoma. The boxplots containing the results of this analysis are also displayed beneath the details.
### Subset Analysis
This page shows an analysis of a subset of the data: all PBMC samples of Melanoma patients treated with Miraclib at baseline. It displays this subset as a table. Below this, is three tables answering the questions, "how many samples are in each project," "how many subjects responded and how many didn't", and how many subjects were male/female."

## Analysis Details
### 

