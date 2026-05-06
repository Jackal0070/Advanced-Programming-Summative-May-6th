# Advanced-Programming-Summative-May-6th
# Purpose
The software is a command line prototype for ingesting pipeline metadata and raising alerts.
As the application is a prototype it uses JSON file storage for simplicity and to test the application works.
At the current stage this application is not ideal for large volumes of pipeline data.

# Requirements
The application was developed using python 3.
The application only uses standard python modules so no external packages need to be installed.

# How to Run
1) Clone or download the repository
2) Open the project folder in the terminal
3) Run the main application (main.py)

# Features
- Logging pipeline runs
- Searching pipeline runs by name
- View all failed runs across the application
- View all runs that exceeded the defined threshold
- An alert dashboard which covers failed runs, runtime breaches and repeated failures within a 24 hour rolling window
- List every unique pipeline that is stored

# Storage
Pipelines are stored locally in data/pipeline_runs.json, if this folder does not exist, the application will create the folder when a run is logged


# Structure
- main.py: Controller with input and output
- validation.py: Input validation
- file_storage: Reads and writes into a JSON file 
- models.py: Serialisation methods and dataclass objects
- exceptions.py: Custom exceptions 

- testing_validation.py: Unit tests for validation
- testing_monitoring.py: Unit tests for monitoring 

# Code References
Wei, C., Xiao, L., Yu, T., Wong, S. and Clune, A., 2025. How do developers structure unit test cases? an empirical analysis of the aaa pattern in open source projects. IEEE Transactions on Software Engineering, 51(4), pp.1007-1038.

