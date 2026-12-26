import pandas as pd
import mysql.connector
from getpass import getpass
from datetime import datetime

# -----------------------------
# AIVEN MYSQL CONNECTION
# -----------------------------
HOST = "evchargingmysql-evchargingintelligence.a.aivencloud.com"
PORT = 26595
USER = "avnadmin"
DATABASE = "defaultdb"

print("=== EV Charging Data Upload ===")

# Ask for password securely
PASSWORD = getpass("Enter your Aiven MySQL password: ")

# Ask for CSV location
CSV_PATH = input("Enter the full path of your CSV file: ").strip().strip('"')

print("\nReading CSV...")

df = pd.read_csv(CSV_PATH)

print(f"Rows found: {len(df)}")
print(f"Columns found: {len(df.columns)}")

# -----------------------------
# STANDARDIZE COLUMN NAMES
# -----------------------------
df.columns = [
    "timestamp",
    "station_id",
    "location_type",
    "vehicle_id",
    "vehicle_type",
    "arrival_time",
    "charging_start_time",
    "charging_end_time",
    "waiting_time_mins",
    "battery_capacity_kwh",
    "initial_soc_pct",
    "final_soc_pct",
    "energy_consumed_kwh",
    "charging_power_kw",
    "charging_duration_mins",
    "queue_length",
    "station_load_pct",
    "electricity_price",
    "renewable_energy_ratio",
    "traffic_density",
    "weather_condition",
    "day_of_week",
    "time_slot",
    "charging_demand",
    "assigned_charger_id",
    "charging_priority",
    "optimization_reward"
]

# Convert datetime columns
datetime_columns = [
    "timestamp",
    "arrival_time",
    "charging_start_time",
    "charging_end_time"
]

for col in datetime_columns:
    df[col] = pd.to_datetime(df[col], format="mixed", dayfirst=True)

# -----------------------------
# CONNECT TO AIVEN
# -----------------------------
print("\nConnecting to Aiven MySQL...")

conn = mysql.connector.connect(
    host=HOST,
    port=PORT,
    user=USER,
    password=PASSWORD,
    database=DATABASE,
    ssl_disabled=False
)

cursor = conn.cursor()

print("Connected successfully!")

# -----------------------------
# CREATE TABLE
# -----------------------------
print("\nCreating table...")

cursor.execute("""
CREATE TABLE IF NOT EXISTS charging_sessions (
    session_id INT AUTO_INCREMENT PRIMARY KEY,
    timestamp DATETIME,
    station_id VARCHAR(10),
    location_type VARCHAR(20),
    vehicle_id VARCHAR(20),
    vehicle_type VARCHAR(30),
    arrival_time DATETIME,
    charging_start_time DATETIME,
    charging_end_time DATETIME,
    waiting_time_mins INT,
    battery_capacity_kwh DECIMAL(10,2),
    initial_soc_pct DECIMAL(6,2),
    final_soc_pct DECIMAL(6,2),
    energy_consumed_kwh DECIMAL(10,2),
    charging_power_kw DECIMAL(8,2),
    charging_duration_mins DECIMAL(10,2),
    queue_length INT,
    station_load_pct DECIMAL(10,4),
    electricity_price DECIMAL(10,2),
    renewable_energy_ratio DECIMAL(8,4),
    traffic_density VARCHAR(15),
    weather_condition VARCHAR(20),
    day_of_week VARCHAR(15),
    time_slot VARCHAR(15),
    charging_demand DECIMAL(10,2),
    assigned_charger_id VARCHAR(15),
    charging_priority VARCHAR(15),
    optimization_reward DECIMAL(12,4)
)
""")

conn.commit()

# -----------------------------
# INSERT DATA
# -----------------------------
print("Uploading data...")

insert_query = """
INSERT INTO charging_sessions (
    timestamp,
    station_id,
    location_type,
    vehicle_id,
    vehicle_type,
    arrival_time,
    charging_start_time,
    charging_end_time,
    waiting_time_mins,
    battery_capacity_kwh,
    initial_soc_pct,
    final_soc_pct,
    energy_consumed_kwh,
    charging_power_kw,
    charging_duration_mins,
    queue_length,
    station_load_pct,
    electricity_price,
    renewable_energy_ratio,
    traffic_density,
    weather_condition,
    day_of_week,
    time_slot,
    charging_demand,
    assigned_charger_id,
    charging_priority,
    optimization_reward
)
VALUES (
    %s, %s, %s, %s, %s, %s, %s, %s, %s,
    %s, %s, %s, %s, %s, %s, %s, %s, %s,
    %s, %s, %s, %s, %s, %s, %s, %s, %s
)
"""

def clean_value(value):
    if pd.isna(value):
        return None

    if isinstance(value, pd.Timestamp):
        return value.to_pydatetime()

    # Convert NumPy numeric types to normal Python types
    if hasattr(value, "item"):
        return value.item()

    return value

data = [
    tuple(clean_value(value) for value in row)
    for row in df.itertuples(index=False, name=None)
]

cursor.executemany(insert_query, data)
conn.commit()

print(f"\nSUCCESS! {cursor.rowcount} rows uploaded.")

# -----------------------------
# VERIFY
# -----------------------------
cursor.execute("SELECT COUNT(*) FROM charging_sessions")
count = cursor.fetchone()[0]

print(f"Rows currently in MySQL: {count}")

cursor.close()
conn.close()

print("\nUpload complete.")