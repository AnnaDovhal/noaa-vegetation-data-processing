"""Обробка тижневих індексів стану рослинності України (NOAA STAR).

python vhi_processing.py             аналіз збереженого набору data/vhi_ukraine.csv
python vhi_processing.py --download  завантажити свіжі дані з NOAA, очистити їх і повторити аналіз
"""
import datetime
import os
import sys
import urllib.request

import matplotlib.pyplot as plt
import pandas as pd

URL = ('https://www.star.nesdis.noaa.gov/smcd/emb/vci/VH/get_TS_admin.php'
       '?country=UKR&provinceID={}&year1=1981&year2=2024&type=Mean')
RAW_DIR = 'csv'
DATASET = 'data/vhi_ukraine.csv'
RESULTS_DIR = 'results'
SCREENSHOTS_DIR = 'screenshots'
TOTAL_AREAS = 27

# Номери областей NOAA -> номери за українським алфавітом
CORRECT_IDS = {1: 22, 2: 24, 3: 23, 4: 25, 5: 3, 6: 4, 7: 8, 8: 19, 9: 20, 10: 21, 11: 9, 12: 26,
               13: 10, 14: 11, 15: 12, 16: 13, 17: 14, 18: 15, 19: 16, 20: 27, 21: 17, 22: 18,
               23: 6, 24: 1, 25: 2, 26: 7, 27: 5}

REGIONS = {1: 'Vinnytsia', 2: 'Volyn', 3: 'Dnipropetrovsk', 4: 'Donetsk', 5: 'Zhytomyr',
           6: 'Zakarpattia', 7: 'Zaporizhzhia', 8: 'Ivano-Frankivsk', 9: 'Kyiv region',
           10: 'Kirovohrad', 11: 'Luhansk', 12: 'Lviv', 13: 'Mykolaiv', 14: 'Odesa',
           15: 'Poltava', 16: 'Rivne', 17: 'Sumy', 18: 'Ternopil', 19: 'Kharkiv', 20: 'Kherson',
           21: 'Khmelnytskyi', 22: 'Cherkasy', 23: 'Chernivtsi', 24: 'Chernihiv', 25: 'Crimea',
           26: 'Kyiv city', 27: 'Sevastopol'}


def get_csv(i):
    """Завантажує дані однієї області; дата й час завантаження додаються до назви файлу."""
    os.makedirs(RAW_DIR, exist_ok=True)
    with urllib.request.urlopen(URL.format(i)) as wp:
        text = wp.read()
    now = datetime.datetime.now().strftime('%d-%m-%Y_%H-%M-%S')
    with open(os.path.join(RAW_DIR, f'NOAA_ID_{i}_{now}.csv'), 'wb') as out:
        out.write(text)


def to_df(path):
    """Зчитує всі файли в один фрейм і очищує його від HTML-тегів та пропусків."""
    headers = ['Year', 'Week', 'SMN', 'SMT', 'VCI', 'TCI', 'VHI']
    dfs = []
    for file in sorted(os.listdir(path)):
        if file.endswith('.csv'):
            df = pd.read_csv(os.path.join(path, file), header=1, index_col=False, names=headers)
            df['Area'] = int(file.split('_')[2])
            dfs.append(df)
    df = pd.concat(dfs).drop_duplicates().reset_index(drop=True)
    df = df[df['VHI'] != -1]
    df = df.replace({'<tt><pre>1982': '1982'})
    df = df[df['Year'] != '</pre></tt>']
    df['Year'] = pd.to_numeric(df['Year'])
    return df


def convert_ids(df):
    """Замінює номери областей NOAA на номери за українським алфавітом."""
    df['Area'] = df['Area'].replace(CORRECT_IDS)
    return df


def get_extremum(df, year):
    """Мінімальний і максимальний VHI кожної області за рік."""
    result = df[df['Year'] == year].groupby('Area')['VHI'].agg(['min', 'max'])
    result.insert(0, 'Region', result.index.map(REGIONS))
    return result


def drought_areas(df, low, high):
    """Кількість областей на рік, де хоча б один тиждень low < VHI <= high."""
    areas = df[(df['VHI'] > low) & (df['VHI'] <= high)].groupby('Year')['Area'].nunique()
    years = range(df['Year'].min(), df['Year'].max() + 1)
    result = areas.reindex(years, fill_value=0).rename('Regions').to_frame()
    result['Percent'] = (result['Regions'] / TOTAL_AREAS * 100).round(1)
    return result


def plot_extreme_droughts(extreme):
    fig, ax = plt.subplots(figsize=(11, 4.5))
    ax.bar(extreme.index, extreme['Regions'], color='#257de0', width=0.7)
    for year, count in extreme['Regions'].items():
        if count:
            ax.text(year, count + 0.1, str(count), ha='center', color='#191919')
    ax.set_title('Regions with at least one week of extreme drought (VHI 15 or below)', loc='left')
    ax.set_ylabel('Regions out of 27')
    ax.set_ylim(0, extreme['Regions'].max() + 1)
    ax.set_xticks(range(1982, 2025, 6))
    ax.spines[['top', 'right']].set_visible(False)
    fig.savefig(os.path.join(SCREENSHOTS_DIR, 'extreme_drought_by_year.png'), dpi=130, bbox_inches='tight')
    plt.close(fig)


def plot_heatmap(df):
    table = df.pivot_table(index='Area', columns='Year', values='VHI', aggfunc='mean')
    fig, ax = plt.subplots(figsize=(13, 7.5))
    image = ax.pcolormesh(table.columns, table.index, table, cmap='Blues', shading='nearest')
    ax.set_yticks(table.index, [REGIONS[i] for i in table.index])
    ax.set_xticks(range(1982, 2025, 6))
    ax.invert_yaxis()
    ax.set_title('Average VHI by region and year (lighter = more vegetation stress)', loc='left')
    ax.spines[:].set_visible(False)
    fig.colorbar(image, ax=ax, label='Average VHI', pad=0.02)
    fig.savefig(os.path.join(SCREENSHOTS_DIR, 'average_vhi_heatmap.png'), dpi=130, bbox_inches='tight')
    plt.close(fig)


def main():
    for folder in ('data', RESULTS_DIR, SCREENSHOTS_DIR):
        os.makedirs(folder, exist_ok=True)

    if '--download' in sys.argv:
        for i in range(1, TOTAL_AREAS + 1):
            get_csv(i)
        convert_ids(to_df(RAW_DIR)).to_csv(DATASET)

    df = pd.read_csv(DATASET, index_col=0)

    extreme = drought_areas(df, -1, 15)
    moderate = drought_areas(df, 15, 35)
    extreme.to_csv(os.path.join(RESULTS_DIR, 'extreme_drought_by_year.csv'))
    moderate.to_csv(os.path.join(RESULTS_DIR, 'moderate_drought_by_year.csv'))
    get_extremum(df, 2007).to_csv(os.path.join(RESULTS_DIR, 'vhi_min_max_2007.csv'))

    plot_extreme_droughts(extreme)
    plot_heatmap(df)

    print('Extreme drought in more than 5% of regions:')
    print(extreme[extreme['Percent'] > 5])
    print('\nModerate drought in more than 90% of regions:')
    print(moderate[moderate['Percent'] > 90])


if __name__ == '__main__':
    main()
