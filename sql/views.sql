-- Share of each energy source in a country's generation.
DROP VIEW IF EXISTS source_share;
CREATE VIEW source_share AS
SELECT country, year, source, twh,
       100.0 * twh / SUM(twh) OVER (PARTITION BY country, year) AS share_pct
FROM generation;

-- Change in carbon intensity from the year before.
DROP VIEW IF EXISTS intensity_change;
CREATE VIEW intensity_change AS
SELECT country, year, carbon_intensity,
       carbon_intensity - LAG(carbon_intensity)
           OVER (PARTITION BY country ORDER BY year) AS change_from_last_year
FROM yearly;

-- First and latest year side by side: one row per country.
DROP VIEW IF EXISTS country_summary;
CREATE VIEW country_summary AS
WITH span AS (
    SELECT country, MIN(year) AS first_year, MAX(year) AS last_year
    FROM yearly GROUP BY country
)
SELECT s.country, s.first_year, s.last_year,
       a.carbon_intensity AS intensity_first,
       b.carbon_intensity AS intensity_last,
       100.0 * (b.carbon_intensity - a.carbon_intensity) / a.carbon_intensity AS change_pct,
       100.0 * b.net_imports_twh / b.demand_twh AS net_import_share_pct
FROM span s
JOIN yearly a ON a.country = s.country AND a.year = s.first_year
JOIN yearly b ON b.country = s.country AND b.year = s.last_year;

-- One row per country and year, ready for the model.
DROP VIEW IF EXISTS model_input;
CREATE VIEW model_input AS
SELECT y.country, y.year, y.carbon_intensity,
       y.carbon_intensity - LAG(y.carbon_intensity)
           OVER (PARTITION BY y.country ORDER BY y.year) AS last_change,
       MAX(CASE WHEN s.source = 'fossil' THEN s.share_pct END) AS fossil_share,
       MAX(CASE WHEN s.source = 'wind'   THEN s.share_pct END) AS wind_share,
       100.0 * y.net_imports_twh / y.demand_twh                AS import_share,
       LEAD(y.carbon_intensity)
           OVER (PARTITION BY y.country ORDER BY y.year)       AS next_intensity
FROM yearly y
JOIN source_share s ON s.country = y.country AND s.year = y.year
GROUP BY y.country, y.year;
