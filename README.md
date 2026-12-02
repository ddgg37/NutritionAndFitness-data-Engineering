<h1 align="center">Nutrition and Fitness Dashboard</h1>

&nbsp;&nbsp;**Nutrition & Fitness** is an application designed to help users monitor their physical activities, estimate calories burned during exercise and discover personalised meal recommendations.

&nbsp;&nbsp;Users can create a personal profile, record activities such as running, cycling and swimming, and track their exercise history through an interactive calendar.

&nbsp;&nbsp;The application combines nutritional information with physical activity data to recommend daily meals based on individual characteristics, energy requirements and exercise levels, helping users better understand the relationship between nutrition and physical fitness.

<h3 align="center">How does it work</h3>

&nbsp;&nbsp;Users can record their physical activities, including running, cycling, swimming and other exercises. By selecting an activity and entering its duration, the application estimates the calories burned using recognised physical activity intensity values (Metabolic Equivalent of Task. MET). Recorded activities are stored and displayed in an interactive calendar, allowing users to review their exercise history and monitor daily and monthly activity totals.

&nbsp;&nbsp;One of the application's main features is its personalised daily meal recommendation system. Using nutritional information from the Open Food Facts database, the application identifies suitable food products and calculates recommended portion sizes based on the user's estimated energy requirements and calories burned during exercise.

&nbsp;&nbsp;Meal recommendations are organised into breakfast, lunch and dinner, with calorie targets distributed throughout the day. Users can explore suggested foods, their portion sizes and nutritional values, including calories, proteins, carbohydrates and fats.

&nbsp;&nbsp;By bringing together personal information, exercise records and nutritional data, Nutrition & Fitness provides a convenient way to track physical activity, explore food choices and better understand how exercise influences daily nutritional needs.

<h3 align="center">Commands to start the application</h3>

- Run the medallion pipeline and create a duckdb database

`python -m src.RunPipeline [--env dev or prod] [--pipeline_mode offline or online] [--page_size 150] [--max_pages 20]`

- Run the localhost website in port 8501

`python -m streamlit run src/front_end/app.py`

- Run all test cases

`python -m pytest`

<h3 align="center">Sources</h3>

&nbsp;&nbsp;The Nutrition & Fitness application integrates information from two main publicly available data sources: 

- Open Food Facts API.
- Compendium of Physical Activities.

&nbsp;&nbsp;Open Food Facts is an open, collaborative database containing nutritional information about food products from around the world. Its data is contributed by consumers, manufacturers and other organisations.

&nbsp;&nbsp;The application retrieves food product information through the **Open Food Facts REST API**, including:

- **Product information:** Product name, brand and food category.

- **Energy values:** Calories per 100 grams of food.

- **Macronutrients:** Protein, carbohydrates and fat content.

- **Portion information:** Product quantity and serving size, when available.

&nbsp;&nbsp;The **Compendium of Physical Activities** is a scientific reference developed to standardise the classification of physical activities according to their energy expenditure.

&nbsp;&nbsp;Each activity is associated with a Metabolic Equivalent of Task (MET) value, which represents its energy intensity relative to resting metabolic expenditure.

&nbsp;&nbsp;The application extracts and processes the following information, from a downloaded pdf data, from the Compendium:

- **Activity code:** A unique identifier assigned to each physical activity.

- **Activity category:** A broader classification, such as cycling, running or swimming.

- **Activity description:** Details about the activity and its intensity.

- **MET value:** A numerical measure of the activity's energy intensity.

<h3 align="center">How data work together</h3>

&nbsp;&nbsp;The application combines both datasets to establish a connection between physical activity and nutritional requirements.

<h4 align="center">Open Food Facts API</h4>

&nbsp;&nbsp;The application retrieves nutritional information from the Open Food Facts REST API, using two separate API environments:

- **Staging:** Used during development and testing to retrieve a limited number of food products, allowing the application to validate API requests and data processing without affecting the production workflow.

- **Production:** Used to retrieve live nutritional information from the public Open Food Facts database.

&nbsp;&nbsp;API requests are organised by food category and support pagination, allowing the application to retrieve products in manageable batches. Each request returns information such as product names, brands, categories and nutritional values.

&nbsp;&nbsp;The API responses are saved locally as JSON files, preserving the original source data before it is processed and loaded into DuckDB.

<h4 align="center">Compendium fitness data</h4>

&nbsp;&nbsp;Unlike the Open Food Facts API, this information is obtained from a PDF document containing a comprehensive list of physical activities and their associated energy expenditure values.

&nbsp;&nbsp;A Python extraction process reads the PDF and the extracted data is structured and saved locally as JSON files, preserving the information in a format suitable for further processing.

<h3 align="center">Nutrition & Fitness app user guide</h3>

&nbsp;&nbsp;The **Nutrition & Fitness** application helps users track physical activities, estimate calories burned during exercise and discover personalised meal recommendations based on their daily energy requirements.

&nbsp;&nbsp;The principal page shows:

&nbsp;&nbsp;- Calendar with number of activities each day

&nbsp;&nbsp;- Activities in the selected day, by default the day of today

&nbsp;&nbsp;- Monthly activities summary

&nbsp;&nbsp;- Chart with monthly activities for better visual clarity

![Nutrition & Fitness Dashboard](screenshots/mainpage.png)

<h4 align="center">1. Left hand side panel</h4>

This panel will show you the environment you are connected to and the way to navigate between the main page and the weekly energy page

![Left panel](screenshots/sidebar.png)

<h4 align="left">2. Create Your Personal Profile</h4>

&nbsp;&nbsp;Start by entering your personal information, including your date of birth, sex, height, weight and activity level. The application uses this information to estimate your daily calorie requirements.

![Profile](screenshots/profile.png)

<h4 align="left">3. Record Your Physical Activities</h4>

Select an activity from the available exercise categories, such as running, cycling, swimming or walking. Enter the duration of your exercise. Save the activity to add it to your exercise history.

![Record activity](screenshots/recordactivity.png)

<h4 align="left">4. Explore Your Activity Calendar</h4>

The interactive calendar provides an overview of your recorded physical activities.

Navigate between months to review your exercise history, select a date to view its recorded activities and explore daily or monthly summaries, including exercise duration and estimated calories burned.

![Activity calendar](screenshots/calendar.png)

<h4 align="left">5. Generate Your Daily Nutrition Menu</h4>

The application generates personalised food recommendations based on your profile and exercise information.

Using nutritional data from Open Food Facts, it identifies suitable products and calculates portion sizes to match your estimated calorie requirements.

![Activity calendar](screenshots/nutritionmenu.png)

Recommendations are organised into three daily meals:

- Breakfast: Approximately 25% of daily calorie requirements.

- Lunch: Approximately 35% of daily calorie requirements.

- Dinner: Approximately 40% of daily calorie requirements.

Explore the recommended foods and their nutritional values, including calories, proteins, carbohydrates and fats.

The suggested portion sizes help you understand how different food products contribute to your estimated daily energy requirements.

<h4 align="left">6. Monitor Your Progress</h4>

You can build a personal exercise history:

Use the calendar, the monthly chart and activity summaries to monitor your exercise frequency, duration and estimated calorie expenditure over time.

![Activity summary](screenshots/activitysummary.png)

Note: Calorie expenditure and meal recommendations are estimates intended for general fitness and nutritional awareness, rather than individual medical or dietary advice.

<h3 align="center">Concepts used in the app</h3>

BMR (Basal Metabolic Rate): Energy needed at complete rest for essential functions such as breathing, circulation and maintaining body temperature.

activity factor: Sedentary 1.2

Male: BMR = 10W + 6.25H - 5A + 5

Female: BMR = 10W + 6.25H - 5A - 161

text{Daily Calories} = (BMR \times 1.2) + \text{Net Exercise Calories}

<h3 align="center">Project structure</h3>

The project is organised into several main directories:

- config/ — Contains application settings, database configurations and logging management.

- src/ — Contains the core Python code, including API integration, PDF data extraction, activity tracking, user profile management, database conversion and meal recommendation services.

- src/frontend/ — Contains the Streamlit user interface and application controller, responsible for user interactions and displaying information.

- src/services/ — Implements business logic and database operations used by the application.

- src/queries/ — Stores SQL queries used by the Python services.

- sql/ — Contains SQL scripts for creating database schemas, tables and views, including the Bronze, Silver and Gold transformation layers.

- data/ — Stores source datasets and extracted JSON files containing nutritional and physical activity information.

- tests/ — Contains automated Pytest tests to validate data transformations, database operations and application functionality.

**Frontend flow:** app → app_controller → src/services/ → src/queries/ → DuckDB

**Duckdb database creation:** JSON source files → RunPipeline → Bronze → Silver → Gold → DuckDB

- **Runpipeline offline** mode, it runs by default in staging database and offline. This means it takes the existing json files in the project: python -m src.run_pipleline [-env dev or prod] [-mode offline]

- **Runpipeline online** mode, gets data from API, by default staging, and with the latest data creates the database. python -m src.run_pipleline [-env dev or prod] -mode online

- **Run the website locally** you will need to have few technologies installed, please check Development section

<h3 align="center">Setup a small Data Warehouse</h3>

The Nutrition & Fitness project implements a **lightweight analytical data platform** using DuckDB and a **Medallion pipeline**. 

- Data from Open Food Facts API and the Compendium of Physical Activities is ingested, cleaned and transformed (ETL) through Bronze, Silver and Gold layers (Medallion pipeline). 

    + Bronze: We ingest raw data, loading from JSON files into Duckdb using 01_raw.sql
    + Silver: Clean and standardise data, converting data types, structuring records and preparing datasets using 02_staging_*.sql
    + Gold: Applying business transformation, calculating food portions, classifying products and creating analytical views using 03_marts.sql

- The resulting datasets support personalised meal recommendations, calorie calculations and physical activity tracking through a Streamlit application.

<h3 align="center">How to setup this project locally</h3>

I recommend creating a **virtual environment** for Python

`python3 -m venv .venv`
`sudo apt update`
`sudo apt install python3-venv python3-pip`
`source .venv/bin/activate`

In **requirements.txt** you will find all the technologies you need to put this project up and running locally. You just need to run these commands:

`python -m pip install --upgrade pip`
`python -m pip install -r requirements.txt`

Commands you need to know 

- Run the medallion pipeline and create a duckdb database

`python -m src.RunPipeline [--env dev or prod] [--mode offline or online]`

- Run the localhost website in port 8501

`python -m streamlit run src/front_end/app.py`

- Run all test cases

`python -m pytest`

