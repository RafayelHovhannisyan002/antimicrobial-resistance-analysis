from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import spearmanr

root = Path(__file__).resolve().parent
results = root / 'results'
results.mkdir(exist_ok=True)
start_year = 2019
min_countries = 5
series = {'AMR_INFECT_ECOLI': 'E. coli', 'AMR_INFECT_MRSA': 'MRSA'}


def analyze(raw):
    df = raw.rename(columns={'SpatialDim': 'country', 'TimeDim': 'year',
                             'NumericValue': 'resistance', 'IndicatorCode': 'indicator'})
    df = df.loc[df['SpatialDimType'].eq('COUNTRY')].copy()
    df['organism'] = df['indicator'].map(series)
    for col in ['year', 'resistance']:
        df[col] = pd.to_numeric(df[col], errors='coerce')
    df = df.dropna(subset=['country', 'year', 'resistance', 'organism'])
    df = df[df.resistance.between(0, 100) & (df.year >= start_year)]
    df = df[['country', 'year', 'organism', 'resistance']].drop_duplicates()
    if df.duplicated(['country', 'year', 'organism']).any():
        raise ValueError('Multiple estimates per country-year: inspect source dimensions before aggregating.')
    if df.empty:
        raise ValueError('No usable country-level records.')
    df.to_csv(results / 'cleaned_data.csv', index=False)
    summary = df.groupby(['year', 'organism']).resistance.agg(['count', 'median', 'mean', 'std']).reset_index()
    summary.to_csv(results / 'summary_statistics.csv', index=False)
    trend = summary[summary['count'] >= min_countries]
    sns.lineplot(data=trend, x='year', y='median', hue='organism', marker='o')
    plt.ylabel('Median reported resistance (%)')
    plt.title('Resistance among reporting countries')
    plt.tight_layout(); plt.savefig(results / 'resistance_trends.png', dpi=180); plt.close()
    paired = df.pivot(index=['country', 'year'], columns='organism', values='resistance').dropna()
    if not set(series.values()).issubset(paired.columns) or paired.empty:
        print('No paired observations available.'); return
    year = int(paired.reset_index().year.max())
    latest = paired.xs(year, level='year')
    latest.to_csv(results / 'paired_country_comparison.csv')
    plt.figure(figsize=(7, max(3, len(latest) * .28)))
    sns.heatmap(latest.sort_values('E. coli', ascending=False), cmap='viridis', vmin=0, vmax=100)
    plt.title(f'Reported resistance (%) — {year}')
    plt.tight_layout(); plt.savefig(results / 'resistance_heatmap.png', dpi=180); plt.close()
    if len(latest) >= min_countries and latest.nunique().min() > 1:
        rho, p = spearmanr(latest['E. coli'], latest['MRSA'])
        pd.DataFrame([{'year': year, 'countries': len(latest), 'rho': rho, 'p_value': p}]).to_csv(results / 'correlation.csv', index=False)
    print(summary.to_string(index=False))


if __name__ == '__main__':
    import requests
    frames = []
    for code in series:
        url = f'https://ghoapi.azureedge.net/api/{code}'
        rows = []
        while url:
            response = requests.get(url, timeout=60)
            response.raise_for_status()
            payload = response.json()
            rows.extend(payload['value'])
            url = payload.get('@odata.nextLink')
        frame = pd.DataFrame(rows)
        frame['IndicatorCode'] = code
        frames.append(frame)
    raw = pd.concat(frames, ignore_index=True)
    raw.to_csv(root / 'data' / 'who_raw.csv', index=False)
    analyze(raw)
