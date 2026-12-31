

# Nutrition and Fitness App


## Table of Contents

- [Introduction](#introduction-to-nutrition-and-fitness-dashboard)
- [How does it work](#how-does-it-work)
- [Data Sources](#data-sources)
- [How data is structured](#how-data-is-structured)
  - [Medallion structure](#medallion-structure)
  - [Database Model](#database-model)
- [Nutrition & Fitness app user guide](#nutrition--fitness-app-user-guide)    
	- [1. Left hand side panel](#1-left-hand-side-panel)
	- [2. Create Your Personal Profile](#2-create-your-personal-profile)
	- [3. Record Your Physical Activities](#3-record-your-physical-activities)
	- [4. Explore Your Activity Calendar](#4-explore-your-activity-calendar)
	- [5. Generate Your Daily Nutrition Menu](#5-generate-your-daily-nutrition-menu)
	- [6. Monitor Your Progress](#6-monitor-your-progress)
  - [7. Overview of the balance between activity and meals](#7-overview-of-the-balance-between-activity-and-meals)
- [Concepts used in the app](#concepts-used-in-the-app)
- [Project structure](#project-structure)
  - [Other project features](#other-project-features)
- [Setup a small Data Warehouse](#setup-a-small-data-warehouse)
- [Commands to run the app and store data in DuckDB database](#commands-to-run-the-app-and-store-data-in-duckDB-database)
- [How to setup this project locally](#how-to-setup-this-project-locally)
- [Streamlit cloud installation](#streamlit-cloud-installation)
- [How AI helped me creating this project](#how-ai-helped-me-creating-this-project)
- [Next steps in this project](#next-steps-in-this-project)
- [Interesting VS code extensions](#interesting-vs-code-extensions)


## Introduction

&nbsp;&nbsp;**Nutrition & Fitness** is an application designed to help users monitor their physical activities, estimate calories burned during exercise and discover personalised meal recommendations.

&nbsp;&nbsp;Users can create a personal profile, record activities such as running, cycling and swimming, and track their exercise history through an interactive calendar.

&nbsp;&nbsp;The application combines nutritional information with physical activity data to recommend daily meals based on individual characteristics, energy requirements and exercise levels, helping users better understand the relationship between nutrition and physical fitness.

&nbsp;&nbsp;You can access **Nutrition & Fitness** the Streamlit cloud version: https://nutritionandfitness.streamlit.app

## How does it work

&nbsp;&nbsp;Users can record their physical activities. By selecting an activity and entering its duration, the application estimates the calories burned using recognised physical activity intensity values (Metabolic Equivalent of Task. MET).

&nbsp;&nbsp;The application is a personalised daily meal recommendation system. Using nutritional information from the Open Food Facts database, the application identifies suitable food products and calculates the best 10 recommended portion sizes based on the user's profile and calories burned during exercise.

&nbsp;&nbsp;Meal recommendations are organised into breakfast, lunch and dinner. Users can explore suggested foods, their portion sizes and nutritional values, including calories, proteins, carbohydrates and fats.

## Data Sources

&nbsp;&nbsp;The application integrates information from two main publicly available data sources: 

- Open Food Facts API: https://world.openfoodfacts.org
- Compendium of Physical Activities: https://pacompendium.com/adult-compendium/

&nbsp;&nbsp;**Open Food Facts** is an open, collaborative database containing nutritional information about food products from around the world.

&nbsp;&nbsp;The application retrieves food product information through the **Open Food Facts REST API**, including:

- **Product information:** Product name, brand and food category.

- **Energy values:** Calories per 100 grams of food.

- **Macronutrients:** Protein, carbohydrates and fat content.

- **Portion information:** Product quantity and serving size, when available.

&nbsp;&nbsp;API requests are made from Python project and it supports few settings, allowing the application to retrieve products in manageable batches. Each request returns information such as product names, brands, categories and nutritional values.

- API requests settings are set by **dev** and **prod** environments
- So that the communication is as smooth as possible, there are different values that can be controlled in API communication through each environment settings:
  + Maximum number of pages to retrieve.
  + Number of products per page.
  + Delay in seconds per failed attempt.
  + Maximum number of failed attempts.

&nbsp;&nbsp;The API responses are saved locally as JSON files, preserving the original source data before it is processed and loaded into DuckDB.

&nbsp;&nbsp;The **Compendium of Physical Activities** is a standardised classification of physical activities. Each activity is associated with a Metabolic Equivalent of Task (MET) value; this value will be used in calories calculation. This information is obtained from a PDF document.

&nbsp;&nbsp;The application extracts the following information:

- **Activity code:** A unique identifier assigned to each physical activity.

- **Activity category:** A broader classification, such as cycling, running or swimming.

- **Activity description:** Details about the activity and its intensity.

- **MET value:** A numerical measure of the activity's energy intensity.

> [!NOTE]
> I am not uploading the duckdb files in Github, but there are development and production json files that can be converted into duckdb. This will require **offline** option when [running the pipeline](#commands-to-run-the-app-and-store-data-in-duckdb-database).

## How data is structured

&nbsp;&nbsp;The data goes through multiple stages:
  - Data extraction from json
  - Data transformation regarding, spaces or wrong values
  - Data loading into a final **mart** and **app** tables and views

### Medallion structure

&nbsp;&nbsp;I followed ETL (Extraction Transform Loading) pipeline.

**Bronze layer**

&nbsp;&nbsp;I created the DDL (Data Definition Layer) tables. This happens in **01_raw.sql**. The tables are created and populated from json files which contain fitness and nutrition data. 

**Silver Layer**

&nbsp;&nbsp;From raw data tables, I check the data is in correct state:

**In Fitness**

- Remove not necessary empty spaces
- Checking activity codes format
- Checking MET value is higher than zero
- Each activity has a description

**In Nutrition**

- Checking no empty product code values
- Ensuring the values from energy, protein, carbohydrate and fat are bigger than zero

### Database Model

&nbsp;&nbsp;This picture is a more graphic way to describe how the data flows from the raw to the ready to use stage.

<p align="center">
    <img src="screenshots/FitnessNutritionDiagram.drawio.png">
</p>


## Nutrition & Fitness app user guide

&nbsp;&nbsp;The principal page shows:

- Calendar with number of activities each day

- Activities in the selected day, by default the day of today

- Monthly activities summary

- Chart with monthly activities for better visual clarity

<p align="center">
  <img src="screenshots/mainpage.png">
</p>

### 1. Left hand side panel

&nbsp;&nbsp;This panel will show you the environment you are connected to and the way to navigate between the main page and the weekly energy page

<p align="center">
  <img src="screenshots/sidebar.png">
</p>

### 2. Create Your Personal Profile

&nbsp;&nbsp;Start by entering your personal information, including your date of birth, sex, height, weight and activity level. The application uses this information to estimate your daily calorie requirements. With this inofmration the application will be able to calculate you MET value.

<p align="center">
  <img src="screenshots/profile.png">
</p>

### 3. Record Your Physical Activities

&nbsp;&nbsp;Select an activity from the available exercise categories. Enter the duration of your exercise. Save the activity to add it to your exercise calendar.

<p align="center">
  <img src="screenshots/recordactivity.png">
</p>

### 4. Explore Your Activity Calendar

&nbsp;&nbsp;The interactive calendar provides an overview of your recorded physical activities.

&nbsp;&nbsp;Navigate between months to review your exercise history, select a date to view its recorded activities and explore daily or monthly summaries, including exercise duration and estimated calories burned.

<p align="center">
  <img src="screenshots/calendar.png">
</p>

### 5. Generate Your Daily Nutrition Menu

&nbsp;&nbsp;The application generates personalised food recommendations based on your profile and exercise information.

&nbsp;&nbsp;Using nutritional data from Open Food Facts, it identifies suitable products and calculates portion sizes to match your estimated calorie requirements.

<p align="center">
  <img src="screenshots/nutritionmenu.png">
</p>

&nbsp;&nbsp;Recommendations are organised into three daily meals:

- Breakfast: Approximately 25% of daily calorie requirements.

- Lunch: Approximately 35% of daily calorie requirements.

- Dinner: Approximately 40% of daily calorie requirements.

&nbsp;&nbsp;Explore the recommended foods and their nutritional values, including calories, proteins, carbohydrates and fats.

&nbsp;&nbsp;The suggested portion sizes help you understand how different food products contribute to your estimated daily energy requirements.

### 6. Monitor Your Progress

&nbsp;&nbsp;You can build a personal exercise history:

&nbsp;&nbsp;Use the calendar, the monthly chart and activity summaries to monitor your exercise frequency, duration and estimated calorie expenditure over time.

<p align="center">
  <img src="screenshots/activitysummary.png">
</p>

### 7. Overview of the balance between activity and meals

&nbsp;&nbsp;After adding all the activities and meals each day, the application will show you:

- The chart shows the comparison between activity (energy burned) and meals (energy intake)
- You can hover over the chart circles to get more details
- The table shows a description of the activities and selected food in different dates
- It will show few status when comparing the calories burned and the calories intake: 
  + Insufficient food data: No data to bring an outcome.
  + High extra burned energy: Your activity is too much comparing what you eat.
  + Moderate extra burned energy: Your activity is a bit higher comparing what you eat.
  + Moderate extra energy intake: You eat a bit more comparing with your activity.
  + High extra energy intake: You each far too much comparing with your activity.

<p align="center">
  <img src="screenshots/energybalance.png">
</p>

## Concepts used in the app

&nbsp;&nbsp;To be able to calculate the amount of energy we burn, we need first to know the daily energy we consume without doing any activity.

- BMR (Basal Metabolic Rate) is the minimum energy your body needs to maintain vital functions like breathing, blood circulation, or brain function. This is the **baseline** value.
- The activity factor is based on a sedentary activity (1.2).
- MET is the estimation of burned energy when doing an activity
- The recommended calories we calculate are: 

`Recommended calories = BMR* 1.2 + Net exercise calories`


## Project structure

&nbsp;&nbsp;The project is organised into several folders:

- config/ — Contains application settings, database configurations and logging management.

- data/database/ — Stores source **Duckdb datasets**.

- data/raw/ — Json files extracted from pdf and API requests, this is the **prod** data.

- data/staging/ — Json files extracted from API requests, this is **dev** data.

- logs/ — where all debug, info level logging is stored

- screenshots/ — pictures to add in README

- sql/ - Contains SQL scripts for creating **database schemas**, tables and views, including the **Bronze, Silver and Gold layers**.

- src/api/ - API request and joson file creating functionality.

- src/exception/ - These are the only classes I use to handle API and DuckDB exceptions

- src/front_end/ - Contains the **Streamlit** user interface and application controller, responsible for user interactions and displaying information.

- src/pipeline/ - It contains the implementation regarding going the whole DuckDB database creation.

- src/queries/ - Stores SQL queries used by the Python services.

- src/services/ - Implements business logic and database operations used by the application.

- tests/ - Contains automated **Pytest** tests to validate data transformations, database operations and application functionality.

&nbsp;&nbsp;**Flow:** app → controller → services → DuckDB

- Two environments: **dev** and **prod**. Environment settings can be found in **.env.dev** and **.env.prod**

### Other project features

- .gitignore - To avoid uploading few files/folders into Github
- requirements.txt - Contains all the technologies used in this project. It is useful to setup quickly a Nutrition and Fitness application locally.
- .env.* - We have two environments, these files contain some application settings variables.

## Setup a small Data Warehouse

The Nutrition & Fitness project implements a **lightweight analytical data platform** using DuckDB and a **Medallion pipeline**. 

- Data from Open Food Facts API and the Compendium of Physical Activities is ingested, cleaned and transformed (ETL) through Bronze, Silver and Gold layers (Medallion pipeline). 

    + Bronze (raw): To ingest raw data, loading from JSON files into Duckdb using **01_raw.sql**
    + Silver (staging): Clean and standardise data, converting data types, structuring records and preparing datasets using **02_staging_*.sql**
    + Gold (marts): Applying business transformation, calculating food portions, classifying products and creating analytical views using **03_marts.sql**
    + App (app): The rest of the sql queries are calculations related to app functionality: **04_activity_log.sql** and **05_food_log.sql**
          + activity_log: Stores recorded physical activities and their estimated energy burned
          + food_log: Stores food consumption like portions, calories and macronutrients.          
      

## Commands to run the app and store data in DuckDB database

- Run the medallion pipeline and create a duckdb database

  `python -m src.pipeline.run_pipeline [--env dev or prod] [--pipeline_mode offline or online] [--page_size 150] [--max_pages 20]`

- Run the localhost website in port 8501

  `python -m streamlit run src/front_end/app.py`

- Run all test cases

  `python -m pytest`

- Create Duckdb database without connecting online API

  `python -m src.pipeline.run_pipeline [--env dev or prod] [--pipeline_mode offline]`

- Create Duckdb database connecting online API and overwriting existing json files

  `python -m src.pipeline.run_pipeline [--env dev or prod] [--pipeline_mode online]`


## How to setup this project locally

I recommend creating a **virtual environment** for Python

`python3 -m venv .venv` <br>
`sudo apt update` <br>
`sudo apt install python3-venv python3-pip` <br>
`source .venv/bin/activate` <br>

In **requirements.txt** you will find all the technologies you need to run this project:

`python -m pip install --upgrade pip` <br>
`python -m pip install -r requirements.txt` <br>

## Streamlit cloud installation

&nbsp;&nbsp;When uploading to Streamlit cloud, the application detects it is in cloud deployment this will trigger few steps:

- In app.py checks if environment variable DEPLOYMENT exist, if cloud is set then prod database will be loaded

The rest of varibales that will be loaded in Streamlit cloud:

  `DEPLOYMENT = "cloud"` <br>
  `API_URL = "https://world.openfoodfacts.org/api/v2/search"` <br>
  `API_USER_AGENT = "NutritionFitnessDataEngineering/1.0 (contact: techgorimprove@gmail.com)"` <br>
  `LOG_LEVEL = "info"` <br>

## How AI helped me creating this project

&nbsp;&nbsp;AI is a very effective tool when you need some guidance regarding:

  - Data source information clues
  - New technologies kick off like streamlit or DuckDB
  - Extrapolating concepts from other type of projects, like requirements, environment variables, exceptions, logging


## Next steps in this project

&nbsp;&nbsp;I want to carry on working on few steps that would turn this project into a better level

  - Adapt the code for multiple users, at them moment the project only stores one user.
  - Store the food diet per selected day
  - Create a weekly/monthly energy balance chart based on the activities and nutrition
  - Data Engineering analysis based on activities and food intake

## Interesting VS code extensions

- I installed **Pylance** for Python coding best practices
