# EV Charging Analytics | Power BI

An electric-vehicle charging analytics project that combines a Power BI dashboard with a Python CSV-to-MySQL upload script.

**Pipeline / Architecture:** Kaggle CSV (8,354 records, 27 attributes) → Python / Pandas (`upload_ev_data.py`) → Cloud MySQL → Power BI (Star Schema & 21 DAX Measures).

## Dashboard Preview

![EV Charging Performance and Sustainability Overview](dashboard_screenshots/01_charging_operations.png)

The dashboard includes date, station, and location-type filters; charging, energy, revenue, and sustainability KPIs; and charts for location, vehicle type, weekday sessions, and daily energy.

### How to View the Dashboard

Recruiters can preview the dashboard in the screenshot above, or download [`EV_Charging_Dashboard.pbix`](EV_Charging_Dashboard.pbix) and open it in Power BI Desktop.

## Dashboard Snapshot

Dataset size: **8,354 records**. Selected date range: **01-01-2025 to 29-03-2025**.

- **Total revenue:** 3.25M (currency not specified in the upload script)
- **Total sessions:** ~8K (rounded display from 8,354 records)
- **Total energy:** 326.47K kWh
- **Average waiting time:** 9.53 minutes
- **Renewable share:** 35.31%, compared with a displayed 50% target
- **Active stations:** 20
- **Active chargers:** 200
- **Unique vehicles:** ~8K (rounded display)
- **Sessions per day:** 94.93
- **Peak charging demand:** 104.99 (unit not specified in the upload script)
- **Energy by location type:** Urban 163.68K kWh (50.14%); Highway 162.79K kWh (49.86%)

## Key Insights & Business Impact

- Renewable share is **35.31%**, **14.69 percentage points** below the displayed **50% target**.
- Energy consumption is balanced between Urban (**163.68K kWh, 50.14%**) and Highway (**162.79K kWh, 49.86%**) locations.
- The 7-day rolling average energy view and day-of-week session tracking help identify energy and charging-demand patterns.

## Data Source

The project uses the [Electric Vehicle Charging Demand Dataset on Kaggle](https://www.kaggle.com/datasets/ziya07/electric-vehicle-charging-demand-dataset).

## Data Model

The Power BI model is a star schema:

- **Fact table:** `charging_sessions`, containing 27 attributes
- **Dimensions:** Date, Vehicle, Station, and Charger
- **Relationships:** One-to-many from each dimension to the fact table
  - Date dimension `date` -> `charging_sessions[EventDate]`
  - Vehicle dimension `vehicle_id` -> `charging_sessions[vehicle_id]`
  - Station dimension `station_id` -> `charging_sessions[station_id]`
  - Charger dimension `assigned_charger_id` -> `charging_sessions[assigned_charger_id]`

`EventDate` is derived in Power BI from the fact table timestamp:

```DAX
EventDate =
    DATE(
        YEAR(charging_sessions[timestamp]),
        MONTH(charging_sessions[timestamp]),
        DAY(charging_sessions[timestamp])
    )
```

The Date dimension includes date, year, month, day, day number, day of the week, and an `isWeekend` field. The Vehicle dimension includes `vehicle_id` and `vehicle_type`.

## DAX Measures

The dashboard includes 21 measures/KPIs:

### Scale & Revenue

- Active Chargers
- Active Stations
- Revenue per Session
- Sessions per Day
- Total Energy KWH
- Total Revenue
- Total Sessions
- Unique Vehicles

### Operations & Load

- Avg Charging Duration
- Avg Charging Power
- Avg Energy per Session
- Avg Initial SOC
- Avg Queue Length
- Avg Reward
- Avg Station Load
- Avg Waiting Time (mins)
- Energy 7D Rolling Avg
- Peak Charging Demand
- Peak Station Load %

### Sustainability

- Green Energy kWh
- Renewable Share %

## CSV Upload Script

[`python_script/upload_ev_data.py`](python_script/upload_ev_data.py) reads a CSV, creates a `charging_sessions` table if needed, uploads the rows to MySQL, and reports the row count. It prompts for the CSV path and database password.

### Run

Install the script's Python dependencies:

```bash
python -m pip install pandas mysql-connector-python
```

Then run:

```bash
python python_script/upload_ev_data.py
```

Provide the CSV path and database password when prompted. The script assigns its expected field names by column position, so use a CSV with the expected 27 fields in the expected order.

The script currently defines its MySQL connection settings in the source code. Review those settings for your environment before running it, and do not commit database credentials.

## Repository Contents

```text
ev-charging-analytics-powerbi/
|-- EV_Charging_Dashboard.pbix
|-- README.md
|-- dashboard_screenshots/
|   `-- 01_charging_operations.png
`-- python_script/
    `-- upload_ev_data.py

```

## Future Enhancements

- Move MySQL connection settings in `python_script/upload_ev_data.py` to environment variables (`.env`).
- Add automated incremental loads with logging and data validation.
- Create Power BI drill-through and hover tooltip pages for station-level analysis.
- Add an hourly peak-demand heatmap/KPI.
- Explore short-term Python/ML forecasting for charging demand and renewable capacity.
- Publish a live Power BI Service embed link or a short video walkthrough.
