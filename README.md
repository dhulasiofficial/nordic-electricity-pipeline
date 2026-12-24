# Nordic electricity pipeline

A small data engineering project: it downloads open energy data, checks it, stores it in a SQL
database, and answers one question.

**How has the carbon footprint of electricity changed in the Nordic countries since 2000?**

![Carbon intensity in five Nordic countries](reports/carbon_intensity.png)

## What the data shows

- **Finland cut the carbon intensity of its electricity by 77%**, from 247 to 57 g CO₂/kWh
  (2000 to 2025). Denmark cut its own by 82%, from a much higher start.
- **Fossil fuels fell from 34% to 4% of Finland's generation.** Wind grew from almost nothing to 27%,
  and nuclear output rose from 22 to 33 TWh.
- **Sweden, Norway and Iceland were already low in 2000**, so they changed little.

![Electricity generation in Finland by source](reports/finland_mix.png)

## How it works

```
Our World in Data CSV -> transform and check (pandas) -> SQLite -> SQL views -> charts, model
```

| Step | File | What it does |
|---|---|---|
| Extract | `pipeline/extract.py` | Downloads the source file once |
| Transform | `pipeline/transform.py` | Makes two tidy tables, then runs data quality checks |
| Load | `pipeline/load.py` | Rebuilds the SQLite database, so reruns never duplicate rows |
| Query | `sql/views.sql` | Shares, yearly changes and model input, with window functions |
| Model | `pipeline/model.py` | Predicts next year's carbon intensity |

The pipeline stops if a country is missing, a value is empty or negative, or the energy sources do
not add up to the reported total.

## Can next year be predicted?

I compared a ridge regression with a simple baseline that says "next year will be like this year".
Each prediction uses only earlier years for training. The numbers are the average error in
g CO₂/kWh for predicted years from 2011 on (lower is better).

| Country | Baseline | Ridge regression |
|---|---|---|
| Denmark | 46.6 | **43.8** |
| Finland | 26.8 | **26.1** |
| Iceland | **0.3** | 0.8 |
| Norway | **1.8** | 5.0 |
| Sweden | **2.8** | 8.8 |
| All countries | **15.9** | 17.1 |

**The model does not beat the baseline overall.** It helps slightly in Denmark and Finland, where
intensity is falling, but does worse in the stable countries. With one row per country and year
there is little to learn from. Monthly data and weather would be the next thing to try.

## Run it

```bash
pip install -r requirements.txt
python main.py             # add --refresh to download the data again
python -m pytest
```

The source data is updated over time, so new runs can give slightly different numbers.

## Limits

- Carbon intensity covers electricity generated in a country, not the electricity it imports.
- Data for Iceland ends in 2024; the other countries run to 2025.

## Credits

Data: [Our World in Data energy dataset](https://github.com/owid/energy-data) (CC BY 4.0), which
builds on Ember and the Energy Institute. Code: MIT licence. Built with AI assistance (Claude).
