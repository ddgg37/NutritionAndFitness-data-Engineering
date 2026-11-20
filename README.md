<h1 align="center">Nutrition and Fitness Dashboard</h1>

&nbsp;&nbsp;**Nutrition & Fitness** is an application designed to help users monitor their physical activities, estimate calories burned during exercise and discover personalised meal recommendations.

&nbsp;&nbsp;Users can create a personal profile, record activities such as running, cycling and swimming, and track their exercise history through an interactive calendar.

&nbsp;&nbsp;The application combines nutritional information with physical activity data to recommend daily meals based on individual characteristics, energy requirements and exercise levels, helping users better understand the relationship between nutrition and physical fitness.

<h3 align="center">How does it work</h3>

&nbsp;&nbsp;Users can then record their physical activities, including running, cycling, swimming and other exercises. By selecting an activity and entering its duration, the application estimates the calories burned using recognised physical activity intensity values (METs). Recorded activities are stored and displayed in an interactive calendar, allowing users to review their exercise history and monitor daily and monthly activity totals.

&nbsp;&nbsp;One of the application's main features is its personalised daily meal recommendation system. Using nutritional information from the Open Food Facts database, the application identifies suitable food products and calculates recommended portion sizes based on the user's estimated energy requirements and calories burned during exercise.

&nbsp;&nbsp;Meal recommendations are organised into breakfast, lunch and dinner, with calorie targets distributed throughout the day. Users can explore suggested foods, their portion sizes and nutritional values, including calories, proteins, carbohydrates and fats.

&nbsp;&nbsp;By bringing together personal information, exercise records and nutritional data, Nutrition & Fitness provides a convenient way to track physical activity, explore food choices and better understand how exercise influences daily nutritional needs.

<h3 align="center">Sources</h3>

&nbsp;&nbsp;The Nutrition & Fitness application integrates information from two main publicly available data sources: the Open Food Facts API and the Compendium of Physical Activities.

&nbsp;&nbsp;Open Food Facts is an open, collaborative database containing nutritional information about food products from around the world. Its data is contributed by consumers, manufacturers and other organisations.

&nbsp;&nbsp;The application retrieves food product information through the Open Food Facts REST API, including:

- **Product information:** Product name, brand and food category.

- **Energy values:** Calories per 100 grams of food.

- **Macronutrients:** Protein, carbohydrates and fat content.

- **Portion information:** Product quantity and serving size, when available.

&nbsp;&nbsp;The **Compendium of Physical Activities** is a scientific reference developed to standardise the classification of physical activities according to their energy expenditure.

&nbsp;&nbsp;Each activity is associated with a Metabolic Equivalent of Task (MET) value, which represents its energy intensity relative to resting metabolic expenditure.

&nbsp;&nbsp;The application extracts and processes the following information from the Compendium:

- **Activity code:** A unique identifier assigned to each physical activity.

- **Activity category:** A broader classification, such as cycling, running or swimming.

- **Activity description:** Details about the activity and its intensity.

- **MET value:** A numerical measure of the activity's energy intensity.

<h3 align="center">How data work together</h3>

&nbsp;&nbsp;The application combines both datasets to establish a connection between physical activity and nutritional requirements.

&nbsp;&nbsp;The Compendium provides the information needed to estimate exercise-related calorie expenditure, while Open Food Facts provides nutritional information about food products.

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

