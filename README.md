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