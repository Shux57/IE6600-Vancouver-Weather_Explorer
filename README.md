# Vancouver Weather Explorer
An interactive Streamlit dashboard exploring historical temperature and precipitation patterns in Vancouver, Canada, from 2010 to 2025.  

### Project Overview
This project examines how temperature and precipitation patterns vary across years and seasons in Vancouver.  
The dashboard allows users to explore historical weather data through interactive visualizations and filters.  

**Research Question**: How have temperature and precipitation patterns in Vancouver varied over time and across seasons?

### Live Dashboard
**Streamlit APP**: https://ie6600-vancouver-weather-explorer.onrender.com

### Data Source
Historical weather data was obtained from the Open-Meteo Historical Weather API.  
The dataset covers January 1, 2010 to December 31, 2025, and includes daily temperature and precipitation measurements.  
The data was cleaned and prepared using Python and Pandas, then uploaded to a private AWS S3 bucket

### Dashboard Features
The dashboard includes three visualization types:  
1. **Annual Average Temperature** (Line Chart): Shows changes in average temperature across the selected years.
2. **Monthly precipitation** (Bar Chart): Compares precipitation totals across calendar months.
3. **Seasonal Temperature Distribution** (Box Plot): Examines the variation in daily temperatures across seasons.

Users can interact with the dashboard through two filters:  
1. **Year Range Slider**: Select a specific period between 2010 and 2025.
2. **Season Multiselect**: Explore one or multiple seasons.

The dashboard also displays key performance indicators(KPIs), including average temperature, total precipitation, and the number of wet days.  

### Technologies Used
1. Python
2. Pandas
3. Plotly
4. Streamlit
5. AWS S3
6. Boto3
7. GitHub
8. Render

### Data Processing
The data preparation workflow includes:  
1. Importing raw weather data from Open-Meteo.
2. Checking missing values, duplicates, and data consistency.
3. Standardizing column names and data types.
4. Creating additional variables such as *Year, Month, Season, and Wet Day*.
5. Exporting the cleaned dataset to CSV.
6. Uploading the cleaned dataset to AWS S3.

### Project Structure
Project 2/
├── notebooks/
│   └── weather_data_preparation.ipynb
├── app.py
├── requirements.txt
├── README.md
└── .gitignore

### Course Information
**Course**: IE6600 - Computation and Visualization for Analytics
**Institution**: Northeastern University
**Project**: Project 2 - A Deployed Streamlit App

### AI Usage Disclosure
AI tool: ChatGPT  
1. Assisting with code debugging.
2. Helping troubleshoot errors during data preparation, AWS S3 integration, and Render deployment.
3. Suggesting improvements to visualization design, interactivity, and project documentation. 
