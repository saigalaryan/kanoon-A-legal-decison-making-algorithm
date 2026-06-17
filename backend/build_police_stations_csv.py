from __future__ import annotations

import csv
from pathlib import Path

OUTPUT = Path("datasets/locations/police_stations.csv")

ROWS = [
    ("ps-delhi-connaught-place", "Connaught Place Police Station", "New Delhi", "Delhi", "28.6330", "77.2195", "100", "Connaught Place, New Delhi", "Connaught Place"),
    ("ps-delhi-parliament-street", "Parliament Street Police Station", "New Delhi", "Delhi", "28.6247", "77.2090", "100", "Parliament Street, New Delhi", "Parliament Street"),
    ("ps-mumbai-colaba", "Colaba Police Station", "Mumbai", "Maharashtra", "18.9155", "72.8258", "100", "Colaba, Mumbai", "Colaba"),
    ("ps-mumbai-bandra", "Bandra Police Station", "Mumbai", "Maharashtra", "19.0544", "72.8406", "100", "Bandra West, Mumbai", "Bandra"),
    ("ps-bengaluru-cubbon-park", "Cubbon Park Police Station", "Bengaluru", "Karnataka", "12.9763", "77.5950", "100", "Cubbon Park, Bengaluru", "Cubbon Park"),
    ("ps-bengaluru-koramangala", "Koramangala Police Station", "Bengaluru", "Karnataka", "12.9352", "77.6245", "100", "Koramangala, Bengaluru", "Koramangala"),
    ("ps-chennai-egmore", "Egmore Police Station", "Chennai", "Tamil Nadu", "13.0732", "80.2609", "100", "Egmore, Chennai", "Egmore"),
    ("ps-chennai-adyar", "Adyar Police Station", "Chennai", "Tamil Nadu", "13.0067", "80.2570", "100", "Adyar, Chennai", "Adyar"),
    ("ps-kolkata-lalbazar", "Lalbazar Police Headquarters", "Kolkata", "West Bengal", "22.5726", "88.3639", "100", "Lalbazar Street, Kolkata", "Central Kolkata"),
    ("ps-kolkata-park-street", "Park Street Police Station", "Kolkata", "West Bengal", "22.5522", "88.3529", "100", "Park Street, Kolkata", "Park Street"),
    ("ps-hyderabad-abids", "Abids Police Station", "Hyderabad", "Telangana", "17.3898", "78.4756", "100", "Abids, Hyderabad", "Abids"),
    ("ps-hyderabad-banjara-hills", "Banjara Hills Police Station", "Hyderabad", "Telangana", "17.4126", "78.4483", "100", "Banjara Hills, Hyderabad", "Banjara Hills"),
    ("ps-pune-shivajinagar", "Shivajinagar Police Station", "Pune", "Maharashtra", "18.5308", "73.8475", "100", "Shivajinagar, Pune", "Shivajinagar"),
    ("ps-pune-koregaon-park", "Koregaon Park Police Station", "Pune", "Maharashtra", "18.5362", "73.8938", "100", "Koregaon Park, Pune", "Koregaon Park"),
    ("ps-ahmedabad-navrangpura", "Navrangpura Police Station", "Ahmedabad", "Gujarat", "23.0365", "72.5611", "100", "Navrangpura, Ahmedabad", "Navrangpura"),
    ("ps-jaipur-ashok-nagar", "Ashok Nagar Police Station", "Jaipur", "Rajasthan", "26.9124", "75.7873", "100", "Ashok Nagar, Jaipur", "Ashok Nagar"),
    ("ps-lucknow-hazratganj", "Hazratganj Police Station", "Lucknow", "Uttar Pradesh", "26.8505", "80.9467", "100", "Hazratganj, Lucknow", "Hazratganj"),
    ("ps-kochi-central", "Central Police Station", "Kochi", "Kerala", "9.9816", "76.2999", "100", "Ernakulam, Kochi", "Central Kochi"),
    ("ps-bhopal-mp-nagar", "MP Nagar Police Station", "Bhopal", "Madhya Pradesh", "23.2337", "77.4316", "100", "MP Nagar, Bhopal", "MP Nagar"),
    ("ps-patna-kotwali", "Kotwali Police Station", "Patna", "Bihar", "25.6093", "85.1235", "100", "Kotwali, Patna", "Kotwali"),
]

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
with OUTPUT.open("w", encoding="utf-8", newline="") as handle:
    writer = csv.writer(handle)
    writer.writerow(["station_id", "name", "city", "state", "latitude", "longitude", "phone", "address", "jurisdiction_area"])
    writer.writerows(ROWS)

print(f"Wrote {len(ROWS)} police station rows to {OUTPUT}")
