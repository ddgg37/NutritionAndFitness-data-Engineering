<h1 align="center">Nutrition and Fitness Dashboard</h1>

&nbsp;&nbsp;**Nutrition & Fitness** is an application designed to help users monitor their physical activities, estimate calories burned during exercise and discover personalised meal recommendations.

&nbsp;&nbsp;Users can create a personal profile, record activities such as running, cycling and swimming, and track their exercise history through an interactive calendar.

&nbsp;&nbsp;The application combines nutritional information with physical activity data to recommend daily meals based on individual characteristics, energy requirements and exercise levels, helping users better understand the relationship between nutrition and physical fitness.

&nbsp;&nbsp;You can access the Streamlit cloud version: https://nutritionandfitness.streamlit.app

<h3 align="center">How does it work</h3>

&nbsp;&nbsp;Users can record their physical activities. By selecting an activity and entering its duration, the application estimates the calories burned using recognised physical activity intensity values (Metabolic Equivalent of Task. MET).

&nbsp;&nbsp;The application is a personalised daily meal recommendation system. Using nutritional information from the Open Food Facts database, the application identifies suitable food products and calculates the best 10 recommended portion sizes based on the user's profile and calories burned during exercise.

&nbsp;&nbsp;Meal recommendations are organised into breakfast, lunch and dinner. Users can explore suggested foods, their portion sizes and nutritional values, including calories, proteins, carbohydrates and fats.

<h3 align="center">Data Sources</h3>

&nbsp;&nbsp;The Nutrition & Fitness application integrates information from two main publicly available data sources: 

- Open Food Facts API.
- Compendium of Physical Activities.

&nbsp;&nbsp;**Open Food Facts** is an open, collaborative database containing nutritional information about food products from around the world.

&nbsp;&nbsp;The application retrieves food product information through the **Open Food Facts REST API**, including:

- **Product information:** Product name, brand and food category.

- **Energy values:** Calories per 100 grams of food.

- **Macronutrients:** Protein, carbohydrates and fat content.

- **Portion information:** Product quantity and serving size, when available.

&nbsp;&nbsp;API requests are organised by food category and support pagination, allowing the application to retrieve products in manageable batches. Each request returns information such as product names, brands, categories and nutritional values.

- API requests settings are set by dev and prod environments
- So that the communication is as smooth as possible, there are different values that can be controlled in API communication through each environment settings:
  + Maximum number of pages to retrieve
  + Number of products per page 
  + Delay in seconds per failed attempt
  + Maximum number of failed attempts

&nbsp;&nbsp;The API responses are saved locally as JSON files, preserving the original source data before it is processed and loaded into DuckDB.

&nbsp;&nbsp;The **Compendium of Physical Activities** is a scientific reference developed to standardise the classification of physical activities. Each activity is associated with a Metabolic Equivalent of Task (MET) value; this value will be used in calories calculation. This information is obtained from a PDF document.

&nbsp;&nbsp;The application extracts the following information, from a downloaded pdf data:

- **Activity code:** A unique identifier assigned to each physical activity.

- **Activity category:** A broader classification, such as cycling, running or swimming.

- **Activity description:** Details about the activity and its intensity.

- **MET value:** A numerical measure of the activity's energy intensity.

<h2 align="center">Data Engineering analysis</h2>

&nbsp;&nbsp;This secion is just a small description regarding how the data is organized

<h3 align="center">Medeallion structure</h3>

&nbsp;&nbsp;I followed ETL (Extraction Transform Loading) pipeline.

**Bronze layer**

&nbsp;&nbsp;I created the DDL (Data Definition Layer) tables. This happens in **01_raw.sql**. The tables are created and populated from json files. 
Json files contain fitness and nutrition data. 

- Fitness data is retrieved from a PDF downloaded from Compendium
- Nutrition data is retrieved from Food Facts API

**Silver Layer**

&nbsp;&nbsp;From raw data tables, I clean up the data so that it is ready for next layer:

**In Fitness**
- Checking the heading is not empty
- Remove not necessary empty spaces
- Checking activity codes format
- Checking MET value is higher than zero
- Each activity has a description

**In Nutrition**
- Checking no empty values in product code
- Ensuring the values from energy, protein, carbohydrate and fat are bigger than zero

<h3 align="center">Database Model</h3>

<p align="center">
    <img src="screenshots/FitnessNutritionDiagram.drawio.png">
</p>

<h3 align="center">Nutrition & Fitness app user guide</h3>

&nbsp;&nbsp;You can find the Streamlit live version here: https://nutritionandfitness.streamlit.app

&nbsp;&nbsp;The principal page shows:

- Calendar with number of activities each day

- Activities in the selected day, by default the day of today

- Monthly activities summary

- Chart with monthly activities for better visual clarity

<p align="center">
  <img src="screenshots/mainpage.png">
</p>

<h4 align="left">1. Left hand side panel</h4>

&nbsp;&nbsp;This panel will show you the environment you are connected to and the way to navigate between the main page and the weekly energy page

<p align="center">
  <img src="screenshots/sidebar.png">
</p>

<h4 align="left">2. Create Your Personal Profile</h4>

&nbsp;&nbsp;Start by entering your personal information, including your date of birth, sex, height, weight and activity level. The application uses this information to estimate your daily calorie requirements.

<p align="center">
  <img src="screenshots/profile.png">
</p>

<h4 align="left">3. Record Your Physical Activities</h4>

&nbsp;&nbsp;Select an activity from the available exercise categories, such as running, cycling, swimming or walking. Enter the duration of your exercise. Save the activity to add it to your exercise history.

<p align="center">
  <img src="screenshots/recordactivity.png">
</p>

<h4 align="left">4. Explore Your Activity Calendar</h4>

&nbsp;&nbsp;The interactive calendar provides an overview of your recorded physical activities.

&nbsp;&nbsp;Navigate between months to review your exercise history, select a date to view its recorded activities and explore daily or monthly summaries, including exercise duration and estimated calories burned.

<p align="center">
  <img src="screenshots/calendar.png">
</p>

<h4 align="left">5. Generate Your Daily Nutrition Menu</h4>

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

<h4 align="left">6. Monitor Your Progress</h4>

&nbsp;&nbsp;You can build a personal exercise history:

&nbsp;&nbsp;Use the calendar, the monthly chart and activity summaries to monitor your exercise frequency, duration and estimated calorie expenditure over time.

<p align="center">
  <img src="screenshots/activitysummary.png">
</p>

<h3 align="center">Concepts used in the app</h3>

&nbsp;&nbsp;To be able to calculate the amount of energy we burn we need first to know the daily energy we consume without doing any activity.

- BMR (Basal Metabolic Rate) is the minimum energy your body needs to maintain vital functions like breathing, blood circulation, or brain function. This is the **baseline** value.
- The activity factor is based on a sedentary activity (1.2).
- MET is the estimation of burned energy when doing an activity
- The recommended calories we calculate are: Recommended calories = BMR* 1.2 + Net exercise calories


<h3 align="center">Project structure</h3>

&nbsp;&nbsp;The project is organised into several main directories:scale

- config/ — Contains application settings, database configurations and logging management.

- src/ — Contains the core Python code, including API integration, PDF data extraction, activity tracking, user profile management, database conversion and meal recommendation services.

- src/frontend/ — Contains the **Streamlit** user interface and application controller, responsible for user interactions and displaying information.

- src/services/ — Implements business logic and database operations used by the application.

- src/queries/ — Stores SQL queries used by the Python services.

- sql/ — Contains SQL scripts for creating **database schemas**, tables and views, including the **Bronze, Silver and Gold transformation layers**.

- data/ — Stores source **Duckdb datasets** and extracted JSON files containing nutritional and physical activity information.

- tests/ — Contains automated **Pytest** tests to validate data transformations, database operations and application functionality.

&nbsp;&nbsp;**Flow:** app → controller → services → DuckDB

- Two environments: **dev** and **prod**. Environment settings can be found in **.env.dev** and **.env.prod**


<h3 align="center">Setup a small Data Warehouse</h3>

The Nutrition & Fitness project implements a **lightweight analytical data platform** using DuckDB and a **Medallion pipeline**. 

- Data from Open Food Facts API and the Compendium of Physical Activities is ingested, cleaned and transformed (ETL) through Bronze, Silver and Gold layers (Medallion pipeline). 

    + Bronze: To ingest raw data, loading from JSON files into Duckdb using **01_raw.sql**
    + Silver: Clean and standardise data, converting data types, structuring records and preparing datasets using **02_staging_*.sql**
    + Gold: Applying business transformation, calculating food portions, classifying products and creating analytical views using **03_marts.sql**
    + App: The rest of the sql queries are calculations related to app functionality
          + activity_log: Stores recorded physical activities and their estimated energy burned
          + food_log: Stores food consumption like portions, calories and macronutrients.
          + energy_balance: Calculates the daily calorie consumption.
          + weekly_energy_balance: Aggregates daily energy data into weekly summary.
      

<h3 align="center">Commands to retrieve data and store in DuckDB database</h3>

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


<h3 align="center">How to setup this project locally</h3>

I recommend creating a **virtual environment** for Python

`python3 -m venv .venv`
`sudo apt update`
`sudo apt install python3-venv python3-pip`
`source .venv/bin/activate`

In **requirements.txt** you will find all the technologies you need to run this project:

`python -m pip install --upgrade pip`
`python -m pip install -r requirements.txt`

<h3 align="center">Streamlit cloud installation</h3>

&nbsp;&nbsp;When uploading to Streamlit cloud, the application detects it is in cloud deployment this will trigger few steps:

- In app.py checks if environment variable DEPLOYMENT exist, if cloud is set then prod database will be loaded

The rest of varibales that will be loaded in Streamlit cloud:

`DEPLOYMENT = "cloud"
API_URL = "https://world.openfoodfacts.org/api/v2/search"
API_USER_AGENT = "NutritionFitnessDataEngineering/1.0 (contact: techgorimprove@gmail.com)"
LOG_LEVEL = "info"`

