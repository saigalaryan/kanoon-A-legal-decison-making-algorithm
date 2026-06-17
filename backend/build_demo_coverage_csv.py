from __future__ import annotations

import csv
from pathlib import Path

CASE_OUTPUT = Path("datasets/cases/demo_coverage_cases.csv")
POLICE_OUTPUT = Path("datasets/locations/police_stations.csv")

STATES = [
    ("Andhra Pradesh", "Visakhapatnam", "17.6868", "83.2185"),
    ("Arunachal Pradesh", "Itanagar", "27.0844", "93.6053"),
    ("Assam", "Guwahati", "26.1445", "91.7362"),
    ("Bihar", "Patna", "25.5941", "85.1376"),
    ("Chhattisgarh", "Raipur", "21.2514", "81.6296"),
    ("Goa", "Panaji", "15.4909", "73.8278"),
    ("Gujarat", "Ahmedabad", "23.0225", "72.5714"),
    ("Haryana", "Gurugram", "28.4595", "77.0266"),
    ("Himachal Pradesh", "Shimla", "31.1048", "77.1734"),
    ("Jharkhand", "Ranchi", "23.3441", "85.3096"),
    ("Karnataka", "Bengaluru", "12.9716", "77.5946"),
    ("Kerala", "Kochi", "9.9312", "76.2673"),
    ("Madhya Pradesh", "Bhopal", "23.2599", "77.4126"),
    ("Maharashtra", "Mumbai", "19.0760", "72.8777"),
    ("Manipur", "Imphal", "24.8170", "93.9368"),
    ("Meghalaya", "Shillong", "25.5788", "91.8933"),
    ("Mizoram", "Aizawl", "23.7271", "92.7176"),
    ("Nagaland", "Kohima", "25.6751", "94.1086"),
    ("Odisha", "Bhubaneswar", "20.2961", "85.8245"),
    ("Punjab", "Ludhiana", "30.9010", "75.8573"),
    ("Rajasthan", "Jaipur", "26.9124", "75.7873"),
    ("Sikkim", "Gangtok", "27.3314", "88.6138"),
    ("Tamil Nadu", "Chennai", "13.0827", "80.2707"),
    ("Telangana", "Hyderabad", "17.3850", "78.4867"),
    ("Tripura", "Agartala", "23.8315", "91.2868"),
    ("Uttar Pradesh", "Lucknow", "26.8467", "80.9462"),
    ("Uttarakhand", "Dehradun", "30.3165", "78.0322"),
    ("West Bengal", "Kolkata", "22.5726", "88.3639"),
    ("Andaman and Nicobar Islands", "Port Blair", "11.6234", "92.7265"),
    ("Chandigarh", "Chandigarh", "30.7333", "76.7794"),
    ("Dadra and Nagar Haveli and Daman and Diu", "Daman", "20.3974", "72.8328"),
    ("Delhi", "New Delhi", "28.6139", "77.2090"),
    ("Jammu and Kashmir", "Srinagar", "34.0837", "74.7973"),
    ("Ladakh", "Leh", "34.1526", "77.5771"),
    ("Lakshadweep", "Kavaratti", "10.5593", "72.6358"),
    ("Puducherry", "Puducherry", "11.9416", "79.8083"),
]

CRIMES = [
    ("Murder", "302;304;307", "intentional killing, culpable homicide, and attempt to murder"),
    ("Attempt to Murder", "307;506", "life-threatening assault with intent or knowledge likely to cause death"),
    ("Rape", "376;376A;376D", "sexual assault, aggravated sexual assault, and survivor protection"),
    ("Sexual Harassment", "354A;509", "unwelcome sexual conduct, gestures, remarks, and workplace or public harassment"),
    ("Stalking", "354D;509;506;66E", "physical or cyber stalking, threats, and privacy violation"),
    ("Voyeurism", "354C;66E;67", "hidden recording, private image capture, and electronic sharing"),
    ("Assault on Woman", "354;354B;506", "assault or criminal force against a woman"),
    ("Domestic Violence", "498A;506", "cruelty, threats, and abuse in a domestic relationship"),
    ("Dowry Harassment", "498A;304B", "dowry demand, cruelty, harassment, and dowry death risk"),
    ("Dowry Death", "304B;498A", "unnatural death connected with dowry harassment"),
    ("Theft", "379;380", "property theft from person, vehicle, home, or workplace"),
    ("Robbery", "392;506", "property taking with force, fear, or weapon threat"),
    ("Dacoity", "395;392", "group robbery by five or more persons"),
    ("Cheating and Fraud", "420;406;468;471", "deception, forged documents, investment fraud, and breach of trust"),
    ("Cyber Financial Fraud", "66C;66D;420", "UPI, OTP, identity theft, and online payment fraud"),
    ("Cyber Harassment", "66;66E;67;67A;72", "online abuse, obscene sharing, fake profiles, and privacy breach"),
    ("Kidnapping", "363;364", "kidnapping, abduction, confinement, and missing-person risk"),
    ("POCSO Offence", "4;6;8;12", "child sexual assault, aggravated assault, and child harassment"),
    ("Extortion", "384;503;506", "blackmail, unlawful demand, intimidation, and coercion"),
    ("Criminal Intimidation", "503;506", "threats of injury, reputation harm, or unlawful pressure"),
    ("Assault", "323;324;325;506", "physical attack, hurt, grievous hurt, and threat"),
    ("Property Mischief", "426;427;435", "damage to property, vehicle, shop, or dwelling"),
    ("Criminal Trespass", "441;447;448;506", "unlawful entry into home, land, shop, or workplace"),
    ("Defamation and Insult", "499;500;509", "reputation harm, insult to modesty, and public allegation"),
    ("Human Trafficking", "370;372;373", "recruitment, transport, exploitation, and victim rescue"),
    ("Drug Offence", "NDPS", "possession, trafficking, sale, and recovery of narcotic substances"),
    ("Arms Offence", "Arms Act", "illegal weapon possession, display, use, or trafficking"),
    ("SC/ST Atrocities", "SC/ST Act;506", "caste-based insult, intimidation, dispossession, or violence"),
    ("Acid Attack", "326A;326B;307", "acid throwing, acid attempt, severe injury, and emergency care"),
    ("Hit and Run", "279;337;338;304A", "rash driving, collision, injury, fatal accident, and fleeing scene"),
]

CASE_HEADER = [
    "case_id", "case_name", "year", "court", "state", "crime_type", "ipc_sections",
    "summary", "outcome", "significance", "victim_details", "accused_details",
    "source_url", "source_query",
]

POLICE_HEADER = ["station_id", "name", "city", "state", "latitude", "longitude", "phone", "address", "jurisdiction_area"]

CURATED_POLICE_STATIONS = [
    ("ps-delhi-connaught-place", "Connaught Place Police Station", "New Delhi", "Delhi", "28.6330", "77.2195", "112", "Connaught Place, New Delhi", "Connaught Place"),
    ("ps-delhi-parliament-street", "Parliament Street Police Station", "New Delhi", "Delhi", "28.6247", "77.2090", "112", "Parliament Street, New Delhi", "Parliament Street"),
    ("ps-delhi-karol-bagh", "Karol Bagh Police Station", "New Delhi", "Delhi", "28.6514", "77.1900", "112", "Karol Bagh, New Delhi", "Karol Bagh"),
    ("ps-mumbai-colaba", "Colaba Police Station", "Mumbai", "Maharashtra", "18.9155", "72.8258", "112", "Colaba, Mumbai", "Colaba"),
    ("ps-mumbai-bandra", "Bandra Police Station", "Mumbai", "Maharashtra", "19.0544", "72.8406", "112", "Bandra West, Mumbai", "Bandra"),
    ("ps-bengaluru-cubbon-park", "Cubbon Park Police Station", "Bengaluru", "Karnataka", "12.9763", "77.5950", "112", "Cubbon Park, Bengaluru", "Cubbon Park"),
    ("ps-bengaluru-koramangala", "Koramangala Police Station", "Bengaluru", "Karnataka", "12.9352", "77.6245", "112", "Koramangala, Bengaluru", "Koramangala"),
    ("ps-chennai-egmore", "Egmore Police Station", "Chennai", "Tamil Nadu", "13.0732", "80.2609", "112", "Egmore, Chennai", "Egmore"),
    ("ps-chennai-adyar", "Adyar Police Station", "Chennai", "Tamil Nadu", "13.0067", "80.2570", "112", "Adyar, Chennai", "Adyar"),
    ("ps-kolkata-lalbazar", "Lalbazar Police Headquarters", "Kolkata", "West Bengal", "22.5726", "88.3639", "112", "Lalbazar Street, Kolkata", "Central Kolkata"),
    ("ps-kolkata-park-street", "Park Street Police Station", "Kolkata", "West Bengal", "22.5522", "88.3529", "112", "Park Street, Kolkata", "Park Street"),
    ("ps-hyderabad-abids", "Abids Police Station", "Hyderabad", "Telangana", "17.3898", "78.4756", "112", "Abids, Hyderabad", "Abids"),
    ("ps-hyderabad-banjara-hills", "Banjara Hills Police Station", "Hyderabad", "Telangana", "17.4126", "78.4483", "112", "Banjara Hills, Hyderabad", "Banjara Hills"),
    ("ps-pune-shivajinagar", "Shivajinagar Police Station", "Pune", "Maharashtra", "18.5308", "73.8475", "112", "Shivajinagar, Pune", "Shivajinagar"),
    ("ps-pune-koregaon-park", "Koregaon Park Police Station", "Pune", "Maharashtra", "18.5362", "73.8938", "112", "Koregaon Park, Pune", "Koregaon Park"),
    ("ps-jaipur-ashok-nagar", "Ashok Nagar Police Station", "Jaipur", "Rajasthan", "26.9124", "75.7873", "112", "Ashok Nagar, Jaipur", "Ashok Nagar"),
    ("ps-lucknow-hazratganj", "Hazratganj Police Station", "Lucknow", "Uttar Pradesh", "26.8505", "80.9467", "112", "Hazratganj, Lucknow", "Hazratganj"),
]


def slug(value: str) -> str:
    return "".join(ch.lower() if ch.isalnum() else "-" for ch in value).strip("-").replace("--", "-")


def build_cases(cycles: int = 10) -> int:
    CASE_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with CASE_OUTPUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(CASE_HEADER)
        for cycle in range(1, cycles + 1):
            for state_index, (state, city, _, _) in enumerate(STATES, start=1):
                for crime_index, (crime, sections, pattern) in enumerate(CRIMES, start=1):
                    count += 1
                    year = 2016 + ((cycle + state_index + crime_index) % 10)
                    writer.writerow([
                        f"demo-coverage-{count:05d}",
                        f"Demo Reference: {crime} in {state} #{cycle}",
                        year,
                        "Demo legal coverage reference",
                        state,
                        crime,
                        sections,
                        (
                            f"Synthetic demo coverage row for {pattern} fact pattern in {city}, {state}. "
                            "Use this row for retrieval coverage only; verify real matters against FIRs, statutes, and judgments."
                        ),
                        "Demo reference only; not a real court outcome.",
                        (
                            f"Covers {crime} workflows for {state}, including complaint triage, evidence preservation, "
                            "emergency response, victim rights, section matching, and local police-station lookup."
                        ),
                        "Demo reference only; victim details not applicable.",
                        "Demo reference only; accused details not applicable.",
                        "",
                        "Generated demo coverage dataset, not a court record.",
                    ])
    return count


def build_police_stations() -> int:
    POLICE_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    written = set()
    curated_states = {row[3] for row in CURATED_POLICE_STATIONS}
    count = 0
    with POLICE_OUTPUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(POLICE_HEADER)
        for row in CURATED_POLICE_STATIONS:
            writer.writerow(row)
            written.add(row[0])
            count += 1
        for state, city, lat, lng in STATES:
            if state in curated_states:
                continue
            station_id = f"ps-{slug(state)}-control-room"
            if station_id in written:
                continue
            writer.writerow([
                station_id,
                f"{city} City Police Control Room",
                city,
                state,
                lat,
                lng,
                "112",
                f"Police control room, {city}, {state}",
                f"{city} city jurisdiction",
            ])
            count += 1
    return count


if __name__ == "__main__":
    case_count = build_cases()
    police_count = build_police_stations()
    print(f"Wrote {case_count} demo coverage case rows to {CASE_OUTPUT}")
    print(f"Wrote {police_count} state/UT police station rows to {POLICE_OUTPUT}")
