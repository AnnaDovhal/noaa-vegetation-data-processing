# NOAA Vegetation Data Processing | Python & pandas

## Project Overview

This project processes weekly vegetation data for the regions of Ukraine published by NOAA. Python code downloads a file for each region, cleans and combines the files into one dataset, and finds the years when drought affected the most regions. A small web app shows the data for a chosen region and year.

The project was completed as university lab work on data analysis in 2024.

## Project Objectives

The analysis answers the following questions:

- What were the lowest and highest vegetation health values in each region in a given year?
- In which years did extreme drought affect a noticeable share of regions?
- In which years was moderate drought almost nationwide?
- How do vegetation indices change from week to week in a chosen region?

## Dataset

- **Source:** NOAA STAR, weekly regional averages
- **Period:** 1982 to 2024; for 2024 only the first 10 weeks are included
- **Coverage:** 27 administrative units, including Kyiv and Sevastopol
- **Size after cleaning:** 57,888 rows

| Column | Description |
|---|---|
| Year, Week | Year and week number |
| SMN | Smoothed vegetation index (NDVI) |
| SMT | Smoothed brightness temperature |
| VCI | Vegetation Condition Index |
| TCI | Temperature Condition Index |
| VHI | Vegetation Health Index |
| Area | Region number in Ukrainian alphabetical order |

## Tools & Technologies

- **Python**: data download and processing
- **pandas**: cleaning, transformation and aggregation
- **Matplotlib**: charts
- **Spyre** (`dataspyre` package): web app
- **Jupyter Notebook**: step-by-step analysis

## Project Workflow

1. **Download.** Request a separate file for each of the 27 regions and add the download date and time to its name.
2. **Clean.** Combine the files into one DataFrame, remove HTML tags left in the data, drop duplicates and rows with missing VHI (`-1`), and convert data types.
3. **Transform.** Replace NOAA region numbers with Ukrainian alphabetical ones.
4. **Analyze.** Calculate minimum and maximum VHI, and count the regions affected by drought in each year.
5. **Save and visualize.** Export the results to CSV, build charts and display the data in a web app.

## Results

### Extreme drought
A region is counted if VHI was 15 or below for at least one week of the year. The widest extreme droughts were in 2000 (6 regions out of 27) and 2007 (5 regions).

![Regions with extreme drought by year](screenshots/extreme_drought_by_year.png)

### Average vegetation health
The heatmap shows the average VHI of every region for each year. The year 1986 stands out with the lowest average across the country.

![Average VHI by region and year](screenshots/average_vhi_heatmap.png)

### Moderate drought
In 1982, 1986, 2000 and 2019 all 27 regions had at least one week with VHI above 15 and up to 35.

## Web App

The app lets the user choose an index, region, week range and year. It shows a line chart with the maximum marked, and a second tab with the data table.

![Web app](screenshots/web_app.png)

## How to Run

```bash
pip install pandas matplotlib dataspyre notebook

python vhi_processing.py              # analyze the saved dataset
python vhi_processing.py --download   # download fresh data from NOAA first
python app.py                         # web app at http://127.0.0.1:9093
```

## Project Files

- `vhi_processing.py`: download, cleaning, analysis and charts
- `vhi_analysis.ipynb`: original step-by-step notebook with outputs
- `app.py`: web app
- `data/vhi_ukraine.csv`: cleaned dataset
- `screenshots/`: charts and the web app

`vhi_processing.py` also saves summary tables in CSV to a local `results/` folder.

Comments in the code, the notebook and the app interface are in Ukrainian.

## Key Takeaways

This project demonstrates the ability to automate data collection, clean and combine files from an external source, transform them with pandas, and present the results as tables, charts and a simple web app.
