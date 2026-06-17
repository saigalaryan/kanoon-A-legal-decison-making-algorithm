from __future__ import annotations

import csv
import math
import re
from pathlib import Path
from typing import Dict, List
from uuid import uuid4

from config import settings
from schemas import AnalyzeRequest, AnalyzeResponse, CaseResult, CrimeStatistics, EmergencyContacts

SECTION_BY_CRIME = {
    "Stalking": ["354D", "506", "509", "66E"],
    "Cyber Financial Fraud": ["66C", "66D", "420"],
    "Cyber Harassment": ["66", "66E", "67", "67A", "72"],
    "Cybercrime": ["66", "66C", "66D", "66E", "67", "72"],
    "Theft": ["379", "380"],
    "Robbery": ["392"],
    "Dacoity": ["395", "396", "399", "402", "392"],
    "Murder": ["302", "304", "307"],
    "Rape": ["376", "376A", "376D"],
    "POCSO Offence": ["4", "6", "8", "12"],
    "Dowry Harassment": ["498A", "304B"],
    "Dowry Death": ["304B", "498A"],
    "Domestic Violence": ["498A", "506"],
    "Kidnapping": ["363", "364"],
    "Missing Person and Abduction Risk": ["363", "364"],
    "Cheating and Fraud": ["420", "406", "66D"],
    "Fraud": ["420", "406", "66D"],
    "Extortion": ["384", "503", "506"],
    "Criminal Intimidation": ["503", "506"],
    "Sexual Harassment": ["354A", "509"],
    "Voyeurism": ["354C", "66E", "67"],
    "Assault on Woman": ["354", "354B", "506"],
    "Assault": ["323", "324", "325", "326", "506"],
    "Property Mischief": ["426"],
    "Criminal Trespass": ["441", "447", "448"],
    "Defamation and Insult": ["509", "503", "506"],
    "Public Servant Obstruction": ["186", "353"],
    "Rioting": ["147", "148", "149"],
    "Human Trafficking": ["363", "364"],
    "Drug Offence": ["20", "21", "22"],
    "Arms Offence": ["25", "27"],
    "SC/ST Atrocities": ["SC/ST Act"],
    "Acid Attack": ["326A", "326B"],
    "Attempt to Murder": ["307", "506"],
    "Hit and Run": ["279", "304A", "337", "338"],
}

KEYWORDS = {
    "Stalking": ["stalk", "stalking", "follow", "following", "keeps following", "unwanted message", "waits near", "blocked my way", "outside my house", "outside college", "keeps calling"],
    "Cyber Financial Fraud": ["upi", "otp", "phishing", "bank account", "credit card", "debit card", "online payment", "wallet", "qr code", "transaction id", "fake bank", "payment link", "money transferred", "account debited"],
    "Cyber Harassment": ["morphed photo", "private photo", "fake profile", "online abuse", "obscene", "leaked", "posted online", "instagram", "facebook", "whatsapp group", "threatened to post", "revenge porn"],
    "Cybercrime": ["online", "photo", "edited", "account", "password", "internet", "hacked", "email hacked", "social media", "login", "device hacked"],
    "Extortion": ["blackmail", "extortion", "threatened to share", "money", "pay", "demanded money", "pay or", "ransom", "threatened unless"],
    "Domestic Violence": ["husband", "in-law", "in-laws", "cruelty", "beaten", "domestic violence", "marital abuse", "wife", "marriage", "slapped by husband", "mother-in-law"],
    "Dowry Death": ["dowry death", "burns", "within seven years", "unnatural death", "bride died", "set on fire", "burned for dowry"],
    "Dowry Harassment": ["dowry", "in-law", "in-laws", "498a", "cruelty", "demanding car", "demanding money", "harassed for dowry"],
    "Rape": ["rape", "raped", "sexual assault", "forced intercourse", "forced himself", "without consent", "gang rape"],
    "POCSO Offence": [
        "child sexual", "minor girl", "minor boy", "minor", "pocso", "underage", "child abuse",
        "10-year-old", "ten-year-old", "daughter", "son", "child", "touched inappropriately",
        "inappropriate touch", "bad touch", "private parts", "neighbour touched",
    ],
    "Sexual Harassment": ["sexual harassment", "unwelcome touch", "sexual favour", "dirty comments", "eve teasing", "inappropriate comments", "touched me", "tried to touch", "workplace harassment"],
    "Voyeurism": ["voyeur", "recorded me", "private video", "bathroom camera", "changing room", "hidden camera"],
    "Theft": ["stolen", "stole", "theft", "snatched", "steal", "pickpocket", "mobile phone", "phone from my bag", "wallet missing", "bike stolen", "jewellery stolen"],
    "Robbery": ["robbed", "robbery", "weapon", "knife", "gun", "at gunpoint", "at knifepoint", "threatened and took", "forcibly took"],
    "Dacoity": ["dacoity", "gang robbery", "five people robbed", "group robbery"],
    "Cheating and Fraud": ["cheated", "fake investment", "forged", "breach of trust", "false promise", "fake job", "forged documents", "investment scheme"],
    "Fraud": ["fraud", "scammed", "scam", "fake loan", "fake agent", "processing fees", "disappeared", "took money"],
    "Kidnapping": ["kidnap", "kidnapped", "abduct", "abducted", "missing child", "taken by force", "forced into vehicle"],
    "Missing Person and Abduction Risk": ["missing", "not returned", "forced marriage", "trafficked", "taken away", "cannot contact", "phone switched off"],
    "Human Trafficking": ["trafficking", "sold", "forced labour", "sexual exploitation", "brothel"],
    "Murder": ["murder", "killed", "dead", "dead body", "homicide", "stabbed to death", "shot dead"],
    "Criminal Intimidation": ["threat", "threatened", "intimidate", "kill you", "harm my family", "death threat", "threatened to kill", "showed knife", "warned me"],
    "Assault on Woman": ["outrage modesty", "disrobe", "grabbed", "molested", "pulled clothes", "touched her", "grabbed her", "woman attacked"],
    "Assault": ["hit", "beat", "beaten", "attack", "attacked", "harm", "punched", "slapped", "kicked", "injured", "hurt me"],
    "Property Mischief": ["damaged", "damage", "broke my", "vandalized", "destroyed property", "burned my", "smashed", "broke window", "damaged car"],
    "Criminal Trespass": ["trespass", "entered my house", "entered my land", "unlawful entry", "broke into my house", "came into my property", "refuses to leave"],
    "Defamation and Insult": ["defamed", "false allegations", "insulted", "reputation", "posted lies", "false post", "abusive comments", "publicly insulted"],
    "Public Servant Obstruction": ["obstructed police", "attacked officer", "public servant", "stopped police", "blocked officer", "prevented officer", "government officer"],
    "Rioting": ["riot", "rioting", "mob", "unlawful assembly", "group violence", "crowd attacked", "many people attacked", "stone pelting"],
    "Drug Offence": ["drugs", "narcotics", "ganja", "heroin", "cocaine", "ndps", "charas", "brown sugar", "drug packets", "selling drugs"],
    "Arms Offence": ["illegal weapon", "pistol", "revolver", "arms act", "firearm", "gun", "country-made pistol", "illegal gun", "ammunition"],
    "SC/ST Atrocities": ["caste abuse", "dalit", "scheduled caste", "scheduled tribe", "atrocity", "caste slur", "called by caste", "sc/st"],
    "Acid Attack": ["acid attack", "threw acid", "acid threat", "acid on face", "burned with acid", "threatened acid"],
    "Attempt to Murder": ["attempt to murder", "tried to kill", "stabbed", "shot at", "life threatening attack"],
    "Hit and Run": ["hit and run", "rash driving", "road accident", "vehicle hit", "driver fled", "collision"],
}

SECTION_BY_CRIME.update({
    "Identity Theft": ["66C", "66D"],
    "Cyber Impersonation": ["66D", "420"],
    "Data Privacy Breach": ["66E", "72", "72A"],
    "Cyber Terrorism": ["66F"],
    "Criminal Breach of Trust": ["406", "409", "420"],
    "Forgery and Document Fraud": ["467", "468", "471", "420"],
    "Accident Injury": ["279", "337", "338"],
    "Negligent Death": ["304A", "279"],
    "House Trespass": ["448", "441"],
    "Unlawful Assembly": ["147", "149"],
})

KEYWORDS.update({
    "Identity Theft": ["identity theft", "used my aadhaar", "used my pan", "used my password", "used my login", "stole my identity", "fake kyc", "sim swap"],
    "Cyber Impersonation": ["impersonated me online", "fake account in my name", "pretending to be me", "cheating by personation", "fake profile using my name"],
    "Data Privacy Breach": ["leaked my data", "privacy breach", "shared my personal data", "confidential information", "private data disclosed", "data leaked"],
    "Cyber Terrorism": ["cyber terrorism", "critical infrastructure hacked", "restricted government system", "national security"],
    "Criminal Breach of Trust": ["entrusted", "breach of trust", "kept my money", "misappropriated", "agent did not return", "partner used funds"],
    "Forgery and Document Fraud": ["forged document", "fake signature", "fake stamp", "false certificate", "fake sale deed", "fabricated document", "forged papers"],
    "Accident Injury": ["rash driving injured", "accident injury", "vehicle hit and injured", "grievous injury accident", "hurt in accident"],
    "Negligent Death": ["death by negligence", "died in accident", "negligent driving death", "rash driving death", "medical negligence death"],
    "House Trespass": ["house trespass", "entered my home", "broke into my flat", "entered my room", "broke into my house"],
    "Unlawful Assembly": ["unlawful assembly", "group gathered to attack", "common object", "armed crowd", "mob gathered"],
})


def _rows(path: Path) -> List[dict]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8-sig", errors="replace", newline="") as handle:
        return list(csv.DictReader(handle))


STOPWORDS = {
    "about", "after", "also", "and", "any", "are", "bag", "but", "can", "crowded", "did",
    "evening", "from", "have", "her", "him", "his", "market", "nearby", "our", "shop",
    "someone", "that", "the", "their", "there", "this", "was", "were", "with", "yesterday",
}


def _tokens(text: str) -> set[str]:
    return {
        token
        for token in re.findall(r"[a-z0-9]+", text.lower())
        if len(token) > 2 and token not in STOPWORDS
    }


def _section_numbers(text: str) -> set[str]:
    sections = {
        match.upper()
        for match in re.findall(r"(?:section\s*)?([0-9]{1,3}[A-Z]?)\b", text or "", flags=re.I)
    }
    upper = (text or "").upper()
    if "SC/ST" in upper or "ATROCITIES" in upper:
        sections.add("SC/ST ACT")
    if "ARMS ACT" in upper:
        sections.add("ARMS ACT")
    if "NDPS" in upper:
        sections.add("NDPS")
    return sections


def _keyword_score(text: str, words: List[str]) -> int:
    tokens = _tokens(text)
    lowered = text.lower()
    score = 0
    for word in words:
        term = word.lower()
        if " " in term:
            score += 2 if term in lowered else 0
        elif term in tokens:
            score += 1
    return score


def _contains_child_sexual_pattern(text: str) -> bool:
    lowered = text.lower()
    child_terms = [
        "child", "daughter", "son", "minor", "schoolgirl", "school boy",
        "underage", "10-year-old", "ten-year-old", "year old", "years old",
    ]
    sexual_touch_terms = [
        "touched inappropriately", "inappropriate touch", "bad touch", "private part",
        "molested", "sexual", "fondled", "kissed", "forced touch",
    ]
    age_pattern = re.search(r"\b(?:[0-9]|1[0-7])\s*[- ]?\s*year\s*[- ]?\s*old\b", lowered)
    return (age_pattern or any(term in lowered for term in child_terms)) and any(term in lowered for term in sexual_touch_terms)


def _priority_crime(text: str) -> tuple[str, float] | None:
    lowered = text.lower()
    if any(term in text for term in ["पति", "ससुराल", "दहेज", "घरेलू हिंसा"]) and any(term in text for term in ["मारा", "पीटा", "धमकी", "प्रताड़ित"]):
        return "Domestic Violence", 0.9
    if any(term in text for term in ["बच्ची", "बच्चा", "नाबालिग", "बेटी", "बेटा"]) and any(term in text for term in ["गलत तरीके से छुआ", "छेड़ा", "यौन", "प्राइवेट पार्ट"]):
        return "POCSO Offence", 0.94
    if any(term in text for term in ["ओटीपी", "यूपीआई", "बैंक", "पैसे कट", "फर्जी लिंक"]):
        return "Cyber Financial Fraud", 0.9
    if any(term in text for term in ["पीछा", "बार-बार कॉल", "धमकी"]):
        return "Criminal Intimidation", 0.84
    checks = [
        ("Cyber Terrorism", 0.93, lambda: any(term in lowered for term in ["cyber terrorism", "critical infrastructure", "restricted government system", "national security"])),
        ("Identity Theft", 0.9, lambda: any(term in lowered for term in ["identity theft", "used my aadhaar", "used my pan", "sim swap", "used my password", "stole my identity"])),
        ("Cyber Impersonation", 0.88, lambda: any(term in lowered for term in ["impersonated me", "fake account in my name", "pretending to be me", "fake profile using my name"])),
        ("Data Privacy Breach", 0.87, lambda: any(term in lowered for term in ["leaked my data", "privacy breach", "confidential information", "private data disclosed", "data leaked"])),
        ("Forgery and Document Fraud", 0.87, lambda: any(term in lowered for term in ["forged document", "fake signature", "fake stamp", "false certificate", "fake sale deed", "fabricated document"])),
        ("Criminal Breach of Trust", 0.86, lambda: any(term in lowered for term in ["breach of trust", "entrusted", "misappropriated", "agent did not return", "partner used funds"])),
        ("Negligent Death", 0.88, lambda: any(term in lowered for term in ["death by negligence", "died in accident", "negligent driving death", "rash driving death", "medical negligence death"])),
        ("Accident Injury", 0.85, lambda: any(term in lowered for term in ["accident injury", "hurt in accident", "vehicle hit and injured", "grievous injury accident"])),
        ("House Trespass", 0.86, lambda: any(term in lowered for term in ["house trespass", "entered my home", "broke into my flat", "entered my room"])),
        ("Unlawful Assembly", 0.85, lambda: any(term in lowered for term in ["unlawful assembly", "common object", "armed crowd", "mob gathered"])),
        ("Human Trafficking", 0.94, lambda: any(term in lowered for term in ["trafficking", "sold", "forced labour", "sexual exploitation", "brothel"])),
        ("POCSO Offence", 0.96, lambda: _contains_child_sexual_pattern(lowered)),
        ("Acid Attack", 0.95, lambda: "acid" in lowered and any(term in lowered for term in ["attack", "threw", "throw", "burn", "face", "threat"])),
        ("Dowry Death", 0.94, lambda: "dowry" in lowered and any(term in lowered for term in ["death", "died", "burns", "burned", "suicide", "unnatural"])),
        ("Attempt to Murder", 0.93, lambda: any(term in lowered for term in ["attempt to murder", "tried to kill", "tried killing", "stabbed me", "shot at me", "life threatening attack"])),
        ("Murder", 0.93, lambda: any(term in lowered for term in ["murder", "killed", "dead body", "stabbed to death", "shot dead"])),
        ("Rape", 0.94, lambda: any(term in lowered for term in ["rape", "raped", "forced intercourse", "gang rape"]) or ("sexual assault" in lowered and not _contains_child_sexual_pattern(lowered))),
        ("Dacoity", 0.91, lambda: any(term in lowered for term in ["dacoity", "five people robbed", "five persons robbed", "gang robbery", "group robbery"]) or (re.search(r"\b(five|5|six|6|seven|7|eight|8|nine|9|ten|10)\b", lowered) and any(term in lowered for term in ["robbed", "robbery", "entered", "looted"]))),
        ("Extortion", 0.9, lambda: any(term in lowered for term in ["blackmail", "extortion", "pay or", "demanded money", "ransom"]) or ("private photo" in lowered and any(term in lowered for term in ["pay", "money", "share", "leak"]))),
        ("Robbery", 0.89, lambda: any(term in lowered for term in ["robbed", "robbery", "at gunpoint", "at knifepoint", "threatened and took", "forcibly took"])),
        ("Theft", 0.84, lambda: any(term in lowered for term in ["stolen", "stole", "theft", "pickpocket", "wallet missing", "bike stolen"])),
        ("Cyber Financial Fraud", 0.9, lambda: any(term in lowered for term in ["otp", "upi", "fake bank", "payment link", "qr code", "transaction id", "account debited", "money transferred"])),
        ("Cyber Harassment", 0.88, lambda: any(term in lowered for term in ["morphed photo", "private photo", "fake profile", "leaked", "posted online", "revenge porn", "obscene message"])),
        ("Hit and Run", 0.89, lambda: any(term in lowered for term in ["hit and run", "driver fled", "vehicle hit", "rash driving", "road accident", "accident spot"])),
        ("Voyeurism", 0.9, lambda: any(term in lowered for term in ["hidden camera", "bathroom camera", "changing room", "recorded me", "private video", "voyeur"])),
        ("Stalking", 0.88, lambda: any(term in lowered for term in ["stalking", "keeps following", "repeatedly follows", "waits outside", "outside my house", "outside college"])),
        ("Sexual Harassment", 0.88, lambda: any(term in lowered for term in ["sexual harassment", "unwelcome touch", "dirty comments", "sexual favour", "eve teasing"])),
        ("Assault on Woman", 0.88, lambda: any(term in lowered for term in ["outrage modesty", "disrobe", "molested", "grabbed her", "pulled her clothes"])),
        ("Domestic Violence", 0.88, lambda: any(term in lowered for term in ["domestic violence", "husband beat", "husband hit", "in-laws beat", "marital abuse"])),
        ("Dowry Harassment", 0.88, lambda: "dowry" in lowered or "498a" in lowered),
        ("Kidnapping", 0.89, lambda: any(term in lowered for term in ["kidnapped", "abducted", "taken by force", "forced into vehicle"])),
        ("Missing Person and Abduction Risk", 0.78, lambda: "missing" in lowered and any(term in lowered for term in ["not returned", "cannot contact", "phone switched off", "child", "daughter", "son"])),
        ("Criminal Intimidation", 0.84, lambda: any(term in lowered for term in ["threatened to kill", "death threat", "kill you", "harm my family", "showed knife"])),
        ("Criminal Trespass", 0.85, lambda: any(term in lowered for term in ["trespass", "entered my house", "entered my land", "broke into my house", "unlawful entry", "refuses to leave"])),
        ("Rioting", 0.87, lambda: any(term in lowered for term in ["riot", "rioting", "mob", "unlawful assembly", "crowd attacked", "stone pelting"])),
        ("Public Servant Obstruction", 0.9, lambda: any(term in lowered for term in ["obstructed police", "attacked officer", "attacked a police officer", "police officer", "stopped police", "blocked officer", "public servant", "government officer"]) and any(term in lowered for term in ["duty", "doing duty", "obstruct", "stopped", "blocked", "attacked"])),
        ("SC/ST Atrocities", 0.88, lambda: any(term in lowered for term in ["caste slur", "caste abuse", "dalit", "scheduled caste", "scheduled tribe", "sc/st", "atrocity"])),
        ("Drug Offence", 0.86, lambda: any(term in lowered for term in ["ganja", "heroin", "cocaine", "charas", "ndps", "selling drugs", "drug packets"])),
        ("Arms Offence", 0.86, lambda: any(term in lowered for term in ["illegal weapon", "illegal gun", "country-made pistol", "firearm", "arms act", "ammunition"])),
        ("Property Mischief", 0.82, lambda: any(term in lowered for term in ["vandalized", "destroyed property", "damaged car", "broke window", "smashed"])),
        ("Fraud", 0.84, lambda: any(term in lowered for term in ["scammed", "scam", "fake loan agent", "fake agent", "processing fees", "disappeared"])),
        ("Cheating and Fraud", 0.82, lambda: any(term in lowered for term in ["cheated", "fake investment", "fake job", "false promise", "breach of trust", "forged"])),
        ("Defamation and Insult", 0.8, lambda: any(term in lowered for term in ["defamed", "false allegations", "posted lies", "false post", "reputation", "publicly insulted"])),
        ("Assault", 0.78, lambda: any(term in lowered for term in ["hit me", "beat me", "attacked me", "punched", "slapped", "kicked", "injured me"])),
    ]
    for crime, confidence, matches in checks:
        if matches():
            return crime, confidence
    return None


def _to_int(value) -> int:
    try:
        return int(float(str(value or "").replace(",", "").strip() or 0))
    except ValueError:
        return 0


def _is_demo_case(row: dict) -> bool:
    return (
        str(row.get("case_id", "")).startswith("demo-coverage-")
        or "demo coverage" in str(row.get("source_query", "")).lower()
        or str(row.get("court", "")).lower().startswith("demo ")
    )


def _is_aws_case(row: dict) -> bool:
    return (
        str(row.get("case_id", "")).startswith("aws-")
        or "aws open data" in str(row.get("source_query", "")).lower()
        or "amazonaws.com" in str(row.get("source_url", "")).lower()
    )


def _row_source_rank(row: dict) -> int:
    if _is_aws_case(row):
        return 5
    source_query = str(row.get("source_query", "")).lower()
    if "curated genuine" in source_query or "curated source-linked" in source_query:
        return 4
    if str(row.get("case_id", "")).startswith("public-bail-"):
        return 3
    if _is_demo_case(row):
        return 0
    return 2


class LocalAnalysisEngine:
    def __init__(self):
        self.ipc_rows = _rows(Path(settings.ipc_data_path))
        self.case_rows = []
        for path in sorted(Path(settings.cases_data_path).parent.glob("*.csv")):
            self.case_rows.extend(_rows(path))
        self.ncrb_rows = _rows(Path(settings.ncrb_data_path) / "normalized_ncrb.csv")

    def _classify(self, text: str) -> tuple[str, float]:
        priority = _priority_crime(text)
        if priority:
            return priority
        scored = []
        for crime, words in KEYWORDS.items():
            scored.append((crime, _keyword_score(text, words)))
        crime, score = max(scored, key=lambda item: item[1])
        if score == 0:
            return "Unknown", 0.42
        return crime, min(0.94, 0.56 + score * 0.1)

    def _sections(self, crime_type: str, text: str) -> List[dict]:
        wanted = SECTION_BY_CRIME.get(crime_type, [])
        if crime_type == "Stalking" and "photo" in text.lower():
            wanted = ["354D", "506", "509", "66E", "67"]
        lookup = {row["section_number"]: row for row in self.ipc_rows}
        return [lookup[section] for section in wanted if section in lookup]

    def _similar_cases(self, text: str, crime_type: str, limit: int = 15) -> List[CaseResult]:
        query = _tokens(text)
        wanted_sections = {section.upper() for section in SECTION_BY_CRIME.get(crime_type, [])}
        exact_real_scored = []
        section_real_scored = []
        related_real_scored = []
        demo_scored = []
        for row in self.case_rows:
            haystack = " ".join([row.get("case_name", ""), row.get("summary", ""), row.get("significance", "")])
            overlap = len(query & _tokens(haystack))
            exact_crime = row.get("crime_type", "").lower() == crime_type.lower()
            row_sections = _section_numbers(row.get("ipc_sections", ""))
            section_match = bool(wanted_sections & row_sections)
            if exact_crime:
                overlap += 3
            elif section_match:
                overlap += 2
            source_query = str(row.get("source_query", "")).lower()
            if _is_aws_case(row):
                overlap += 10
            elif "curated genuine" in source_query or "curated source-linked" in source_query:
                overlap += 8
            elif str(row.get("case_id", "")).startswith("public-bail-"):
                overlap += 2
            if overlap:
                if _is_demo_case(row):
                    if exact_crime:
                        demo_scored.append((overlap, row))
                elif exact_crime:
                    exact_real_scored.append((overlap, row))
                elif section_match:
                    section_real_scored.append((overlap, row))
                else:
                    related_real_scored.append((overlap, row))
        scored = sorted(exact_real_scored, key=lambda item: (item[0], _row_source_rank(item[1]), _to_int(item[1].get("year"))), reverse=True)[:limit]
        if len(scored) < limit:
            seen_ids = {row.get("case_id", "") for _, row in scored}
            seen_names = {row.get("case_name", "").strip().lower() for _, row in scored}
            for item in sorted(section_real_scored, key=lambda item: (item[0], _row_source_rank(item[1]), _to_int(item[1].get("year"))), reverse=True):
                name = item[1].get("case_name", "").strip().lower()
                if item[1].get("case_id", "") in seen_ids or name in seen_names:
                    continue
                scored.append(item)
                seen_names.add(name)
                if len(scored) >= limit:
                    break
        if len(scored) < limit:
            seen_ids = {row.get("case_id", "") for _, row in scored}
            seen_names = {row.get("case_name", "").strip().lower() for _, row in scored}
            for item in sorted(related_real_scored, key=lambda item: (item[0], _row_source_rank(item[1]), _to_int(item[1].get("year"))), reverse=True):
                name = item[1].get("case_name", "").strip().lower()
                if item[1].get("case_id", "") in seen_ids or name in seen_names:
                    continue
                scored.append(item)
                seen_names.add(name)
                if len(scored) >= limit:
                    break
        if len(scored) < min(5, limit):
            seen_states = {row.get("state", "") for _, row in scored}
            for score, row in sorted(demo_scored, key=lambda item: item[0], reverse=True):
                if row.get("state", "") in seen_states and len(scored) >= 1:
                    continue
                scored.append((score, row))
                seen_states.add(row.get("state", ""))
                if len(scored) >= min(5, limit):
                    break
        if not scored:
            scored = [(1, row) for row in self.case_rows[:limit] if not _is_demo_case(row)]
        if not scored:
            return []
        total = max(score for score, _ in scored) or 1
        results = []
        seen_names = set()
        for score, row in sorted(scored, key=lambda item: (item[0], _row_source_rank(item[1]), _to_int(item[1].get("year"))), reverse=True):
            name_key = row.get("case_name", "").strip().lower()
            if name_key in seen_names:
                continue
            seen_names.add(name_key)
            results.append(CaseResult(
                case_id=row.get("case_id", ""),
                case_name=row.get("case_name", ""),
                year=_to_int(row.get("year")),
                court=row.get("court", ""),
                state=row.get("state", ""),
                crime_type=row.get("crime_type", ""),
                ipc_sections=[item.strip() for item in row.get("ipc_sections", "").split(";") if item.strip()],
                summary=row.get("summary", ""),
                outcome=row.get("outcome", ""),
                significance=row.get("significance", ""),
                similarity=min(1.0, score / total),
                source_url=row.get("source_url") or None,
            ))
            if len(results) >= limit:
                break
        return results

    def _stats(self, crime_type: str) -> CrimeStatistics:
        rows = [row for row in self.ncrb_rows if crime_type.lower() in row.get("crime_type", "").lower()]
        if not rows and crime_type == "Stalking":
            rows = [row for row in self.ncrb_rows if "stalking" in row.get("crime_type", "").lower() or "women" in row.get("crime_type", "").lower()]
        if not rows:
            rows = self.ncrb_rows
        registered = sum(_to_int(row.get("cases_registered")) for row in rows)
        chargesheeted = sum(_to_int(row.get("cases_chargesheeted")) for row in rows)
        convicted = sum(_to_int(row.get("cases_convicted")) for row in rows)
        by_year: Dict[int, int] = {}
        by_state: Dict[str, int] = {}
        for row in rows:
            year = _to_int(row.get("year"))
            state = row.get("state") or "Unknown"
            by_year[year] = by_year.get(year, 0) + _to_int(row.get("cases_registered"))
            by_state[state] = by_state.get(state, 0) + _to_int(row.get("cases_registered"))
        return CrimeStatistics(
            total_cases_registered=registered,
            total_cases_chargesheeted=chargesheeted,
            total_cases_convicted=convicted,
            conviction_rate=round((convicted / chargesheeted) * 100, 2) if chargesheeted else 0.0,
            yearwise=[{"year": year, "cases_registered": cases} for year, cases in sorted(by_year.items())],
            top_states=[{"state": state, "cases_registered": cases} for state, cases in sorted(by_state.items(), key=lambda item: item[1], reverse=True)[:5]],
        )

    def _severity(self, crime_type: str) -> str:
        if crime_type in {"Murder", "Rape", "Kidnapping", "POCSO Offence", "Dowry Death", "Dacoity", "Acid Attack"}:
            return "heinous"
        if crime_type in {
            "Stalking", "Cybercrime", "Cyber Financial Fraud", "Cyber Harassment", "Extortion",
            "Domestic Violence", "Robbery", "Sexual Harassment", "Voyeurism", "Human Trafficking",
            "Assault on Woman", "Rioting", "Drug Offence", "Arms Offence", "SC/ST Atrocities",
            "Missing Person and Abduction Risk",
        }:
            return "serious"
        return "moderate"

    def analyze(self, request: AnalyzeRequest, session_id: str | None = None) -> AnalyzeResponse:
        translator = None
        target_language = "en"
        analysis_text = request.description
        try:
            from translation_engine import TranslationEngine
            translator = TranslationEngine()
            target_language = translator.response_language(request.description, request.language)
            source_language = translator.detect_language(request.description)
            if source_language != "en":
                analysis_text = translator.translate_to_english(request.description, source_language)
        except Exception:
            pass
        selected_crime = (request.crime_type or "").strip()
        if selected_crime and selected_crime in SECTION_BY_CRIME:
            crime_type, confidence = selected_crime, 0.9
        elif _priority_crime(request.description):
            crime_type, confidence = _priority_crime(request.description)
        else:
            crime_type, confidence = self._classify(analysis_text)
        sections = self._sections(crime_type, analysis_text)
        is_crime = crime_type != "Unknown"
        legal_analysis = (
            f"The described facts may disclose {crime_type.lower()} related offences under Indian law. "
            "This local analysis is based only on the project CSV datasets and should be verified with police or a qualified advocate."
            if is_crime else
            "The description does not strongly match the local crime patterns available in the project datasets. Preserve evidence and consult police or a qualified advocate if there is any threat or harm."
        )
        from advice_engine import AdviceEngine
        advice = AdviceEngine().for_case(crime_type, analysis_text)
        response = AnalyzeResponse(
            is_crime=is_crime,
            crime_type=crime_type,
            ipc_sections=[row["section_number"] for row in sections],
            ipc_descriptions=[row["title"] for row in sections],
            severity=self._severity(crime_type),
            confidence=confidence,
            legal_analysis=legal_analysis,
            similar_cases=self._similar_cases(analysis_text, crime_type),
            statistics=self._stats(crime_type),
            dos=list(advice["dos"]),
            donts=list(advice["donts"]),
            time_sensitive_actions=list(advice["time_sensitive_actions"]),
            evidence_to_preserve=list(advice["evidence_to_preserve"]),
            applicable_rights=list(advice["applicable_rights"]),
            expected_process=str(advice["expected_process"]),
            typical_punishment=str(advice["typical_punishment"]),
            bail_information=str(advice["bail_information"]),
            emergency_contacts=EmergencyContacts(),
            session_id=session_id or str(uuid4()),
            analysis_id=str(uuid4()),
            pdf_url=f"/api/generate-pdf?session_id={session_id or ''}",
        )
        if target_language != "en":
            try:
                response = translator.translate_response(response, target_language)
            except Exception:
                pass
        return response
