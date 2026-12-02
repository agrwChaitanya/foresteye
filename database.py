import sqlite3
import pandas as pd
import random
from datetime import datetime, timedelta
import os

DB_PATH = "foresteye.db"

ZONES = [
    "Zone A – Delawadi Buffer (Sehore Fringe)",
    "Zone B – Jhiri Gate Corridor",
    "Zone C – Bhimbetka Forest Edge",
    "Zone D – Budhni Railway & Riverine Belt"
]

SPECIES_ROSTER = {
    "Critical Risk (Apex Predators)": [
        ("Tiger (Panthera tigris)", "Critical Risk"),
        ("Indian Leopard (Panthera pardus fusca)", "Critical Risk")
    ],
    "Moderate Risk (Conflict / Large Mammals)": [
        ("Sloth Bear (Melursus ursinus)", "Moderate Risk"),
        ("Wild Boar (Sus scrofa)", "Moderate Risk"),
        ("Nilgai (Boselaphus tragocamelus)", "Moderate Risk")
    ],
    "Low Risk (Prey / Biodiversity Indicators)": [
        ("Spotted Deer / Chital (Axis axis)", "Low Risk"),
        ("Sambar Deer (Rusa unicolor)", "Low Risk"),
        ("Dhole / Indian Wild Dog (Cuon alpinus)", "Low Risk"),
        ("Striped Hyena (Hyaena hyaena)", "Low Risk")
    ]
}

FLATTENED_SPECIES = []
for category, species_list in SPECIES_ROSTER.items():
    for name, risk in species_list:
        FLATTENED_SPECIES.append((name, risk))

ACTION_STATUSES = ["Alert Dispatched", "Under Observation", "Logged"]

def get_connection():
    return sqlite3.connect(DB_PATH)

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sightings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            zone TEXT NOT NULL,
            species TEXT NOT NULL,
            count INTEGER NOT NULL,
            confidence REAL NOT NULL,
            risk_level TEXT NOT NULL,
            image_path TEXT,
            action_status TEXT NOT NULL
        )
    ''')
    conn.commit()
    
    # Check if table has data; if not, seed 180 records across past 30 days
    cursor.execute("SELECT COUNT(*) FROM sightings")
    count = cursor.fetchone()[0]
    if count == 0:
        seed_data(conn)
    
    conn.close()

def seed_data(conn):
    cursor = conn.cursor()
    now = datetime.now()
    records = []
    
    # Generate ~180 records over 30 days
    for _ in range(180):
        days_ago = random.uniform(0, 30)
        # Weight towards nocturnal or early morning/evening hours for realism
        hour = random.choice([
            random.randint(20, 23), 
            random.randint(0, 5), 
            random.randint(6, 9), 
            random.randint(17, 19),
            random.randint(10, 16)
        ])
        minute = random.randint(0, 59)
        s_time = now - timedelta(days=days_ago)
        s_time = s_time.replace(hour=hour, minute=minute, second=random.randint(0, 59))
        
        zone = random.choice(ZONES)
        species_info = random.choice(FLATTENED_SPECIES)
        species_name = species_info[0]
        risk_level = species_info[1]
        
        animal_count = 1 if "Critical" in risk_level else random.choice([1, 2, 3, 4, 5])
        confidence = round(random.uniform(0.75, 0.98), 2)
        
        if risk_level == "Critical Risk":
            action_status = "Alert Dispatched" if "Buffer" in zone or "Corridor" in zone else "Under Observation"
        elif risk_level == "Moderate Risk":
            action_status = random.choice(["Under Observation", "Logged"])
        else:
            action_status = "Logged"
            
        records.append((
            s_time.strftime("%Y-%m-%d %H:%M:%S"),
            zone,
            species_name,
            animal_count,
            confidence,
            risk_level,
            None,
            action_status
        ))
        
    cursor.executemany('''
        INSERT INTO sightings (timestamp, zone, species, count, confidence, risk_level, image_path, action_status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', records)
    conn.commit()

def get_sightings_df():
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM sightings ORDER BY timestamp DESC", conn)
    conn.close()
    return df

def add_sighting_record(timestamp, zone, species, count, confidence, risk_level, image_path, action_status):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO sightings (timestamp, zone, species, count, confidence, risk_level, image_path, action_status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (timestamp, zone, species, count, confidence, risk_level, image_path, action_status))
    conn.commit()
    conn.close()
