from __future__ import annotations

import time
from typing import List

try:
    from deep_translator import GoogleTranslator
except ModuleNotFoundError:
    GoogleTranslator = None
try:
    from langdetect import DetectorFactory, detect
    DetectorFactory.seed = 0
except ModuleNotFoundError:
    DetectorFactory = None
    detect = None

from exceptions import TranslationError
from schemas import AnalyzeResponse, CaseResult


class TranslationEngine:
    SUPPORTED_LANGUAGES = {
        "en": "English", "hi": "Hindi", "mr": "Marathi", "ta": "Tamil", "te": "Telugu", "bn": "Bengali",
        "gu": "Gujarati", "kn": "Kannada", "ml": "Malayalam", "pa": "Punjabi", "ur": "Urdu",
    }
    SCRIPT_LANGUAGE_RANGES = [
        ("hi", "\u0900", "\u097f"),
        ("bn", "\u0980", "\u09ff"),
        ("pa", "\u0a00", "\u0a7f"),
        ("gu", "\u0a80", "\u0aff"),
        ("ta", "\u0b80", "\u0bff"),
        ("te", "\u0c00", "\u0c7f"),
        ("kn", "\u0c80", "\u0cff"),
        ("ml", "\u0d00", "\u0d7f"),
        ("ur", "\u0600", "\u06ff"),
    ]
    HINDI_FALLBACK = {
        "Unknown": "अज्ञात",
        "Criminal Intimidation": "आपराधिक धमकी",
        "Theft": "चोरी",
        "Robbery": "लूट",
        "Murder": "हत्या",
        "Attempt to Murder": "हत्या का प्रयास",
        "Rape": "बलात्कार",
        "Sexual Harassment": "यौन उत्पीड़न",
        "Stalking": "पीछा करना",
        "Cyber Financial Fraud": "साइबर वित्तीय धोखाधड़ी",
        "Cyber Harassment": "साइबर उत्पीड़न",
        "Domestic Violence": "घरेलू हिंसा",
        "Dowry Harassment": "दहेज उत्पीड़न",
        "Kidnapping": "अपहरण",
        "Assault": "मारपीट",
        "Assault on Woman": "महिला पर हमला",
        "Move to a safe place and call 112 if there is immediate danger.": "यदि तत्काल खतरा हो तो सुरक्षित स्थान पर जाएं और 112 पर कॉल करें।",
        "Preserve screenshots, call logs, URLs, device data, and CCTV location details.": "स्क्रीनशॉट, कॉल लॉग, URL, डिवाइस डेटा और CCTV स्थान की जानकारी सुरक्षित रखें।",
        "Write a chronological note with dates, places, names, witnesses, and exact words used.": "तारीख, स्थान, नाम, गवाह और बोले गए सटीक शब्दों के साथ घटनाक्रम लिखें।",
        "Approach the nearest police station for FIR/complaint where a cognizable offence is disclosed.": "जहां संज्ञेय अपराध बनता हो, वहां नजदीकी पुलिस स्टेशन में FIR/शिकायत दें।",
        "Ask for an acknowledgement or free FIR copy after filing.": "शिकायत/FIR दर्ज होने के बाद पावती या FIR की मुफ्त कॉपी मांगें।",
        "Do not delay medical care if there is physical or sexual violence.": "शारीरिक या यौन हिंसा होने पर चिकित्सा सहायता लेने में देरी न करें।",
        "Consult a qualified advocate or legal aid authority for case-specific advice.": "अपने मामले के लिए योग्य वकील या विधिक सेवा प्राधिकरण से सलाह लें।",
        "Do not delete messages, images, call logs, emails, or device data.": "मैसेज, फोटो, कॉल लॉग, ईमेल या डिवाइस डेटा डिलीट न करें।",
        "Do not confront the accused alone.": "आरोपी का अकेले सामना न करें।",
        "Do not forward sensitive private images publicly.": "संवेदनशील निजी तस्वीरें सार्वजनिक रूप से आगे न भेजें।",
        "Do not sign blank papers or compromise documents under pressure.": "दबाव में खाली कागज या समझौते के दस्तावेज पर हस्ताक्षर न करें।",
        "Do not ignore repeated threats or stalking behaviour.": "बार-बार मिल रही धमकियों या पीछा करने की घटना को नजरअंदाज न करें।",
        "Call 112 if unsafe.": "असुरक्षित महसूस हो तो 112 पर कॉल करें।",
        "Save evidence immediately.": "सबूत तुरंत सुरक्षित करें।",
        "Identify nearby CCTV cameras.": "आसपास के CCTV कैमरों की पहचान करें।",
        "File a complaint/FIR promptly.": "जल्द से जल्द शिकायत/FIR दर्ज कराएं।",
        "Screenshots": "स्क्रीनशॉट",
        "Original device": "मूल डिवाइस",
        "Call logs": "कॉल लॉग",
        "CCTV location": "CCTV स्थान",
        "Witness names": "गवाहों के नाम",
        "Threat messages": "धमकी वाले संदेश",
        "Right to approach police for cognizable offences": "संज्ञेय अपराध में पुलिस से संपर्क करने का अधिकार",
        "Right to free FIR copy": "FIR की मुफ्त कॉपी पाने का अधिकार",
        "Right to legal aid where eligible": "पात्रता होने पर मुफ्त कानूनी सहायता का अधिकार",
        "Right to privacy and dignity during process": "प्रक्रिया के दौरान निजता और गरिमा का अधिकार",
        "Police receive the complaint, register FIR where cognizable offence is disclosed, investigate evidence and witnesses, and file a final report or chargesheet before court.": "पुलिस शिकायत प्राप्त करती है, संज्ञेय अपराध होने पर FIR दर्ज करती है, सबूत और गवाहों की जांच करती है, और अदालत में अंतिम रिपोर्ट या चार्जशीट दाखिल करती है।",
        "Punishment depends on the exact proven sections shown above and the facts established during investigation and trial.": "सजा ऊपर दिखी धाराओं और जांच/ट्रायल में साबित तथ्यों पर निर्भर करेगी।",
        "Bail depends on the exact section, prior conduct, seriousness, evidence, and court assessment.": "जमानत धारा, पूर्व आचरण, अपराध की गंभीरता, सबूत और अदालत के आकलन पर निर्भर करती है।",
    }
    CRIME_FALLBACKS = {
        "hi": {"Criminal Intimidation": "आपराधिक धमकी", "Theft": "चोरी", "Robbery": "लूट", "Murder": "हत्या", "Attempt to Murder": "हत्या का प्रयास", "Rape": "बलात्कार", "Sexual Harassment": "यौन उत्पीड़न", "Stalking": "पीछा करना", "Cyber Financial Fraud": "साइबर वित्तीय धोखाधड़ी", "Cyber Harassment": "साइबर उत्पीड़न", "Domestic Violence": "घरेलू हिंसा", "Dowry Harassment": "दहेज उत्पीड़न", "Kidnapping": "अपहरण", "Assault": "मारपीट", "Assault on Woman": "महिला पर हमला", "Unknown": "अज्ञात"},
        "mr": {"Criminal Intimidation": "गुन्हेगारी धमकी", "Theft": "चोरी", "Robbery": "दरोडा", "Murder": "खून", "Attempt to Murder": "खुनाचा प्रयत्न", "Rape": "बलात्कार", "Sexual Harassment": "लैंगिक छळ", "Stalking": "पाठलाग करणे", "Cyber Financial Fraud": "सायबर आर्थिक फसवणूक", "Cyber Harassment": "सायबर छळ", "Domestic Violence": "घरगुती हिंसा", "Dowry Harassment": "हुंडा छळ", "Kidnapping": "अपहरण", "Assault": "मारहाण", "Assault on Woman": "महिलेवर हल्ला", "Unknown": "अज्ञात"},
        "ta": {"Criminal Intimidation": "குற்ற மிரட்டல்", "Theft": "திருட்டு", "Robbery": "கொள்ளை", "Murder": "கொலை", "Attempt to Murder": "கொலை முயற்சி", "Rape": "பாலியல் வன்புணர்வு", "Sexual Harassment": "பாலியல் தொல்லை", "Stalking": "பின்தொடர்தல்", "Cyber Financial Fraud": "சைபர் நிதி மோசடி", "Cyber Harassment": "சைபர் தொல்லை", "Domestic Violence": "குடும்ப வன்முறை", "Dowry Harassment": "வரதட்சணை தொல்லை", "Kidnapping": "கடத்தல்", "Assault": "தாக்குதல்", "Assault on Woman": "பெண்ணுக்கு எதிரான தாக்குதல்", "Unknown": "தெரியவில்லை"},
        "te": {"Criminal Intimidation": "నేర బెదిరింపు", "Theft": "దొంగతనం", "Robbery": "దోపిడీ", "Murder": "హత్య", "Attempt to Murder": "హత్యాయత్నం", "Rape": "అత్యాచారం", "Sexual Harassment": "లైంగిక వేధింపులు", "Stalking": "వెంటాడటం", "Cyber Financial Fraud": "సైబర్ ఆర్థిక మోసం", "Cyber Harassment": "సైబర్ వేధింపులు", "Domestic Violence": "గృహ హింస", "Dowry Harassment": "కట్న వేధింపులు", "Kidnapping": "అపహరణ", "Assault": "దాడి", "Assault on Woman": "మహిళపై దాడి", "Unknown": "తెలియదు"},
        "bn": {"Criminal Intimidation": "অপরাধমূলক ভীতি প্রদর্শন", "Theft": "চুরি", "Robbery": "ডাকাতি/লুট", "Murder": "খুন", "Attempt to Murder": "খুনের চেষ্টা", "Rape": "ধর্ষণ", "Sexual Harassment": "যৌন হয়রানি", "Stalking": "পিছু নেওয়া", "Cyber Financial Fraud": "সাইবার আর্থিক প্রতারণা", "Cyber Harassment": "সাইবার হয়রানি", "Domestic Violence": "গার্হস্থ্য হিংসা", "Dowry Harassment": "পণজনিত হয়রানি", "Kidnapping": "অপহরণ", "Assault": "আক্রমণ", "Assault on Woman": "মহিলার ওপর আক্রমণ", "Unknown": "অজানা"},
        "gu": {"Criminal Intimidation": "ગુનાહિત ધમકી", "Theft": "ચોરી", "Robbery": "લૂંટ", "Murder": "હત્યા", "Attempt to Murder": "હત્યા કરવાનો પ્રયાસ", "Rape": "બળાત્કાર", "Sexual Harassment": "લૈંગિક સતામણી", "Stalking": "પીછો કરવો", "Cyber Financial Fraud": "સાયબર આર્થિક છેતરપિંડી", "Cyber Harassment": "સાયબર સતામણી", "Domestic Violence": "ઘરેલુ હિંસા", "Dowry Harassment": "દહેજ સતામણી", "Kidnapping": "અપહરણ", "Assault": "હુમલો", "Assault on Woman": "મહિલા પર હુમલો", "Unknown": "અજ્ઞાત"},
        "kn": {"Criminal Intimidation": "ಅಪರಾಧಾತ್ಮಕ ಬೆದರಿಕೆ", "Theft": "ಕಳ್ಳತನ", "Robbery": "ದರೋಡೆ", "Murder": "ಹತ್ಯೆ", "Attempt to Murder": "ಹತ್ಯೆಗೆ ಯತ್ನ", "Rape": "ಬಲಾತ್ಕಾರ", "Sexual Harassment": "ಲೈಂಗಿಕ ಕಿರುಕುಳ", "Stalking": "ಹಿಂಬಾಲಿಸುವುದು", "Cyber Financial Fraud": "ಸೈಬರ್ ಆರ್ಥಿಕ ವಂಚನೆ", "Cyber Harassment": "ಸೈಬರ್ ಕಿರುಕುಳ", "Domestic Violence": "ಗೃಹ ಹಿಂಸೆ", "Dowry Harassment": "ವರದಕ್ಷಿಣೆ ಕಿರುಕುಳ", "Kidnapping": "ಅಪಹರಣ", "Assault": "ದಾಳಿ", "Assault on Woman": "ಮಹಿಳೆಯ ಮೇಲೆ ದಾಳಿ", "Unknown": "ಗೊತ್ತಿಲ್ಲ"},
        "ml": {"Criminal Intimidation": "ക്രിമിനൽ ഭീഷണി", "Theft": "മോഷണം", "Robbery": "കവർച്ച", "Murder": "കൊലപാതകം", "Attempt to Murder": "കൊലപാതകശ്രമം", "Rape": "ബലാത്സംഗം", "Sexual Harassment": "ലൈംഗിക പീഡനം", "Stalking": "പിന്തുടരൽ", "Cyber Financial Fraud": "സൈബർ സാമ്പത്തിക തട്ടിപ്പ്", "Cyber Harassment": "സൈബർ പീഡനം", "Domestic Violence": "ഗാർഹിക പീഡനം", "Dowry Harassment": "സ്ത്രീധന പീഡനം", "Kidnapping": "കടത്തിക്കൊണ്ടുപോകൽ", "Assault": "ആക്രമണം", "Assault on Woman": "സ്ത്രീയ്‌ക്കെതിരായ ആക്രമണം", "Unknown": "അറിയില്ല"},
        "pa": {"Criminal Intimidation": "ਅਪਰਾਧਿਕ ਧਮਕੀ", "Theft": "ਚੋਰੀ", "Robbery": "ਲੁੱਟ", "Murder": "ਕਤਲ", "Attempt to Murder": "ਕਤਲ ਦੀ ਕੋਸ਼ਿਸ਼", "Rape": "ਬਲਾਤਕਾਰ", "Sexual Harassment": "ਯੌਨ ਉਤਪੀੜਨ", "Stalking": "ਪੀਛਾ ਕਰਨਾ", "Cyber Financial Fraud": "ਸਾਈਬਰ ਵਿੱਤੀ ਧੋਖਾਧੜੀ", "Cyber Harassment": "ਸਾਈਬਰ ਉਤਪੀੜਨ", "Domestic Violence": "ਘਰੇਲੂ ਹਿੰਸਾ", "Dowry Harassment": "ਦਾਜ਼ ਉਤਪੀੜਨ", "Kidnapping": "ਅਪਹਰਨ", "Assault": "ਹਮਲਾ", "Assault on Woman": "ਮਹਿਲਾ ਉੱਤੇ ਹਮਲਾ", "Unknown": "ਅਣਜਾਣ"},
        "ur": {"Criminal Intimidation": "مجرمانہ دھمکی", "Theft": "چوری", "Robbery": "ڈکیتی", "Murder": "قتل", "Attempt to Murder": "قتل کی کوشش", "Rape": "جنسی زیادتی", "Sexual Harassment": "جنسی ہراسانی", "Stalking": "پیچھا کرنا", "Cyber Financial Fraud": "سائبر مالی فراڈ", "Cyber Harassment": "سائبر ہراسانی", "Domestic Violence": "گھریلو تشدد", "Dowry Harassment": "جہیز کے لیے ہراسانی", "Kidnapping": "اغوا", "Assault": "حملہ", "Assault on Woman": "خاتون پر حملہ", "Unknown": "نامعلوم"},
    }
    OFFLINE_RESPONSE_PACKS = {
        "mr": {
            "analysis": "वर्णन केलेल्या तथ्यांवरून भारतीय कायद्यानुसार {crime} संबंधित गुन्हे लागू होऊ शकतात. हे स्थानिक विश्लेषण केवळ प्रकल्पातील CSV डेटासेटवर आधारित आहे; कृपया पोलिस किंवा पात्र वकिलाकडून पडताळणी करा.",
            "dos": ["तत्काळ धोका असल्यास सुरक्षित ठिकाणी जा आणि 112 वर कॉल करा.", "स्क्रीनशॉट, कॉल लॉग, URL, डिव्हाइस डेटा आणि CCTV स्थान तपशील जतन करा.", "तारीख, ठिकाणे, नावे, साक्षीदार आणि वापरलेले अचूक शब्द यासह घटनाक्रम लिहा.", "संज्ञेय गुन्हा दिसत असल्यास जवळच्या पोलिस ठाण्यात FIR/तक्रार द्या.", "तक्रार दिल्यानंतर पावती किंवा मोफत FIR प्रत मागा.", "शारीरिक किंवा लैंगिक हिंसा असल्यास वैद्यकीय मदत घेण्यास उशीर करू नका.", "प्रकरणानुसार सल्ल्यासाठी पात्र वकील किंवा विधी सेवा प्राधिकरणाशी संपर्क करा."],
            "donts": ["संदेश, प्रतिमा, कॉल लॉग, ईमेल किंवा डिव्हाइस डेटा हटवू नका.", "आरोपीला एकटे सामोरे जाऊ नका.", "संवेदनशील खाजगी प्रतिमा सार्वजनिकपणे पुढे पाठवू नका.", "दबावाखाली कोरे कागद किंवा तडजोडीची कागदपत्रे सही करू नका.", "वारंवार धमक्या किंवा पाठलाग दुर्लक्ष करू नका."],
            "actions": ["असुरक्षित असल्यास 112 वर कॉल करा.", "पुरावे त्वरित जतन करा.", "जवळचे CCTV कॅमेरे ओळखा.", "लवकरात लवकर तक्रार/FIR दाखल करा."],
            "evidence": ["स्क्रीनशॉट", "मूळ डिव्हाइस", "कॉल लॉग", "CCTV स्थान", "साक्षीदारांची नावे", "धमकीचे संदेश"],
            "rights": ["संज्ञेय गुन्ह्यासाठी पोलिसांकडे जाण्याचा अधिकार", "FIR ची मोफत प्रत मिळण्याचा अधिकार", "पात्र असल्यास कायदेशीर मदतीचा अधिकार", "प्रक्रियेदरम्यान गोपनीयता आणि सन्मानाचा अधिकार"],
            "process": "पोलिस तक्रार स्वीकारतात, संज्ञेय गुन्हा असल्यास FIR नोंदवतात, पुरावे व साक्षीदार तपासतात आणि न्यायालयात अंतिम अहवाल किंवा आरोपपत्र दाखल करतात.",
            "punishment": "शिक्षा वरील सिद्ध झालेल्या धारांवर आणि तपास/खटल्यात सिद्ध झालेल्या तथ्यांवर अवलंबून असते.",
            "bail": "जामीन संबंधित धारा, पूर्व वर्तन, गंभीरता, पुरावे आणि न्यायालयाच्या मूल्यांकनावर अवलंबून असतो.",
        },
        "ta": {
            "analysis": "விவரிக்கப்பட்ட உண்மைகள் இந்திய சட்டத்தின் கீழ் {crime} தொடர்பான குற்றங்களை வெளிப்படுத்தக்கூடும். இந்த உள்ளூர் பகுப்பாய்வு திட்ட CSV தரவுத்தொகுப்பை மட்டுமே அடிப்படையாகக் கொண்டது; காவல்துறை அல்லது தகுதியான வழக்கறிஞரிடம் சரிபார்க்கவும்.",
            "dos": ["உடனடி ஆபத்து இருந்தால் பாதுகாப்பான இடத்துக்குச் சென்று 112-க்கு அழைக்கவும்.", "ஸ்கிரீன்ஷாட்கள், அழைப்பு பதிவுகள், URL-கள், சாதனத் தரவு மற்றும் CCTV இட விவரங்களை பாதுகாக்கவும்.", "தேதிகள், இடங்கள், பெயர்கள், சாட்சிகள் மற்றும் பயன்படுத்தப்பட்ட சொற்களுடன் நிகழ்வுகளை வரிசையாக எழுதவும்.", "அறியத்தக்க குற்றம் இருந்தால் அருகிலுள்ள காவல் நிலையத்தில் FIR/புகார் அளிக்கவும்.", "புகார் அளித்த பிறகு ஒப்புதல் ரசீது அல்லது இலவச FIR நகலை கேட்கவும்.", "உடல் அல்லது பாலியல் வன்முறை இருந்தால் மருத்துவ உதவியை தாமதிக்க வேண்டாம்.", "சம்பவத்துக்கான ஆலோசனைக்கு தகுதியான வழக்கறிஞர் அல்லது சட்ட உதவி ஆணையத்தை அணுகவும்."],
            "donts": ["செய்திகள், படங்கள், அழைப்பு பதிவுகள், மின்னஞ்சல்கள் அல்லது சாதனத் தரவை அழிக்க வேண்டாம்.", "ஆரோபியரை தனியாக எதிர்கொள்ள வேண்டாம்.", "உணர்வுப்பூர்வமான தனிப்பட்ட படங்களை பொதுவாக பகிர வேண்டாம்.", "அழுத்தத்தில் வெற்று காகிதங்கள் அல்லது சமரச ஆவணங்களில் கையெழுத்திட வேண்டாம்.", "மீண்டும் மீண்டும் வரும் மிரட்டல் அல்லது பின்தொடர்தலை புறக்கணிக்க வேண்டாம்."],
            "actions": ["பாதுகாப்பில்லையெனில் 112-க்கு அழைக்கவும்.", "சான்றுகளை உடனே சேமிக்கவும்.", "அருகிலுள்ள CCTV கேமராக்களை அடையாளம் காணவும்.", "விரைவாக புகார்/FIR அளிக்கவும்."],
            "evidence": ["ஸ்கிரீன்ஷாட்கள்", "அசல் சாதனம்", "அழைப்பு பதிவுகள்", "CCTV இடம்", "சாட்சி பெயர்கள்", "மிரட்டல் செய்திகள்"],
            "rights": ["அறியத்தக்க குற்றங்களுக்கு காவல்துறையை அணுகும் உரிமை", "இலவச FIR நகல் பெறும் உரிமை", "தகுதி இருந்தால் சட்ட உதவி பெறும் உரிமை", "செயல்முறையின் போது தனியுரிமை மற்றும் கண்ணியத்தின் உரிமை"],
            "process": "காவல்துறை புகாரை பெறும், அறியத்தக்க குற்றம் இருந்தால் FIR பதிவு செய்யும், சான்றுகள் மற்றும் சாட்சிகளை விசாரித்து நீதிமன்றத்தில் இறுதி அறிக்கை அல்லது குற்றப்பத்திரிகை தாக்கல் செய்யும்.",
            "punishment": "தண்டனை மேலே கூறப்பட்ட நிரூபிக்கப்பட்ட பிரிவுகள் மற்றும் விசாரணை/வழக்கில் நிரூபிக்கப்படும் உண்மைகளின் அடிப்படையில் இருக்கும்.",
            "bail": "ஜாமீன் துல்லியமான பிரிவு, முந்தைய நடத்தை, குற்றத்தின் தீவிரம், சான்றுகள் மற்றும் நீதிமன்ற மதிப்பீட்டின் அடிப்படையில் இருக்கும்.",
        },
        "te": {
            "analysis": "వివరించిన విషయాలు భారతీయ చట్టం ప్రకారం {crime} సంబంధిత నేరాలను సూచించవచ్చు. ఈ స్థానిక విశ్లేషణ ప్రాజెక్ట్ CSV డేటాసెట్లపై మాత్రమే ఆధారపడింది; పోలీసు లేదా అర్హత కలిగిన న్యాయవాదితో ధృవీకరించండి.",
            "dos": ["తక్షణ ప్రమాదం ఉంటే సురక్షిత ప్రదేశానికి వెళ్లి 112కు కాల్ చేయండి.", "స్క్రీన్‌షాట్లు, కాల్ లాగ్‌లు, URLలు, పరికర డేటా మరియు CCTV స్థల వివరాలను భద్రపరచండి.", "తేదీలు, ప్రదేశాలు, పేర్లు, సాక్షులు మరియు చెప్పిన ఖచ్చితమైన మాటలతో సంఘటనల క్రమాన్ని రాయండి.", "సంజ్ఞేయ నేరం కనిపిస్తే సమీప పోలీస్ స్టేషన్‌లో FIR/ఫిర్యాదు చేయండి.", "ఫిర్యాదు చేసిన తర్వాత రసీదు లేదా ఉచిత FIR కాపీ అడగండి.", "శారీరక లేదా లైంగిక హింస ఉంటే వైద్య సహాయాన్ని ఆలస్యం చేయవద్దు.", "కేసుకు సంబంధించిన సలహా కోసం అర్హత కలిగిన న్యాయవాది లేదా లీగల్ ఎయిడ్ అథారిటీని సంప్రదించండి."],
            "donts": ["సందేశాలు, చిత్రాలు, కాల్ లాగ్‌లు, ఇమెయిల్స్ లేదా పరికర డేటాను తొలగించవద్దు.", "ఆరోపితుడిని ఒంటరిగా ఎదుర్కోవద్దు.", "సున్నితమైన వ్యక్తిగత చిత్రాలను బహిరంగంగా పంపవద్దు.", "ఒత్తిడిలో ఖాళీ పత్రాలు లేదా రాజీ పత్రాలపై సంతకం చేయవద్దు.", "పునరావృత బెదిరింపులు లేదా వెంటాడటాన్ని నిర్లక్ష్యం చేయవద్దు."],
            "actions": ["అసురక్షితంగా ఉంటే 112కు కాల్ చేయండి.", "సాక్ష్యాలను వెంటనే సేవ్ చేయండి.", "సమీప CCTV కెమెరాలను గుర్తించండి.", "త్వరగా ఫిర్యాదు/FIR దాఖలు చేయండి."],
            "evidence": ["స్క్రీన్‌షాట్లు", "అసలు పరికరం", "కాల్ లాగ్‌లు", "CCTV స్థానం", "సాక్షుల పేర్లు", "బెదిరింపు సందేశాలు"],
            "rights": ["సంజ్ఞేయ నేరాలకు పోలీసులను సంప్రదించే హక్కు", "ఉచిత FIR కాపీ పొందే హక్కు", "అర్హత ఉంటే న్యాయ సహాయం పొందే హక్కు", "ప్రక్రియలో గోప్యత మరియు గౌరవ హక్కు"],
            "process": "పోలీసులు ఫిర్యాదును స్వీకరిస్తారు, సంజ్ఞేయ నేరం ఉంటే FIR నమోదు చేస్తారు, సాక్ష్యాలు మరియు సాక్షులను దర్యాప్తు చేసి కోర్టులో తుది నివేదిక లేదా చార్జ్‌షీట్ దాఖలు చేస్తారు.",
            "punishment": "శిక్ష పై నిరూపితమైన సెక్షన్లు మరియు దర్యాప్తు/విచారణలో నిరూపితమైన విషయాలపై ఆధారపడి ఉంటుంది.",
            "bail": "బెయిల్ నిర్దిష్ట సెక్షన్, గత ప్రవర్తన, తీవ్రత, సాక్ష్యాలు మరియు కోర్టు అంచనాపై ఆధారపడి ఉంటుంది.",
        },
        "bn": {
            "analysis": "বর্ণিত তথ্য ভারতীয় আইনের অধীনে {crime} সম্পর্কিত অপরাধ নির্দেশ করতে পারে। এই স্থানীয় বিশ্লেষণ শুধুমাত্র প্রকল্পের CSV ডেটাসেটের উপর ভিত্তি করে; পুলিশ বা যোগ্য আইনজীবীর সঙ্গে যাচাই করুন।",
            "dos": ["তাৎক্ষণিক বিপদ থাকলে নিরাপদ স্থানে যান এবং 112 নম্বরে কল করুন।", "স্ক্রিনশট, কল লগ, URL, ডিভাইস ডেটা এবং CCTV অবস্থানের তথ্য সংরক্ষণ করুন।", "তারিখ, স্থান, নাম, সাক্ষী এবং ব্যবহৃত সঠিক শব্দসহ ঘটনাক্রম লিখুন।", "আমলযোগ্য অপরাধ প্রকাশ পেলে নিকটস্থ থানায় FIR/অভিযোগ করুন।", "অভিযোগের পরে স্বীকৃতি বা বিনামূল্যে FIR কপি চাইুন।", "শারীরিক বা যৌন সহিংসতা থাকলে চিকিৎসা নিতে দেরি করবেন না।", "মামলা-নির্দিষ্ট পরামর্শের জন্য যোগ্য আইনজীবী বা আইনি সহায়তা কর্তৃপক্ষের সঙ্গে যোগাযোগ করুন।"],
            "donts": ["বার্তা, ছবি, কল লগ, ইমেইল বা ডিভাইস ডেটা মুছবেন না।", "অভিযুক্তের মুখোমুখি একা হবেন না।", "সংবেদনশীল ব্যক্তিগত ছবি প্রকাশ্যে ফরওয়ার্ড করবেন না।", "চাপে পড়ে খালি কাগজ বা আপসের কাগজে সই করবেন না।", "বারবার হুমকি বা পিছু নেওয়া উপেক্ষা করবেন না।"],
            "actions": ["অসুরক্ষিত হলে 112 নম্বরে কল করুন।", "প্রমাণ অবিলম্বে সংরক্ষণ করুন।", "নিকটবর্তী CCTV ক্যামেরা চিহ্নিত করুন।", "দ্রুত অভিযোগ/FIR দায়ের করুন।"],
            "evidence": ["স্ক্রিনশট", "মূল ডিভাইস", "কল লগ", "CCTV অবস্থান", "সাক্ষীর নাম", "হুমকির বার্তা"],
            "rights": ["আমলযোগ্য অপরাধে পুলিশের কাছে যাওয়ার অধিকার", "বিনামূল্যে FIR কপি পাওয়ার অধিকার", "যোগ্য হলে আইনি সহায়তার অধিকার", "প্রক্রিয়ার সময় গোপনীয়তা ও মর্যাদার অধিকার"],
            "process": "পুলিশ অভিযোগ গ্রহণ করে, আমলযোগ্য অপরাধ হলে FIR নথিভুক্ত করে, প্রমাণ ও সাক্ষীদের তদন্ত করে এবং আদালতে চূড়ান্ত রিপোর্ট বা চার্জশিট দাখিল করে।",
            "punishment": "শাস্তি উপরোক্ত প্রমাণিত ধারা এবং তদন্ত/বিচারে প্রতিষ্ঠিত তথ্যের উপর নির্ভর করে।",
            "bail": "জামিন নির্দিষ্ট ধারা, পূর্ব আচরণ, গুরুতরতা, প্রমাণ এবং আদালতের মূল্যায়নের উপর নির্ভর করে।",
        },
        "gu": {
            "analysis": "વર્ણવાયેલા તથ્યો ભારતીય કાયદા હેઠળ {crime} સંબંધિત ગુનાઓ દર્શાવી શકે છે. આ સ્થાનિક વિશ્લેષણ માત્ર પ્રોજેક્ટ CSV ડેટાસેટ પર આધારિત છે; પોલીસ અથવા યોગ્ય વકીલ પાસેથી ચકાસો.",
            "dos": ["તાત્કાલિક જોખમ હોય તો સુરક્ષિત જગ્યાએ જાઓ અને 112 પર કોલ કરો.", "સ્ક્રીનશોટ, કોલ લોગ, URL, ડિવાઇસ ડેટા અને CCTV સ્થળ વિગતો સાચવો.", "તારીખો, સ્થળો, નામો, સાક્ષીઓ અને ચોક્કસ શબ્દો સાથે ઘટના ક્રમ લખો.", "સંજ્ઞેય ગુનો દેખાય તો નજીકના પોલીસ સ્ટેશનમાં FIR/ફરિયાદ કરો.", "ફરિયાદ પછી સ્વીકારપત્ર અથવા મફત FIR નકલ માંગો.", "શારીરિક અથવા લૈંગિક હિંસા હોય તો તબીબી સહાયમાં વિલંબ ન કરો.", "કેસ-વિશેષ સલાહ માટે યોગ્ય વકીલ અથવા કાનૂની સહાય સત્તામંડળનો સંપર્ક કરો."],
            "donts": ["સંદેશા, ફોટા, કોલ લોગ, ઇમેઇલ અથવા ડિવાઇસ ડેટા કાઢી ન નાખો.", "આરોપીનો એકલા સામનો ન કરો.", "સંવેદનશીલ ખાનગી ફોટા જાહેરમાં મોકલશો નહીં.", "દબાણ હેઠળ ખાલી કાગળો અથવા સમાધાન દસ્તાવેજો પર સહી ન કરો.", "વારંવારની ધમકીઓ અથવા પીછો કરવાનું અવગણશો નહીં."],
            "actions": ["અસુરક્ષિત લાગે તો 112 પર કોલ કરો.", "પુરાવા તરત સાચવો.", "નજીકના CCTV કેમેરા ઓળખો.", "જલદી ફરિયાદ/FIR દાખલ કરો."],
            "evidence": ["સ્ક્રીનશોટ", "મૂળ ડિવાઇસ", "કોલ લોગ", "CCTV સ્થળ", "સાક્ષીઓના નામ", "ધમકીના સંદેશા"],
            "rights": ["સંજ્ઞેય ગુનાઓ માટે પોલીસનો સંપર્ક કરવાનો અધિકાર", "મફત FIR નકલ મેળવવાનો અધિકાર", "પાત્રતા હોય તો કાનૂની સહાયનો અધિકાર", "પ્રક્રિયા દરમિયાન ગોપનીયતા અને ગૌરવનો અધિકાર"],
            "process": "પોલીસ ફરિયાદ સ્વીકારે છે, સંજ્ઞેય ગુનો હોય તો FIR નોંધે છે, પુરાવા અને સાક્ષીઓની તપાસ કરે છે અને કોર્ટમાં અંતિમ અહેવાલ અથવા ચાર્જશીટ દાખલ કરે છે.",
            "punishment": "સજા ઉપર દર્શાવેલી સાબિત થયેલી ધારાઓ અને તપાસ/ટ્રાયલમાં સાબિત થયેલા તથ્યો પર આધારિત છે.",
            "bail": "જામીન ચોક્કસ ધારા, પૂર્વ વર્તન, ગંભીરતા, પુરાવા અને કોર્ટના મૂલ્યાંકન પર આધારિત છે.",
        },
        "kn": {
            "analysis": "ವಿವರಿಸಿದ ಸಂಗತಿಗಳು ಭಾರತೀಯ ಕಾನೂನಿನಡಿ {crime} ಸಂಬಂಧಿತ ಅಪರಾಧಗಳನ್ನು ಸೂಚಿಸಬಹುದು. ಈ ಸ್ಥಳೀಯ ವಿಶ್ಲೇಷಣೆ ಯೋಜನೆಯ CSV ಡೇಟಾಸೆಟ್‌ಗಳ ಮೇಲೆ ಮಾತ್ರ ಆಧಾರಿತವಾಗಿದೆ; ಪೊಲೀಸ್ ಅಥವಾ ಅರ್ಹ ವಕೀಲರಿಂದ ಪರಿಶೀಲಿಸಿ.",
            "dos": ["ತಕ್ಷಣದ ಅಪಾಯ ಇದ್ದರೆ ಸುರಕ್ಷಿತ ಸ್ಥಳಕ್ಕೆ ಹೋಗಿ 112ಕ್ಕೆ ಕರೆ ಮಾಡಿ.", "ಸ್ಕ್ರೀನ್‌ಶಾಟ್‌ಗಳು, ಕರೆ ದಾಖಲೆಗಳು, URLಗಳು, ಸಾಧನ ಡೇಟಾ ಮತ್ತು CCTV ಸ್ಥಳ ವಿವರಗಳನ್ನು ಉಳಿಸಿ.", "ದಿನಾಂಕ, ಸ್ಥಳ, ಹೆಸರು, ಸಾಕ್ಷಿಗಳು ಮತ್ತು ಬಳಕೆಯಾದ ನಿಖರ ಪದಗಳೊಂದಿಗೆ ಘಟನಾಕ್ರಮವನ್ನು ಬರೆಯಿರಿ.", "ಸಂಜ್ಞೇಯ ಅಪರಾಧ ಕಂಡುಬಂದರೆ ಹತ್ತಿರದ ಪೊಲೀಸ್ ಠಾಣೆಯಲ್ಲಿ FIR/ದೂರು ನೀಡಿ.", "ದೂರು ನೀಡಿದ ನಂತರ ಸ್ವೀಕೃತಿ ಅಥವಾ ಉಚಿತ FIR ಪ್ರತಿಯನ್ನು ಕೇಳಿ.", "ದೇಹಾತ್ಮಕ ಅಥವಾ ಲೈಂಗಿಕ ಹಿಂಸೆ ಇದ್ದರೆ ವೈದ್ಯಕೀಯ ನೆರವಿಗೆ ವಿಳಂಬ ಮಾಡಬೇಡಿ.", "ಕೇಸ್‌ಗಾಗಿ ಅರ್ಹ ವಕೀಲ ಅಥವಾ ಕಾನೂನು ಸಹಾಯ ಪ್ರಾಧಿಕಾರವನ್ನು ಸಂಪರ್ಕಿಸಿ."],
            "donts": ["ಸಂದೇಶಗಳು, ಚಿತ್ರಗಳು, ಕರೆ ದಾಖಲೆಗಳು, ಇಮೇಲ್ ಅಥವಾ ಸಾಧನ ಡೇಟಾವನ್ನು ಅಳಿಸಬೇಡಿ.", "ಆರೋಪಿಯನ್ನು ಒಬ್ಬರೇ ಎದುರಿಸಬೇಡಿ.", "ಸೂಕ್ಷ್ಮ ಖಾಸಗಿ ಚಿತ್ರಗಳನ್ನು ಸಾರ್ವಜನಿಕವಾಗಿ ಕಳುಹಿಸಬೇಡಿ.", "ಒತ್ತಡದಲ್ಲಿ ಖಾಲಿ ಕಾಗದ ಅಥವಾ ರಾಜಿ ದಾಖಲೆಗಳಿಗೆ ಸಹಿ ಮಾಡಬೇಡಿ.", "ಪುನರಾವರ್ತಿತ ಬೆದರಿಕೆಗಳು ಅಥವಾ ಹಿಂಬಾಲಿಸುವುದನ್ನು ನಿರ್ಲಕ್ಷಿಸಬೇಡಿ."],
            "actions": ["ಅಸುರಕ್ಷಿತವಾದರೆ 112ಕ್ಕೆ ಕರೆ ಮಾಡಿ.", "ಸಾಕ್ಷ್ಯಗಳನ್ನು ತಕ್ಷಣ ಉಳಿಸಿ.", "ಹತ್ತಿರದ CCTV ಕ್ಯಾಮೆರಾಗಳನ್ನು ಗುರುತಿಸಿ.", "ತ್ವರಿತವಾಗಿ ದೂರು/FIR ದಾಖಲಿಸಿ."],
            "evidence": ["ಸ್ಕ್ರೀನ್‌ಶಾಟ್‌ಗಳು", "ಮೂಲ ಸಾಧನ", "ಕರೆ ದಾಖಲೆಗಳು", "CCTV ಸ್ಥಳ", "ಸಾಕ್ಷಿಗಳ ಹೆಸರುಗಳು", "ಬೆದರಿಕೆ ಸಂದೇಶಗಳು"],
            "rights": ["ಸಂಜ್ಞೇಯ ಅಪರಾಧಗಳಿಗೆ ಪೊಲೀಸರನ್ನು ಸಂಪರ್ಕಿಸುವ ಹಕ್ಕು", "ಉಚಿತ FIR ಪ್ರತಿಯ ಹಕ್ಕು", "ಅರ್ಹರೆಂದರೆ ಕಾನೂನು ಸಹಾಯದ ಹಕ್ಕು", "ಪ್ರಕ್ರಿಯೆಯ ವೇಳೆ ಗೌಪ್ಯತೆ ಮತ್ತು ಗೌರವದ ಹಕ್ಕು"],
            "process": "ಪೊಲೀಸರು ದೂರು ಸ್ವೀಕರಿಸಿ, ಸಂಜ್ಞೇಯ ಅಪರಾಧ ಇದ್ದರೆ FIR ದಾಖಲಿಸಿ, ಸಾಕ್ಷ್ಯ ಮತ್ತು ಸಾಕ್ಷಿಗಳನ್ನು ತನಿಖೆ ಮಾಡಿ, ನ್ಯಾಯಾಲಯಕ್ಕೆ ಅಂತಿಮ ವರದಿ ಅಥವಾ ಚಾರ್ಜ್‌ಶೀಟ್ ಸಲ್ಲಿಸುತ್ತಾರೆ.",
            "punishment": "ಶಿಕ್ಷೆ ಮೇಲಿನ ಸಾಬೀತಾದ ಸೆಕ್ಷನ್‌ಗಳು ಮತ್ತು ತನಿಖೆ/ವಿಚಾರಣೆಯಲ್ಲಿ ಸಾಬೀತಾದ ಸಂಗತಿಗಳ ಮೇಲೆ ಅವಲಂಬಿತವಾಗಿದೆ.",
            "bail": "ಜಾಮೀನು ನಿರ್ದಿಷ್ಟ ಸೆಕ್ಷನ್, ಹಿಂದಿನ ವರ್ತನೆ, ಗಂಭೀರತೆ, ಸಾಕ್ಷ್ಯ ಮತ್ತು ನ್ಯಾಯಾಲಯದ ಮೌಲ್ಯಮಾಪನದ ಮೇಲೆ ಅವಲಂಬಿತವಾಗಿದೆ.",
        },
        "ml": {
            "analysis": "വിവരിച്ച വസ്തുതകൾ ഇന്ത്യൻ നിയമപ്രകാരം {crime} ബന്ധപ്പെട്ട കുറ്റങ്ങൾ സൂചിപ്പിക്കാം. ഈ പ്രാദേശിക വിശകലനം പ്രോജക്റ്റ് CSV ഡാറ്റാസെറ്റുകളിൽ മാത്രം അടിസ്ഥാനപ്പെടുത്തിയതാണ്; പോലീസ് അല്ലെങ്കിൽ യോഗ്യനായ അഭിഭാഷകനുമായി സ്ഥിരീകരിക്കുക.",
            "dos": ["തൽക്ഷണ അപകടമുണ്ടെങ്കിൽ സുരക്ഷിത സ്ഥലത്തേക്ക് മാറി 112-ൽ വിളിക്കുക.", "സ്ക്രീൻഷോട്ടുകൾ, കോൾ ലോഗുകൾ, URLകൾ, ഉപകരണ ഡാറ്റ, CCTV സ്ഥലം വിവരങ്ങൾ സംരക്ഷിക്കുക.", "തീയതി, സ്ഥലം, പേരുകൾ, സാക്ഷികൾ, ഉപയോഗിച്ച കൃത്യമായ വാക്കുകൾ എന്നിവയോടെ സംഭവക്രമം എഴുതുക.", "കോഗ്നിസബിൾ കുറ്റം കാണുന്നുവെങ്കിൽ അടുത്ത പോലീസ് സ്റ്റേഷനിൽ FIR/പരാതി നൽകുക.", "പരാതിക്ക് ശേഷം അംഗീകാരം അല്ലെങ്കിൽ സൗജന്യ FIR പകർപ്പ് ചോദിക്കുക.", "ശാരീരികമോ ലൈംഗികമോ ആയ പീഡനം ഉണ്ടെങ്കിൽ ചികിത്സ വൈകിക്കരുത്.", "കേസ് സംബന്ധിച്ച ഉപദേശത്തിന് യോഗ്യനായ അഭിഭാഷകനെയോ നിയമസഹായ അതോറിറ്റിയെയോ സമീപിക്കുക."],
            "donts": ["സന്ദേശങ്ങൾ, ചിത്രങ്ങൾ, കോൾ ലോഗുകൾ, ഇമെയിലുകൾ അല്ലെങ്കിൽ ഉപകരണ ഡാറ്റ ഇല്ലാതാക്കരുത്.", "ആരോപിയെ ഒറ്റയ്ക്ക് നേരിടരുത്.", "സെൻസിറ്റീവ് സ്വകാര്യ ചിത്രങ്ങൾ പൊതുവായി ഫോർവേഡ് ചെയ്യരുത്.", "സമ്മർദ്ദത്തിൽ ശൂന്യ പേജുകളിലോ ഒത്തുതീർപ്പ് രേഖകളിലോ ഒപ്പിടരുത്.", "ആവർത്തിച്ചുള്ള ഭീഷണിയോ പിന്തുടരലോ അവഗണിക്കരുത്."],
            "actions": ["സുരക്ഷിതമല്ലെങ്കിൽ 112-ൽ വിളിക്കുക.", "തെളിവുകൾ ഉടൻ സംരക്ഷിക്കുക.", "അടുത്തുള്ള CCTV ക്യാമറകൾ കണ്ടെത്തുക.", "വേഗത്തിൽ പരാതി/FIR നൽകുക."],
            "evidence": ["സ്ക്രീൻഷോട്ടുകൾ", "അസൽ ഉപകരണം", "കോൾ ലോഗുകൾ", "CCTV സ്ഥലം", "സാക്ഷികളുടെ പേരുകൾ", "ഭീഷണി സന്ദേശങ്ങൾ"],
            "rights": ["കോഗ്നിസബിൾ കുറ്റങ്ങൾക്ക് പോലീസിനെ സമീപിക്കുന്ന അവകാശം", "സൗജന്യ FIR പകർപ്പ് ലഭിക്കുന്ന അവകാശം", "അർഹതയുണ്ടെങ്കിൽ നിയമസഹായത്തിന്റെ അവകാശം", "പ്രക്രിയയിൽ സ്വകാര്യതയും മാന്യതയും പുലർത്താനുള്ള അവകാശം"],
            "process": "പോലീസ് പരാതി സ്വീകരിക്കുന്നു, കോഗ്നിസബിൾ കുറ്റമുണ്ടെങ്കിൽ FIR രജിസ്റ്റർ ചെയ്യുന്നു, തെളിവുകളും സാക്ഷികളും അന്വേഷിച്ച് കോടതിയിൽ അന്തിമ റിപ്പോർട്ട് അല്ലെങ്കിൽ ചാർജ്ഷീറ്റ് സമർപ്പിക്കുന്നു.",
            "punishment": "ശിക്ഷ മുകളിൽ പറഞ്ഞ തെളിയിച്ച വകുപ്പുകളും അന്വേഷണ/വിചാരണയിൽ തെളിയുന്ന വസ്തുതകളും ആശ്രയിച്ചിരിക്കുന്നു.",
            "bail": "ജാമ്യം കൃത്യമായ വകുപ്പ്, മുൻ പെരുമാറ്റം, ഗൗരവം, തെളിവുകൾ, കോടതിയുടെ വിലയിരുത്തൽ എന്നിവയെ ആശ്രയിച്ചിരിക്കുന്നു.",
        },
        "pa": {
            "analysis": "ਦੱਸੇ ਗਏ ਤੱਥ ਭਾਰਤੀ ਕਾਨੂੰਨ ਹੇਠ {crime} ਨਾਲ ਜੁੜੇ ਅਪਰਾਧ ਦਰਸਾ ਸਕਦੇ ਹਨ। ਇਹ ਸਥਾਨਕ ਵਿਸ਼ਲੇਸ਼ਣ ਸਿਰਫ਼ ਪ੍ਰੋਜੈਕਟ CSV ਡੇਟਾਸੈਟ ਤੇ ਆਧਾਰਿਤ ਹੈ; ਪੁਲਿਸ ਜਾਂ ਯੋਗ ਵਕੀਲ ਨਾਲ ਪੁਸ਼ਟੀ ਕਰੋ।",
            "dos": ["ਤੁਰੰਤ ਖਤਰਾ ਹੋਵੇ ਤਾਂ ਸੁਰੱਖਿਅਤ ਥਾਂ ਜਾਓ ਅਤੇ 112 ਤੇ ਕਾਲ ਕਰੋ।", "ਸਕ੍ਰੀਨਸ਼ਾਟ, ਕਾਲ ਲਾਗ, URL, ਡਿਵਾਈਸ ਡੇਟਾ ਅਤੇ CCTV ਥਾਂ ਦੇ ਵੇਰਵੇ ਸੰਭਾਲੋ।", "ਤਾਰੀਖਾਂ, ਥਾਵਾਂ, ਨਾਮਾਂ, ਗਵਾਹਾਂ ਅਤੇ ਵਰਤੇ ਸਹੀ ਸ਼ਬਦਾਂ ਨਾਲ ਘਟਨਾ-ਕ੍ਰਮ ਲਿਖੋ।", "ਜੇ ਸੰਜੋਗਯੋਗ ਅਪਰਾਧ ਬਣਦਾ ਹੈ ਤਾਂ ਨੇੜਲੇ ਪੁਲਿਸ ਥਾਣੇ ਵਿੱਚ FIR/ਸ਼ਿਕਾਇਤ ਦਿਓ।", "ਫਾਇਲ ਕਰਨ ਤੋਂ ਬਾਅਦ ਰਸੀਦ ਜਾਂ ਮੁਫ਼ਤ FIR ਕਾਪੀ ਮੰਗੋ।", "ਸ਼ਾਰੀਰਕ ਜਾਂ ਯੌਨ ਹਿੰਸਾ ਹੋਵੇ ਤਾਂ ਮੈਡੀਕਲ ਮਦਦ ਵਿੱਚ ਦੇਰੀ ਨਾ ਕਰੋ।", "ਕੇਸ-ਵਿਸ਼ੇਸ਼ ਸਲਾਹ ਲਈ ਯੋਗ ਵਕੀਲ ਜਾਂ ਕਾਨੂੰਨੀ ਸਹਾਇਤਾ ਅਥਾਰਟੀ ਨਾਲ ਸੰਪਰਕ ਕਰੋ।"],
            "donts": ["ਸੁਨੇਹੇ, ਤਸਵੀਰਾਂ, ਕਾਲ ਲਾਗ, ਈਮੇਲ ਜਾਂ ਡਿਵਾਈਸ ਡੇਟਾ ਨਾ ਮਿਟਾਓ।", "ਆਰੋਪੀ ਦਾ ਇਕੱਲੇ ਸਾਹਮਣਾ ਨਾ ਕਰੋ।", "ਸੰਵੇਦਨਸ਼ੀਲ ਨਿੱਜੀ ਤਸਵੀਰਾਂ ਜਨਤਕ ਤੌਰ ਤੇ ਅੱਗੇ ਨਾ ਭੇਜੋ।", "ਦਬਾਅ ਹੇਠ ਖਾਲੀ ਕਾਗਜ਼ ਜਾਂ ਸਮਝੌਤਾ ਦਸਤਾਵੇਜ਼ਾਂ ਤੇ ਦਸਤਖਤ ਨਾ ਕਰੋ।", "ਦੁਹਰਾਈਆਂ ਧਮਕੀਆਂ ਜਾਂ ਪੀਛਾ ਕਰਨ ਨੂੰ ਨਜ਼ਰਅੰਦਾਜ਼ ਨਾ ਕਰੋ।"],
            "actions": ["ਅਸੁਰੱਖਿਅਤ ਹੋਵੇ ਤਾਂ 112 ਤੇ ਕਾਲ ਕਰੋ।", "ਸਬੂਤ ਤੁਰੰਤ ਸੰਭਾਲੋ।", "ਨੇੜਲੇ CCTV ਕੈਮਰੇ ਪਛਾਣੋ।", "ਜਲਦੀ ਸ਼ਿਕਾਇਤ/FIR ਦਾਖਲ ਕਰੋ।"],
            "evidence": ["ਸਕ੍ਰੀਨਸ਼ਾਟ", "ਅਸਲੀ ਡਿਵਾਈਸ", "ਕਾਲ ਲਾਗ", "CCTV ਥਾਂ", "ਗਵਾਹਾਂ ਦੇ ਨਾਮ", "ਧਮਕੀ ਭਰੇ ਸੁਨੇਹੇ"],
            "rights": ["ਸੰਜੋਗਯੋਗ ਅਪਰਾਧਾਂ ਲਈ ਪੁਲਿਸ ਕੋਲ ਜਾਣ ਦਾ ਹੱਕ", "ਮੁਫ਼ਤ FIR ਕਾਪੀ ਦਾ ਹੱਕ", "ਯੋਗ ਹੋਣ ਤੇ ਕਾਨੂੰਨੀ ਸਹਾਇਤਾ ਦਾ ਹੱਕ", "ਪ੍ਰਕਿਰਿਆ ਦੌਰਾਨ ਨਿੱਜਤਾ ਅਤੇ ਇੱਜ਼ਤ ਦਾ ਹੱਕ"],
            "process": "ਪੁਲਿਸ ਸ਼ਿਕਾਇਤ ਲੈਂਦੀ ਹੈ, ਸੰਜੋਗਯੋਗ ਅਪਰਾਧ ਹੋਣ ਤੇ FIR ਦਰਜ ਕਰਦੀ ਹੈ, ਸਬੂਤ ਅਤੇ ਗਵਾਹਾਂ ਦੀ ਜਾਂਚ ਕਰਦੀ ਹੈ ਅਤੇ ਅਦਾਲਤ ਵਿੱਚ ਅੰਤਿਮ ਰਿਪੋਰਟ ਜਾਂ ਚਾਰਜਸ਼ੀਟ ਦਾਖਲ ਕਰਦੀ ਹੈ।",
            "punishment": "ਸਜ਼ਾ ਉੱਪਰ ਦਰਸਾਈਆਂ ਸਾਬਤ ਧਾਰਾਵਾਂ ਅਤੇ ਜਾਂਚ/ਟ੍ਰਾਇਲ ਵਿੱਚ ਸਾਬਤ ਤੱਥਾਂ ਤੇ ਨਿਰਭਰ ਕਰਦੀ ਹੈ।",
            "bail": "ਜ਼ਮਾਨਤ ਧਾਰਾ, ਪਿਛਲਾ ਵਰਤਾਅ, ਗੰਭੀਰਤਾ, ਸਬੂਤ ਅਤੇ ਅਦਾਲਤੀ ਮੁਲਾਂਕਣ ਤੇ ਨਿਰਭਰ ਕਰਦੀ ਹੈ।",
        },
        "ur": {
            "analysis": "بیان کردہ حقائق بھارتی قانون کے تحت {crime} سے متعلق جرائم ظاہر کر سکتے ہیں۔ یہ مقامی تجزیہ صرف پروجیکٹ CSV ڈیٹاسیٹس پر مبنی ہے؛ پولیس یا اہل وکیل سے تصدیق کریں۔",
            "dos": ["فوری خطرہ ہو تو محفوظ جگہ جائیں اور 112 پر کال کریں۔", "اسکرین شاٹس، کال لاگز، URLs، ڈیوائس ڈیٹا اور CCTV مقام کی تفصیلات محفوظ کریں۔", "تاریخ، جگہ، نام، گواہ اور استعمال کیے گئے درست الفاظ کے ساتھ واقعہ وار نوٹ لکھیں۔", "قابل دست اندازی جرم ظاہر ہو تو قریبی پولیس اسٹیشن میں FIR/شکایت درج کرائیں۔", "درج کرنے کے بعد رسید یا مفت FIR کاپی طلب کریں۔", "جسمانی یا جنسی تشدد ہو تو طبی امداد میں تاخیر نہ کریں۔", "کیس کے مخصوص مشورے کے لیے اہل وکیل یا قانونی امداد اتھارٹی سے رابطہ کریں۔"],
            "donts": ["پیغامات، تصاویر، کال لاگز، ای میلز یا ڈیوائس ڈیٹا حذف نہ کریں۔", "ملزم کا اکیلے سامنا نہ کریں۔", "حساس نجی تصاویر عوامی طور پر آگے نہ بھیجیں۔", "دباؤ میں خالی کاغذات یا سمجھوتے کے دستاویزات پر دستخط نہ کریں۔", "بار بار دھمکی یا پیچھا کرنے کو نظرانداز نہ کریں۔"],
            "actions": ["غیر محفوظ ہوں تو 112 پر کال کریں۔", "ثبوت فوراً محفوظ کریں۔", "قریبی CCTV کیمروں کی نشاندہی کریں۔", "جلد شکایت/FIR درج کریں۔"],
            "evidence": ["اسکرین شاٹس", "اصل ڈیوائس", "کال لاگز", "CCTV مقام", "گواہوں کے نام", "دھمکی آمیز پیغامات"],
            "rights": ["قابل دست اندازی جرائم میں پولیس سے رجوع کرنے کا حق", "مفت FIR کاپی کا حق", "اہلیت ہو تو قانونی امداد کا حق", "عمل کے دوران رازداری اور وقار کا حق"],
            "process": "پولیس شکایت وصول کرتی ہے، قابل دست اندازی جرم ہو تو FIR درج کرتی ہے، ثبوت اور گواہوں کی تفتیش کرتی ہے اور عدالت میں حتمی رپورٹ یا چارج شیٹ داخل کرتی ہے۔",
            "punishment": "سزا اوپر درج ثابت شدہ دفعات اور تفتیش/مقدمے میں ثابت حقائق پر منحصر ہے۔",
            "bail": "ضمانت متعلقہ دفعہ، سابقہ رویہ، سنگینی، ثبوت اور عدالت کے جائزے پر منحصر ہے۔",
        },
    }

    def detect_language(self, text: str) -> str:
        script_language = self.detect_language_by_script(text)
        if script_language != "en":
            return script_language
        if detect is None:
            return "en"
        try:
            lang = detect(text)
            return lang if lang in self.SUPPORTED_LANGUAGES else script_language
        except Exception:
            return script_language

    def detect_language_by_script(self, text: str) -> str:
        counts = {}
        for char in text or "":
            for lang, start, end in self.SCRIPT_LANGUAGE_RANGES:
                if start <= char <= end:
                    counts[lang] = counts.get(lang, 0) + 1
                    break
        if not counts:
            return "en"
        return max(counts.items(), key=lambda item: item[1])[0]

    def response_language(self, text: str, requested: str | None) -> str:
        requested = (requested or "").strip().lower()
        if requested in self.SUPPORTED_LANGUAGES and requested != "en":
            return requested
        detected = self.detect_language(text)
        return detected if detected in self.SUPPORTED_LANGUAGES else "en"

    def _translate(self, text: str, source: str, target: str) -> str:
        if not text or source == target:
            return text
        if GoogleTranslator is None:
            raise TranslationError("deep_translator is not installed")
        last_error: Exception | None = None
        for attempt in range(3):
            try:
                return GoogleTranslator(source=source, target=target).translate(text)
            except Exception as exc:
                last_error = exc
                time.sleep(2**attempt)
        raise TranslationError(f"Translation failed from {source} to {target}: {last_error}")

    def translate_to_english(self, text: str, source: str) -> str:
        return self._translate(text, source, "en")

    def translate_from_english(self, text: str, target: str) -> str:
        return self._translate(text, "en", target)

    def translate_list(self, items: List[str], target: str) -> List[str]:
        translated = []
        for item in items:
            translated.append(self.safe_translate_from_english(item, target))
        return translated

    def translate_many_from_english(self, texts: List[str], target: str) -> dict[str, str]:
        unique = []
        seen = set()
        translated = {}
        for text in texts:
            value = str(text or "")
            if not value or value in seen:
                continue
            seen.add(value)
            if target == "hi" and value in self.HINDI_FALLBACK:
                translated[value] = self.HINDI_FALLBACK[value]
            elif value in self.CRIME_FALLBACKS.get(target, {}):
                translated[value] = self.CRIME_FALLBACKS[target][value]
            else:
                unique.append(value)
        if not unique:
            return translated
        if GoogleTranslator is None:
            for value in unique:
                translated[value] = self._hindi_fallback_text(value) if target == "hi" else value
            return translated
        try:
            results = GoogleTranslator(source="en", target=target).translate_batch(unique)
            for source, result in zip(unique, results):
                translated[source] = result or source
        except Exception:
            for value in unique:
                try:
                    translated[value] = self.translate_from_english(value, target)
                except Exception:
                    if target == "hi":
                        translated[value] = self._hindi_fallback_text(value)
                    else:
                        translated[value] = self.CRIME_FALLBACKS.get(target, {}).get(value, value)
        return translated

    def offline_response_update(self, response: AnalyzeResponse, target: str) -> dict:
        if target == "hi":
            crime = self.CRIME_FALLBACKS.get("hi", {}).get(response.crime_type, response.crime_type)
            return {
                "crime_type": crime,
                "legal_analysis": self._hindi_fallback_text(response.legal_analysis),
                "dos": [
                    "यदि तत्काल खतरा हो तो सुरक्षित स्थान पर जाएं और 112 पर कॉल करें।",
                    "घटना से जुड़े संदेश, फोटो, कॉल लॉग, CCTV स्थान और दस्तावेज सुरक्षित रखें।",
                    "तारीख, समय, स्थान, नाम, गवाह और बोले गए शब्दों के साथ घटनाक्रम लिखें।",
                    "संज्ञेय अपराध दिखने पर नजदीकी पुलिस स्टेशन में FIR/शिकायत दें।",
                    "शिकायत के बाद पावती या FIR की मुफ्त कॉपी मांगें।",
                    "चोट या यौन हिंसा हो तो तुरंत मेडिकल सहायता लें।",
                    "मामले के अनुसार योग्य वकील या विधिक सेवा प्राधिकरण से सलाह लें।",
                ],
                "donts": [
                    "संदेश, फोटो, कॉल लॉग, ईमेल या डिवाइस डेटा डिलीट न करें।",
                    "आरोपी का अकेले सामना न करें।",
                    "संवेदनशील निजी फोटो या जानकारी सार्वजनिक रूप से साझा न करें।",
                    "दबाव में खाली कागज या समझौता दस्तावेज पर हस्ताक्षर न करें।",
                    "बार-बार मिल रही धमकी, पीछा करने या हिंसा को नजरअंदाज न करें।",
                ],
                "time_sensitive_actions": [
                    "असुरक्षित महसूस हो तो 112 पर कॉल करें।",
                    "सबूत तुरंत सुरक्षित रखें।",
                    "नजदीकी CCTV कैमरों और गवाहों की जानकारी नोट करें।",
                    "जल्द से जल्द शिकायत/FIR दर्ज कराएं।",
                ],
                "evidence_to_preserve": [
                    "स्क्रीनशॉट और चैट",
                    "मूल डिवाइस और कॉल लॉग",
                    "CCTV स्थान",
                    "गवाहों के नाम",
                    "मेडिकल रिकॉर्ड",
                    "धमकी या लेन-देन से जुड़े दस्तावेज",
                ],
                "applicable_rights": [
                    "संज्ञेय अपराध में पुलिस से संपर्क करने का अधिकार",
                    "FIR की मुफ्त कॉपी पाने का अधिकार",
                    "पात्रता होने पर मुफ्त कानूनी सहायता का अधिकार",
                    "प्रक्रिया के दौरान गोपनीयता और गरिमा का अधिकार",
                ],
                "expected_process": "पुलिस शिकायत स्वीकार करती है, संज्ञेय अपराध होने पर FIR दर्ज करती है, सबूत और गवाहों की जांच करती है, और अदालत में अंतिम रिपोर्ट या चार्जशीट दाखिल करती है।",
                "typical_punishment": "सजा लागू धाराओं और जांच/ट्रायल में साबित तथ्यों पर निर्भर करती है।",
                "bail_information": "जमानत संबंधित धारा, अपराध की गंभीरता, सबूत और अदालत के मूल्यांकन पर निर्भर करती है।",
            }
        pack = self.OFFLINE_RESPONSE_PACKS.get(target)
        if not pack:
            return {}
        crime = self.CRIME_FALLBACKS.get(target, {}).get(response.crime_type, response.crime_type)
        return {
            "crime_type": crime,
            "legal_analysis": pack["analysis"].format(crime=crime),
            "dos": pack["dos"],
            "donts": pack["donts"],
            "time_sensitive_actions": pack["actions"],
            "evidence_to_preserve": pack["evidence"],
            "applicable_rights": pack["rights"],
            "expected_process": pack["process"],
            "typical_punishment": pack["punishment"],
            "bail_information": pack["bail"],
        }

    def safe_translate_from_english(self, text: str, target: str) -> str:
        if not text or target == "en":
            return text
        if target == "hi" and text in self.HINDI_FALLBACK:
            return self.HINDI_FALLBACK[text]
        try:
            return self.translate_from_english(text, target)
        except TranslationError:
            if target == "hi":
                return self._hindi_fallback_text(text)
            return text

    def _hindi_fallback_text(self, text: str) -> str:
        if text in self.HINDI_FALLBACK:
            return self.HINDI_FALLBACK[text]
        if text.startswith("The described facts may disclose ") and " related offences under Indian law." in text:
            crime = text.removeprefix("The described facts may disclose ").split(" related offences under Indian law.", 1)[0]
            translated_crime = self.HINDI_FALLBACK.get(crime.title(), crime)
            return (
                f"बताए गए तथ्यों से भारतीय कानून के तहत {translated_crime} से जुड़े अपराध बन सकते हैं। "
                "यह स्थानीय विश्लेषण केवल प्रोजेक्ट CSV डेटासेट पर आधारित है और इसे पुलिस या योग्य वकील से सत्यापित करना चाहिए।"
            )
        if text.startswith("The description does not strongly match"):
            return "विवरण स्थानीय अपराध पैटर्न से मजबूत रूप से मेल नहीं खाता। यदि कोई खतरा या नुकसान है तो सबूत सुरक्षित रखें और पुलिस या योग्य वकील से संपर्क करें।"
        return text

    def translate_response(self, response: AnalyzeResponse, target: str) -> AnalyzeResponse:
        if target == "en" or target not in self.SUPPORTED_LANGUAGES:
            return response
        if target == "hi" or target in self.OFFLINE_RESPONSE_PACKS:
            return response.model_copy(update=self.offline_response_update(response, target))
        texts = [
            response.crime_type,
            response.legal_analysis,
            *response.ipc_descriptions,
            *response.dos,
            *response.donts,
            *response.time_sensitive_actions,
            *response.evidence_to_preserve,
            *response.applicable_rights,
            response.expected_process,
            response.typical_punishment,
            response.bail_information,
        ]
        for case in response.similar_cases:
            texts.extend([case.crime_type, case.summary, case.outcome, case.significance])
        translated = self.translate_many_from_english(texts, target)

        def tr(value: str) -> str:
            return translated.get(str(value or ""), str(value or ""))

        translated_cases = []
        for case in response.similar_cases:
            translated_cases.append(CaseResult(
                **{
                    **case.model_dump(),
                    "crime_type": tr(case.crime_type),
                    "summary": tr(case.summary),
                    "outcome": tr(case.outcome),
                    "significance": tr(case.significance),
                }
            ))
        update = {
            "crime_type": tr(response.crime_type),
            "ipc_descriptions": [tr(item) for item in response.ipc_descriptions],
            "legal_analysis": tr(response.legal_analysis),
            "similar_cases": translated_cases,
            "dos": [tr(item) for item in response.dos],
            "donts": [tr(item) for item in response.donts],
            "time_sensitive_actions": [tr(item) for item in response.time_sensitive_actions],
            "evidence_to_preserve": [tr(item) for item in response.evidence_to_preserve],
            "applicable_rights": [tr(item) for item in response.applicable_rights],
            "expected_process": tr(response.expected_process),
            "typical_punishment": tr(response.typical_punishment),
            "bail_information": tr(response.bail_information),
        }
        if (
            update["legal_analysis"] == response.legal_analysis
            or (response.dos and update["dos"] and update["dos"][0] == response.dos[0])
        ) and (target == "hi" or target in self.OFFLINE_RESPONSE_PACKS):
            update.update(self.offline_response_update(response, target))
        return response.model_copy(update=update)
