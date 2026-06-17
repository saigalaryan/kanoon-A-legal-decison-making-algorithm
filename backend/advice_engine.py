from __future__ import annotations

from typing import Dict, List


class AdviceEngine:
    DEFAULT_DOS = [
        "Call 112 immediately if there is any present danger.",
        "File a First Information Report at the nearest police station for cognizable offences.",
        "Preserve original messages, call logs, photographs, videos, documents, and transaction records.",
        "Write down a chronological incident note while memory is fresh.",
        "Ask for a free copy of the FIR after registration.",
        "Seek medical examination promptly where physical or sexual violence is involved.",
        "Contact a qualified advocate or legal aid authority for case-specific advice.",
    ]
    DEFAULT_DONTS = [
        "Do not delete digital evidence or reset devices.",
        "Do not confront the accused alone.",
        "Do not circulate sensitive images or private details publicly.",
        "Do not sign blank papers or compromise documents under pressure.",
        "Do not delay emergency medical care or police intimation.",
    ]

    CRIME_GUIDANCE = {
        "POCSO Offence": {
            "dos": [
                "Take the child to a safe adult and keep the accused away immediately.",
                "Call 112 if the accused is nearby or there is any immediate danger.",
                "Contact Childline 1098 or the nearest police station and clearly state that the survivor is a minor.",
                "Ask for the complaint to be handled by a child-friendly officer and for the child's statement to be recorded safely.",
                "Preserve the child's clothes, messages, location details, CCTV points, and names of anyone the child first told.",
                "Seek medical care promptly without washing or changing evidence unless urgent health needs require it.",
                "Request privacy for the child's identity and avoid sharing the incident publicly.",
            ],
            "donts": [
                "Do not confront the accused or allow family pressure meetings with the accused.",
                "Do not repeatedly question the child in detail; note the child's own words once and let trained officials record the statement.",
                "Do not bathe, wash clothes, delete messages, or clean the scene before medical or police guidance if recent contact occurred.",
                "Do not disclose the child's name, photo, school, or address publicly.",
                "Do not delay reporting because the accused is a neighbour, relative, teacher, or known person.",
            ],
            "time_sensitive_actions": ["Move the child to safety now.", "Call 112 or 1098 if danger continues.", "Preserve clothes, devices, CCTV locations, and first-disclosure details.", "Seek urgent medical and police assistance."],
            "evidence_to_preserve": ["Child's first words and date/time of disclosure", "Clothes and physical evidence", "CCTV locations", "Messages or calls from accused", "Witness or trusted adult names", "Medical records"],
            "applicable_rights": ["Child-friendly reporting and statement process", "Protection of the child's identity", "Medical assistance and support person access", "Right to free FIR copy", "Right to legal aid and victim compensation where applicable"],
        },
        "Cyber Financial Fraud": {
            "dos": [
                "Call 1930 immediately and report the transaction on cybercrime.gov.in to attempt account freeze.",
                "Note bank name, UPI ID, transaction ID, amount, date, time, beneficiary details, and complaint number.",
                "Inform your bank's fraud desk in writing and request chargeback or lien/freeze action.",
                "Preserve SMS alerts, emails, payment app screenshots, URLs, QR codes, and call recordings if available.",
                "File a cybercrime complaint and take the acknowledgement number to the local police station if required.",
                "Change passwords and revoke suspicious app permissions from the affected device.",
                "Keep the SIM active and device available for investigation.",
            ],
            "donts": [
                "Do not share more OTPs, PINs, passwords, screen-sharing access, or remote-control app access.",
                "Do not uninstall payment apps or delete chats before saving evidence.",
                "Do not pay recovery agents or strangers promising to return the money.",
                "Do not reset the phone until police or cyber cell has noted evidence.",
                "Do not ignore small test debits; report every suspicious transaction.",
            ],
            "time_sensitive_actions": ["Call 1930 now.", "Report on cybercrime.gov.in.", "Contact bank fraud desk and request freeze/chargeback.", "Save transaction proof and URLs."],
            "evidence_to_preserve": ["Transaction IDs", "UPI/payment screenshots", "Bank SMS and emails", "Fraud URLs or QR codes", "Caller numbers", "Device and app details"],
            "applicable_rights": ["Right to cybercrime complaint acknowledgement", "Right to approach local police/cyber cell", "Right to bank grievance escalation", "Right to preserve digital evidence without self-incrimination"],
        },
        "Cyber Harassment": {
            "dos": [
                "Save profile URLs, post links, screenshots with date/time, usernames, and platform IDs.",
                "Report the content inside the platform and keep the report acknowledgement.",
                "If private images, threats, or sexual content are involved, approach the cyber cell or police urgently.",
                "Ask trusted contacts not to engage with the harasser and to preserve any messages they received.",
                "Change passwords, enable two-factor authentication, and review account recovery options.",
                "If images are intimate or morphed, request urgent takedown and include links in the police complaint.",
                "Keep the affected account active until evidence is exported or recorded.",
            ],
            "donts": [
                "Do not delete the account before saving URLs, screenshots, and platform IDs.",
                "Do not reply angrily or threaten back; it can complicate evidence.",
                "Do not forward private or morphed images to groups while seeking help.",
                "Do not pay blackmail demands.",
                "Do not assume anonymous accounts cannot be traced.",
            ],
            "time_sensitive_actions": ["Capture URLs and screenshots now.", "Report/takedown on platform.", "Change passwords and enable 2FA.", "Approach cyber cell if threats or sexual content exist."],
            "evidence_to_preserve": ["Profile URLs", "Post links", "Screenshots with timestamps", "Usernames and IDs", "Threat messages", "Platform report acknowledgement"],
            "applicable_rights": ["Right to file cybercrime complaint", "Right to privacy and dignity", "Right to request takedown of unlawful intimate content", "Right to police protection if threats continue"],
        },
        "Stalking": {
            "dos": [
                "Move to a populated safe place and inform a trusted person of your location.",
                "Save call logs, messages, social media contact attempts, photos, and CCTV locations showing repeated following.",
                "Keep a stalking diary with dates, times, routes, witnesses, vehicle numbers, and exact words used.",
                "Tell police clearly that the behaviour is repeated and unwanted after refusal or blocking.",
                "Ask nearby college, workplace, society, or shop security to preserve CCTV footage quickly.",
                "Use emergency numbers if the stalker is waiting near home, college, or work.",
                "Consider changing travel routine only after informing trusted people and preserving evidence.",
            ],
            "donts": [
                "Do not meet the stalker alone to settle the issue.",
                "Do not delete blocked-call logs or message threads.",
                "Do not post your live location publicly.",
                "Do not ignore escalation from messages to physical following.",
                "Do not let others pressure you into informal compromise if you feel unsafe.",
            ],
            "time_sensitive_actions": ["Get to a safe place.", "Preserve CCTV within 24-72 hours.", "Save repeated contact proof.", "Report if the accused is nearby."],
            "evidence_to_preserve": ["Call logs", "Messages", "CCTV locations", "Witness names", "Vehicle numbers", "Stalking diary"],
            "applicable_rights": ["Right to police protection from repeated unwanted contact", "Right to file FIR where cognizable offences are disclosed", "Right to privacy and dignity", "Right to free FIR copy"],
        },
        "Theft": {
            "dos": [
                "List each stolen item with serial number, IMEI, bill, photo, or identifying mark.",
                "If a phone is stolen, block SIM/UPI access and note the IMEI before blocking the device.",
                "Ask nearby shops, housing society, metro/bus staff, or parking operators to preserve CCTV footage.",
                "File an FIR or e-FIR where available and take the acknowledgement or FIR copy.",
                "Share vehicle number, suspect description, route, and exact time window with police.",
                "Tell banks/payment apps immediately if wallet, cards, or phone banking access was taken.",
                "Keep purchase invoices, insurance papers, and tracking screenshots ready.",
            ],
            "donts": [
                "Do not chase or physically confront a suspected thief alone.",
                "Do not delay blocking cards, UPI, SIM, or device access.",
                "Do not erase phone tracking data or remove the device from your account before noting details.",
                "Do not repair or alter damaged locks/vehicles before photographs if burglary is involved.",
                "Do not buy back your own property from unknown persons without informing police.",
            ],
            "time_sensitive_actions": ["Block SIM/cards/UPI access.", "Preserve CCTV before overwrite.", "Note IMEI/serial numbers.", "File FIR/e-FIR promptly."],
            "evidence_to_preserve": ["Bills and serial numbers", "IMEI", "CCTV locations", "Tracking screenshots", "Witness names", "Photos of broken locks or damage"],
            "applicable_rights": ["Right to file FIR/e-FIR where available", "Right to free FIR copy", "Right to claim recovered property through lawful process", "Right to acknowledgement of complaint"],
        },
        "Sexual Harassment": {
            "dos": [
                "Save messages, emails, call logs, CCTV locations, witness names, and exact words used.",
                "If this happened at work, report to the Internal Committee and keep a written copy.",
                "If there was physical contact, threat, stalking, or public harassment, approach police urgently.",
                "Write a date-wise note of each incident, including location, people present, and your response.",
                "Ask the workplace, college, mall, or transport authority to preserve CCTV footage.",
                "Seek support from a trusted person before any meeting with the accused or employer.",
                "Use 112 if the accused is following, threatening, or waiting nearby.",
            ],
            "donts": [
                "Do not meet the accused alone to discuss or settle the complaint.",
                "Do not delete uncomfortable messages even if you feel embarrassed.",
                "Do not sign apology, resignation, or compromise papers under pressure.",
                "Do not let delay stop you from preserving evidence and seeking advice.",
                "Do not share private evidence publicly; give it to police, committee, or advocate.",
            ],
            "time_sensitive_actions": ["Move away from the accused.", "Save messages and CCTV locations.", "Inform workplace/college authority if relevant.", "Call 112 if danger continues."],
            "evidence_to_preserve": ["Messages/emails", "CCTV locations", "Witness names", "Incident diary", "Workplace complaint copy", "Call logs"],
            "applicable_rights": ["Right to dignity and safe workplace", "Right to file police complaint for criminal conduct", "Right to Internal Committee process where POSH applies", "Right to privacy during complaint handling"],
        },
        "Rape": {
            "dos": [
                "Move to safety and call 112 if there is any immediate risk.",
                "Seek urgent medical care at the nearest hospital and say it is a sexual assault case.",
                "Preserve clothes, bedding, messages, location data, and details of first disclosure.",
                "Ask for the statement to be recorded by a woman police officer where possible.",
                "Request privacy and survivor-sensitive handling during medical and police process.",
                "Take a trusted support person if you want, unless urgent care would be delayed.",
                "Ask for information about compensation, counselling, and legal aid.",
            ],
            "donts": [
                "Do not bathe, wash clothes, or clean the scene if recent assault occurred and it is medically safe to wait.",
                "Do not delay medical care because evidence is imperfect.",
                "Do not confront the accused alone.",
                "Do not share survivor identity or details publicly.",
                "Do not sign any settlement or compromise document under pressure.",
            ],
            "time_sensitive_actions": ["Reach safety.", "Call 112 if unsafe.", "Get medical care urgently.", "Preserve clothes, scene, messages, and location evidence."],
            "evidence_to_preserve": ["Clothes", "Medical records", "Messages/calls", "Location data", "Witnesses", "First disclosure details"],
            "applicable_rights": ["Right to free medical treatment", "Right to privacy during investigation", "Right to woman officer statement where applicable", "Right to legal aid and compensation"],
        },
        "Domestic Violence": {
            "dos": [
                "Move yourself and children to a safe room, neighbour, shelter, or trusted person's home if violence may continue.",
                "Call 112 if the abuser is present or threatening.",
                "Photograph injuries and damaged property with dates, and seek medical records.",
                "Save threatening messages, call recordings where legally available, and witness names.",
                "Contact the Protection Officer, women helpline 1091, or police for protection and residence-related relief.",
                "Keep copies of IDs, bank papers, medical papers, and children's documents somewhere safe.",
                "Prepare an emergency contact plan with a trusted person.",
            ],
            "donts": [
                "Do not remain alone with the abuser during escalation.",
                "Do not hide serious injuries or delay treatment.",
                "Do not sign compromise papers under family pressure.",
                "Do not leave essential documents only in the shared home if you fear being locked out.",
                "Do not delete abusive messages after reconciliation attempts.",
            ],
            "time_sensitive_actions": ["Reach a safe place.", "Call 112/1091 if danger continues.", "Document injuries and medical treatment.", "Secure IDs and essential documents."],
            "evidence_to_preserve": ["Injury photos", "Medical records", "Threat messages", "Witness names", "Damaged property photos", "Past complaint records"],
            "applicable_rights": ["Right to protection order", "Right to residence-related relief", "Right to medical aid and shelter", "Right to file FIR for cruelty/assault where applicable"],
        },
        "Hit and Run": {
            "dos": [
                "Call 112/108 immediately and prioritize ambulance and first aid.",
                "Note vehicle number, colour, model, direction of escape, and driver description.",
                "Ask nearby shops, traffic cameras, dashcams, and bystanders to preserve footage.",
                "Do not move the injured person unnecessarily unless needed for safety.",
                "Collect hospital records, MLC details, bills, and police diary/FIR details.",
                "Report the exact accident location with landmarks and time.",
                "Keep damaged vehicle/clothes/helmet/phone data available for inspection.",
            ],
            "donts": [
                "Do not chase the fleeing vehicle if it risks another accident.",
                "Do not wash or repair damaged vehicle/evidence before photos and police record.",
                "Do not rely only on memory; write vehicle details immediately.",
                "Do not delay treatment for paperwork.",
                "Do not accept cash settlement before understanding injury and legal consequences.",
            ],
            "time_sensitive_actions": ["Call ambulance/emergency.", "Preserve vehicle and CCTV evidence.", "Write vehicle details immediately.", "Get MLC/hospital records."],
            "evidence_to_preserve": ["Vehicle number", "CCTV/dashcam locations", "Hospital records", "Photos of scene and damage", "Witness contacts", "GPS/location details"],
            "applicable_rights": ["Right to emergency medical care", "Right to file accident FIR/complaint", "Right to claim compensation under applicable motor accident process", "Right to witness protection from harassment"],
        },
        "Extortion": {
            "dos": [
                "Save every demand message, caller number, payment instruction, threat, and deadline exactly as received.",
                "Do not negotiate alone; inform a trusted person and approach police if threats continue.",
                "Preserve bank/UPI details, wallet addresses, QR codes, screenshots, and call recordings if available.",
                "If private images or documents are being used, report both extortion and privacy/cyber elements clearly.",
                "Use 112 immediately if the accused is nearby or threatens physical harm.",
            ],
            "donts": [
                "Do not pay more money hoping the threats will stop.",
                "Do not delete embarrassing or sensitive messages before saving evidence.",
                "Do not meet the accused alone to settle the demand.",
                "Do not forward private images publicly while seeking help.",
                "Do not ignore repeated small payment demands; they establish a pattern.",
            ],
            "time_sensitive_actions": ["Preserve threats and payment demands.", "Call 112 if physical danger exists.", "Report to police/cyber cell quickly.", "Inform bank/payment app if money was transferred."],
            "evidence_to_preserve": ["Threat messages", "Payment demands", "UPI/bank/QR details", "Caller IDs", "Private-image URLs if any", "Witnesses who saw threats"],
            "applicable_rights": ["Right to police protection from threats", "Right to file FIR for extortion/intimidation", "Right to privacy for sensitive material", "Right to free FIR copy"],
        },
        "Criminal Trespass": {
            "dos": [
                "Move occupants to safety and call 112 if the person is still inside or threatening.",
                "Photograph broken locks, doors, boundary damage, footprints, and disturbed property before repair.",
                "Keep ownership/possession papers, rent agreement, utility bills, and previous complaints ready.",
                "Ask neighbours, society guards, shops, and street cameras to preserve CCTV footage.",
                "Give police exact entry time, route, names, witnesses, and whether weapons or threats were used.",
            ],
            "donts": [
                "Do not physically fight to remove trespassers without police help.",
                "Do not repair or clean entry points before taking photos and informing police.",
                "Do not sign possession/settlement papers under pressure.",
                "Do not rely only on verbal ownership claims; preserve documents.",
                "Do not block emergency exits while waiting for police.",
            ],
            "time_sensitive_actions": ["Reach safety.", "Call 112 if trespass continues.", "Photograph entry/damage.", "Preserve CCTV and ownership documents."],
            "evidence_to_preserve": ["Property documents", "Photos of entry/damage", "CCTV locations", "Witness names", "Prior notices/complaints", "Threat messages"],
            "applicable_rights": ["Right to police complaint/FIR where force, preparation for hurt, or house trespass is disclosed", "Right to protect possession through lawful process", "Right to free FIR copy"],
        },
        "Drug Offence": {
            "dos": [
                "Record seizure memo, arrest memo, place of recovery, witness names, and exact substance alleged.",
                "Ask for copies/acknowledgement of seizure and arrest documents through counsel or family.",
                "Preserve CCTV, location data, travel records, prescriptions, and messages relevant to possession or recovery.",
                "Contact a criminal defence advocate/legal aid immediately because NDPS offences can have strict bail rules.",
                "Note whether search, sampling, weighing, sealing, and independent witnesses were documented.",
            ],
            "donts": [
                "Do not sign blank seizure, confession, or disclosure papers.",
                "Do not touch or move alleged contraband after police involvement.",
                "Do not discuss facts on calls/messages without legal advice after arrest or notice.",
                "Do not ignore summons or notices from police/NCB.",
                "Do not destroy phone/location evidence that may show where you were.",
            ],
            "time_sensitive_actions": ["Contact advocate/legal aid.", "Preserve arrest/seizure documents.", "Preserve CCTV/location records.", "Avoid signing blank papers."],
            "evidence_to_preserve": ["Seizure memo", "Arrest memo", "Sampling/sealing details", "CCTV/location data", "Prescriptions if relevant", "Witness names"],
            "applicable_rights": ["Right to legal representation", "Right to be informed of grounds of arrest", "Right to challenge search/seizure procedure", "Right to medical examination where needed"],
        },
        "Arms Offence": {
            "dos": [
                "Call 112 immediately if a firearm or weapon is present.",
                "Move away from the weapon and keep others out of the area until police arrive.",
                "Preserve CCTV, photographs from a safe distance, vehicle numbers, and witness names.",
                "If you are accused, preserve licence papers, purchase/ownership records, and location history.",
                "Tell police whether the weapon was used for threat, firing, injury, or display.",
            ],
            "donts": [
                "Do not handle, hide, clean, or move a firearm or ammunition.",
                "Do not confront an armed person.",
                "Do not post weapon photos publicly during an active complaint.",
                "Do not carry a licensed weapon outside licence conditions.",
                "Do not sign seizure papers without reading weapon description and recovery location.",
            ],
            "time_sensitive_actions": ["Move to safety.", "Call 112.", "Preserve CCTV/witness details.", "Keep licence or seizure papers safe."],
            "evidence_to_preserve": ["Weapon licence papers", "Seizure memo", "CCTV footage", "Witness names", "Threat/firing videos", "Vehicle details"],
            "applicable_rights": ["Right to police protection from armed threats", "Right to legal representation if accused", "Right to receive arrest/seizure documentation", "Right to free FIR copy"],
        },
        "SC/ST Atrocities": {
            "dos": [
                "Write the exact caste words used, place, time, witnesses, and whether it happened in public view.",
                "Preserve videos, audio, messages, social media posts, injury photos, and witness contacts.",
                "Tell police clearly if the victim belongs to SC/ST and the abuse/violence was caste-linked.",
                "Ask for protection if threats continue and keep a copy/acknowledgement of the complaint.",
                "Contact legal aid, district SC/ST welfare office, or a trusted rights organization for support.",
            ],
            "donts": [
                "Do not dilute caste-abuse details out of fear or pressure.",
                "Do not delete abusive posts/messages or leave groups before preserving evidence.",
                "Do not meet accused persons alone for compromise if threats continue.",
                "Do not sign statements you cannot read or that omit caste-linked facts.",
                "Do not delay medical care if assault or injury occurred.",
            ],
            "time_sensitive_actions": ["Move to safety if threats continue.", "Preserve exact words and witnesses.", "Seek medical care if injured.", "File complaint mentioning caste-linked facts."],
            "evidence_to_preserve": ["Exact caste slurs", "Witness names", "Video/audio/posts", "Medical records", "Threat messages", "Prior complaint records"],
            "applicable_rights": ["Right to protection under SC/ST atrocity law where applicable", "Right to legal aid", "Right to victim support/compensation schemes where applicable", "Right to free FIR copy"],
        },
        "Rioting": {
            "dos": [
                "Move away from the crowd and call 112 if violence is active.",
                "Preserve videos, photos, vehicle numbers, slogans/threats, and exact location details from a safe distance.",
                "Note whether weapons, stones, fire, property damage, or injuries were involved.",
                "Collect witness contacts and CCTV locations from shops, societies, traffic cameras, or public buildings.",
                "Seek medical care and keep MLC/hospital records if anyone is injured.",
            ],
            "donts": [
                "Do not enter or re-enter the crowd to record evidence.",
                "Do not forward unverified inflammatory videos or messages.",
                "Do not touch weapons, stones, burnt items, or damaged property before police documentation.",
                "Do not confront suspected participants alone.",
                "Do not delete location, video, or message evidence.",
            ],
            "time_sensitive_actions": ["Move to safety.", "Call 112.", "Preserve videos/CCTV/witnesses.", "Get medical help for injuries."],
            "evidence_to_preserve": ["Videos/photos", "CCTV locations", "Vehicle numbers", "Witness contacts", "Medical records", "Property damage photos"],
            "applicable_rights": ["Right to emergency police protection", "Right to file complaint/FIR for violence or property damage", "Right to medical care", "Right to free FIR copy"],
        },
        "Public Servant Obstruction": {
            "dos": [
                "Record the officer/public servant name, department, place of duty, and exact obstruction or assault.",
                "Preserve official duty records, bodycam/CCTV footage, witness names, and injury documents if any.",
                "Report threats, force, or obstruction to the controlling police station/department promptly.",
                "If you are accused, preserve notices, duty orders, video context, and witness contacts before giving a statement.",
                "Seek legal advice before signing any statement if facts are disputed.",
            ],
            "donts": [
                "Do not obstruct, push, threaten, or surround officials performing lawful duty.",
                "Do not delete videos showing the full sequence.",
                "Do not sign blank or incomplete statements.",
                "Do not rely only on short clips if longer context is available.",
                "Do not ignore summons/notices from police or court.",
            ],
            "time_sensitive_actions": ["Preserve full video/CCTV context.", "Record duty details and witnesses.", "Seek medical proof if injured.", "Respond lawfully to notices."],
            "evidence_to_preserve": ["Duty order/notice", "Full video/CCTV", "Witness names", "Medical records", "Official complaint", "Location/time details"],
            "applicable_rights": ["Right to legal representation if accused", "Right to provide defence evidence", "Right to medical examination if injured", "Right to complaint acknowledgement"],
        },
        "Human Trafficking": {
            "dos": [
                "Call 112 immediately if the person is currently confined, transported, or under threat.",
                "Record last known location, vehicle details, phone numbers, handlers/recruiters, and destination if known.",
                "Preserve chats, travel tickets, payment records, job offers, ID copies, and witness contacts.",
                "Tell police clearly if force, fraud, coercion, sexual exploitation, forced labour, or child involvement is suspected.",
                "Contact child helpline 1098 if a minor is involved and avoid public disclosure of survivor identity.",
            ],
            "donts": [
                "Do not confront suspected traffickers alone.",
                "Do not post survivor identity, location, or photos publicly.",
                "Do not delete recruiter chats or travel/payment proof.",
                "Do not delay reporting because the person moved across districts or states.",
                "Do not send more money or documents to recruiters after suspicion arises.",
            ],
            "time_sensitive_actions": ["Call 112/1098 if urgent.", "Preserve recruiter/travel/payment evidence.", "Share last known location with police.", "Protect survivor identity."],
            "evidence_to_preserve": ["Recruiter messages", "Travel/vehicle details", "Payment records", "ID/job documents", "Witness contacts", "Last known location"],
            "applicable_rights": ["Right to rescue/protection support", "Right to legal aid", "Right to privacy and rehabilitation support", "Right to file FIR for trafficking/exploitation"],
        },
    }

    ALIASES = {
        "Cybercrime": "Cyber Harassment",
        "Identity Theft": "Cyber Financial Fraud",
        "Cyber Impersonation": "Cyber Financial Fraud",
        "Data Privacy Breach": "Cyber Harassment",
        "Cyber Terrorism": "Public Servant Obstruction",
        "Voyeurism": "Cyber Harassment",
        "Sexual Harassment": "Sexual Harassment",
        "Assault on Woman": "Rape",
        "Dowry Harassment": "Domestic Violence",
        "Dowry Death": "Domestic Violence",
        "Cyber Financial Fraud": "Cyber Financial Fraud",
        "Fraud": "Cyber Financial Fraud",
        "Cheating and Fraud": "Cyber Financial Fraud",
        "Criminal Breach of Trust": "Cyber Financial Fraud",
        "Forgery and Document Fraud": "Cyber Financial Fraud",
        "Theft": "Theft",
        "Robbery": "Theft",
        "Dacoity": "Theft",
        "Extortion": "Extortion",
        "Criminal Intimidation": "Stalking",
        "Kidnapping": "Stalking",
        "Missing Person and Abduction Risk": "Stalking",
        "Human Trafficking": "Human Trafficking",
        "Assault": "Domestic Violence",
        "Property Mischief": "Theft",
        "Criminal Trespass": "Criminal Trespass",
        "House Trespass": "Criminal Trespass",
        "Defamation and Insult": "Cyber Harassment",
        "Public Servant Obstruction": "Public Servant Obstruction",
        "Rioting": "Rioting",
        "Unlawful Assembly": "Rioting",
        "Drug Offence": "Drug Offence",
        "Arms Offence": "Arms Offence",
        "SC/ST Atrocities": "SC/ST Atrocities",
        "Acid Attack": "Rape",
        "Accident Injury": "Hit and Run",
        "Negligent Death": "Hit and Run",
        "Attempt to Murder": "Domestic Violence",
        "Murder": "Domestic Violence",
    }

    def for_case(self, crime_type: str, description: str = "") -> Dict[str, List[str] | str]:
        key = crime_type if crime_type in self.CRIME_GUIDANCE else self.ALIASES.get(crime_type, "")
        guidance = self.CRIME_GUIDANCE.get(key)
        if not guidance:
            return self.fallback(crime_type)

        result = {name: list(value) for name, value in guidance.items()}
        lowered = (description or "").lower()
        if any(term in lowered for term in ["neighbour", "neighbor", "cctv", "society", "apartment"]):
            result["dos"].append("Ask nearby society, shop, building, or street-camera owners to preserve CCTV before it is overwritten.")
            result["evidence_to_preserve"].append("Neighbour/building CCTV owner names and camera locations")
        if any(term in lowered for term in ["whatsapp", "instagram", "facebook", "email", "url", "online", "profile"]):
            result["dos"].append("Export or screenshot digital evidence with visible profile URL, phone number, date, and time.")
            result["donts"].append("Do not block or delete the account before saving identifiers and URLs.")
        if any(term in lowered for term in ["knife", "gun", "weapon", "acid", "kill", "threat"]):
            result["dos"].insert(0, "Treat this as immediate safety risk; call 112 and avoid being alone near the accused.")
            result["donts"].insert(0, "Do not go to the accused's home or meeting place without police or trusted support.")
        return {
            **self.fallback(crime_type),
            **result,
            "expected_process": "Police record the complaint, register FIR where the facts disclose a cognizable offence, collect medical/digital/CCTV/witness evidence, question the accused, and file a final report or chargesheet before the court.",
        }

    def fallback(self, crime_type: str) -> Dict[str, List[str] | str]:
        return {
            "dos": self.DEFAULT_DOS,
            "donts": self.DEFAULT_DONTS,
            "time_sensitive_actions": ["Move to a safe place.", "Call 112 if danger continues.", "Preserve evidence within 24 hours.", "Approach police or cybercrime portal promptly."],
            "evidence_to_preserve": ["Screenshots with timestamps", "Original device", "Medical records", "Witness names", "CCTV location details", "Payment receipts"],
            "applicable_rights": ["Right to register FIR for cognizable offences", "Right to free FIR copy", "Right to legal aid where eligible", "Right to victim compensation schemes where applicable"],
            "expected_process": "Police record information, register FIR where cognizable offence is disclosed, investigate, collect evidence, file final report or chargesheet before the competent court.",
            "typical_punishment": "Depends on the exact statute and section matched from verified legal data.",
            "bail_information": "Bail depends on the precise offence, facts, and court assessment.",
        }
