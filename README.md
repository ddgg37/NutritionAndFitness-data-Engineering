Nutrition and Fitness Dashboard

Welcome to my new project! I hope you like it

Introduction

This project is about nutrition information based on the type of exercise you select

Sources

I am getting all Fitness information from 

- Compendium downloaded a csv file and transformed to json
- OpenFood Facts is an API to retrieve Food data


Installation 

requirements.txt

Tests




From now on, I'll follow PEP 8 naming conventions in your Python examples:
- Functions and variables: snake_case
- Classes: PascalCase
- Constants: UPPER_SNAKE_CASE

Pythest run

python -m pytest


Technical reasons

- why _init_ in python
- why test cases

To create database:

python -m src.RunPipeline

Virtual environment

python3 -m venv .venv
sudo apt update
sudo apt install python3-venv python3-pip
source .venv/bin/activate

Installing Requirements

python -m pip install --upgrade pip

python -m pip install -r requirements.txt

run application

python -m streamlit run app.py

