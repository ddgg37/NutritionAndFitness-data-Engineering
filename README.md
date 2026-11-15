Nutrition and Fitness Dashboard

Welcome to my new project! I hope you like it

-- Introduction - how does it work

This project is about nutrition information based on the type of exercise you select

-- Sources

I am getting all Fitness information from 
- Compendium downloaded a csv file and transformed to json
- OpenFood Facts is an API to retrieve Food data


--- App concepts to know

BMR (Basal Metabolic Rate): Energy needed at complete rest for essential functions such as breathing, circulation and maintaining body temperature.

activity factor: Sedentary 1.2

Male: BMR = 10W + 6.25H - 5A + 5

Female: BMR = 10W + 6.25H - 5A - 161

text{Daily Calories} = (BMR \times 1.2) + \text{Net Exercise Calories}



-- How to run the app

To create database:

python -m src.RunPipeline
python -m streamlit run app.py


-- Technical development and code structure

- Technologies used

Git, Python, VScode, Duckdb (extension)


Functions and variables: snake_case
requirements.txt
Pythest run

python -m pytest

- Recommendation

 Virtual environment

python3 -m venv .venv
sudo apt update
sudo apt install python3-venv python3-pip
source .venv/bin/activate

 Installing Requirements

python -m pip install --upgrade pip
python -m pip install -r requirements.txt

