# Unemployment Rate Analysis in India

An interactive data analytics project that explores unemployment patterns in India using historical and official Periodic Labour Force Survey (PLFS) data.

The project uses Python for data cleaning, statistical analysis and machine learning, with an interactive Streamlit dashboard for visualising unemployment trends across states, sectors, genders and age groups.

## Live Dashboard

[Click here to explore the Unemployment Rate Analysis Dashboard](https://unemployment-rate-analysis-india.streamlit.app/)
## Project Objectives

- Analyse historical unemployment trends in India.
- Examine state-wise differences in unemployment rates.
- Compare rural and urban unemployment patterns.
- Study unemployment differences across gender and age groups.
- Investigate unemployment patterns during the COVID-19 period.
- Explore statistical relationships between unemployment, employment and labour-force participation.
- Evaluate regression models for unemployment-rate estimation.

## Key Features

### 1. Annual Unemployment Analysis
- Annual unemployment trends from 2018–19 to 2024–25.
- State-wise and national comparisons.
- Rural, urban and gender-based comparisons.
- Year-on-year changes in percentage points.

### 2. Monthly Unemployment Analysis
- Monthly PLFS observations from April 2025 to October 2026.
- Sector-wise unemployment trends.
- Monthly data exploration.

### 3. Geographical Analysis
- Interactive India state-wise unemployment map.
- State-level comparisons and visualisation.

### 4. Demographic Analysis
- Male and female unemployment comparisons.
- Age-group analysis.
- Sector-based demographic exploration.

### 5. COVID-19 Analysis
- Historical unemployment trends.
- Comparison of observations before and during the selected COVID-19 period.
- Analysis of unemployment changes during the disruption.

### 6. Correlation Analysis
- Correlation matrix of economic indicators.
- Unemployment versus employment.
- Unemployment versus labour-force participation.
- Rural and urban correlation comparisons.
- Region-wise correlation analysis.

### 7. Machine-Learning Evaluation
- Regression-based unemployment estimation.
- Model performance comparison.
- Actual versus predicted values.
- MAE, RMSE and R-squared evaluation metrics.

### 8. Interactive Data Exploration
- Filter data by state, survey period, sector and demographic group.
- View filtered records.
- Download selected data for further analysis.

### 9. Data Export and Methodology
- Download processed datasets.
- Review data sources, cleaning procedures, analytical methods and limitations.

## Datasets Used

### 1. Kaggle: Unemployment in India

Source: [Kaggle Dataset](https://www.kaggle.com/datasets/gokulrajkmv/unemployment-in-india)

- Coverage: May 2019 to June 2020.
- Used for historical analysis, COVID-19 analysis, correlation analysis and machine-learning evaluation.

### 2. Official Periodic Labour Force Survey (PLFS)

Source: Ministry of Statistics and Programme Implementation (MoSPI), Government of India.

- Annual coverage: 2018–19 to 2024–25.
- Monthly coverage: April 2025 to October 2026.
- Used for state-wise, sector-wise, gender-wise and age-group-wise analysis.

**Data note:** Kaggle and official PLFS datasets have different methodologies and reference periods. They are analysed separately rather than combined into one continuous time series.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Programming and analysis |
| Pandas | Data cleaning and manipulation |
| NumPy | Numerical operations |
| Scikit-learn | Machine-learning evaluation |
| Streamlit | Interactive dashboard |
| Plotly | Interactive visualisations |
| Shapely | Geographical data processing |
| VS Code | Development environment |

## Project Structure

```text
Unemployment-Analysis/
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── geo/
│
├── notebooks/
│   └── unemployment_analysis.ipynb
│
├── src/
│   ├── data_cleaning.py
│   ├── statewise_cleaning.py
│   ├── validate_statewise.py
│   ├── inspect_data_quality.py
│   ├── prepare_model_data.py
│   ├── train_unemployment_model.py
│   └── evaluate_model_results.py
│
├── dashboard/
│   ├── app.py
│   └── components/
│
├── requirements.txt
└── README.md
```

## Installation and Setup

### Step 1: Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Unemployment-Analysis
```

### Step 2: Create a virtual environment

```bash
python -m venv venv
```

### Step 3: Install dependencies

On Windows:

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Step 4: Add the datasets

Place the original and processed datasets in their respective directories:

- `data/raw/`
- `data/processed/`
- `data/geo/`

The required files must be present before running the corresponding dashboard sections.

### Step 5: Run the dashboard

```powershell
.\venv\Scripts\python.exe -m streamlit run dashboard/app.py
```

The dashboard will open in your browser.

## Methodology

The project follows these major stages:

1. **Data Collection:** Obtain historical unemployment data from Kaggle and official PLFS datasets.
2. **Data Cleaning:** Standardise column names, convert data types, validate records and handle missing values.
3. **Exploratory Data Analysis:** Examine unemployment patterns through descriptive statistics and visualisations.
4. **Comparative Analysis:** Compare unemployment across regions, sectors, genders and age groups.
5. **Statistical Analysis:** Investigate correlations between selected economic indicators.
6. **Machine Learning:** Train and evaluate regression models using historical observations.
7. **Dashboard Development:** Present analytical findings through an interactive Streamlit application.

## Limitations

- The historical Kaggle dataset covers a relatively short period.
- The different data sources cannot be treated as a single continuous series.
- Some state-wise observations contain missing values.
- Unweighted averages do not necessarily represent national population-weighted estimates.
- Correlation does not establish causation.
- Machine-learning results are based on limited historical observations and should not be interpreted as reliable future forecasts.

## Future Enhancements

- Integrate additional official unemployment datasets.
- Extend the historical analysis with more survey periods.
- Improve model generalisation using additional relevant predictors.
- Introduce more advanced geographical and demographic comparisons.
- Deploy the dashboard publicly for interactive access.

## Project Status

**Completed:** Data preparation, analytical modules, machine-learning evaluation, interactive dashboard and final dashboard testing.

**Project Type:** Data Science and Data Analytics

**Domain:** Economics and Social Data Analysis
