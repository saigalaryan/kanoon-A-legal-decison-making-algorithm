from __future__ import annotations

from typing import List, Optional

from schemas import LawyerResponse

NALSA_SOURCE = "https://nalsa.gov.in/services/legal-aid"
SLSA_SOURCE = "https://nalsa.gov.in/state-lsas"
HELPLINE = "15100"

STATE_CAPITALS = {
    "Andhra Pradesh": "Amaravati",
    "Arunachal Pradesh": "Itanagar",
    "Assam": "Guwahati",
    "Bihar": "Patna",
    "Chhattisgarh": "Raipur",
    "Goa": "Panaji",
    "Gujarat": "Ahmedabad",
    "Haryana": "Chandigarh",
    "Himachal Pradesh": "Shimla",
    "Jharkhand": "Ranchi",
    "Karnataka": "Bengaluru",
    "Kerala": "Kochi",
    "Madhya Pradesh": "Bhopal",
    "Maharashtra": "Mumbai",
    "Manipur": "Imphal",
    "Meghalaya": "Shillong",
    "Mizoram": "Aizawl",
    "Nagaland": "Kohima",
    "Odisha": "Bhubaneswar",
    "Punjab": "Chandigarh",
    "Rajasthan": "Jaipur",
    "Sikkim": "Gangtok",
    "Tamil Nadu": "Chennai",
    "Telangana": "Hyderabad",
    "Tripura": "Agartala",
    "Uttar Pradesh": "Lucknow",
    "Uttarakhand": "Dehradun",
    "West Bengal": "Kolkata",
    "Andaman and Nicobar Islands": "Port Blair",
    "Chandigarh": "Chandigarh",
    "Dadra and Nagar Haveli and Daman and Diu": "Daman",
    "Delhi": "New Delhi",
    "Jammu and Kashmir": "Srinagar",
    "Ladakh": "Leh",
    "Lakshadweep": "Kavaratti",
    "Puducherry": "Puducherry",
}

SPECIALIZATIONS = [
    "Criminal Legal Aid, FIR Assistance, Bail Guidance",
    "Women and Child Protection, POCSO, Domestic Violence",
    "Cybercrime, Financial Fraud, Victim Compensation Guidance",
]


def _slug(value: str) -> str:
    return value.lower().replace("&", "and").replace(" ", "-").replace("/", "-")


def _entries() -> List[LawyerResponse]:
    rows = []
    for state, city in STATE_CAPITALS.items():
        slug = _slug(state)
        rows.extend([
            LawyerResponse(
                id=f"slsa-{slug}",
                name=f"{state} State Legal Services Authority",
                city=city,
                state=state,
                specialization=SPECIALIZATIONS[0],
                phone=HELPLINE,
                email="Use official SLSA/DLSA contact page",
                bar_council_id="Legal Services Authorities Act panel access",
                years_experience=0,
                languages_spoken=["English", "Hindi", "Regional language"],
                source_url=SLSA_SOURCE,
                source_type="Official SLSA access point",
            ),
            LawyerResponse(
                id=f"dlsa-{slug}",
                name=f"{city} District Legal Services Authority",
                city=city,
                state=state,
                specialization=SPECIALIZATIONS[1],
                phone=HELPLINE,
                email="Apply through DLSA/SLSA legal aid desk",
                bar_council_id="District panel advocate access",
                years_experience=0,
                languages_spoken=["English", "Hindi", "Regional language"],
                source_url=SLSA_SOURCE,
                source_type="Official DLSA/panel advocate access",
            ),
            LawyerResponse(
                id=f"panel-{slug}",
                name=f"NALSA Panel Advocate Access - {state}",
                city=city,
                state=state,
                specialization=SPECIALIZATIONS[2],
                phone=HELPLINE,
                email="Apply through NALSA/SLSA legal aid",
                bar_council_id="NALSA legal aid panel access",
                years_experience=0,
                languages_spoken=["English", "Hindi", "Regional language"],
                source_url=NALSA_SOURCE,
                source_type="Official legal-aid helpline",
            ),
        ])
    return rows


class LawyerDirectory:
    def __init__(self):
        self.rows = _entries()

    def search(self, crime_type: Optional[str] = None, city: Optional[str] = None, language: Optional[str] = None) -> List[LawyerResponse]:
        crime = (crime_type or "").strip().lower()
        city_query = (city or "").strip().lower()
        lang = (language or "").strip().lower()
        matches = []
        for row in self.rows:
            haystack = f"{row.name} {row.city} {row.state} {row.specialization}".lower()
            if city_query and city_query not in haystack:
                continue
            if crime and crime not in row.specialization.lower() and not any(word in row.specialization.lower() for word in crime.split()):
                continue
            if lang and lang not in " ".join(row.languages_spoken).lower():
                continue
            matches.append(row)
        return matches[:60]
