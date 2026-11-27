import os, re, sqlite3, secrets, hashlib, smtplib, ssl, time, urllib.request, urllib.parse, base64, json, csv, io
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from functools import wraps
from flask import Flask, request, jsonify, session, render_template
from werkzeug.security import generate_password_hash, check_password_hash

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

try:
    from authlib.integrations.flask_client import OAuth
except ImportError:
    OAuth = None

ROOT = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.getenv("DATABASE_PATH", os.path.join(ROOT, "vanaveda.db"))
app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "CHANGE_THIS_TO_A_LONG_RANDOM_SECRET")
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.getenv("COOKIE_SECURE", "0") == "1",
    PERMANENT_SESSION_LIFETIME=timedelta(days=7)
)

def db():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with db() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS users(
          id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT UNIQUE NOT NULL,
          name TEXT NOT NULL DEFAULT '', password_hash TEXT, google_sub TEXT UNIQUE,
          created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS otp_codes(
          id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT NOT NULL, code_hash TEXT NOT NULL,
          expires_at INTEGER NOT NULL, attempts INTEGER NOT NULL DEFAULT 0,
          created_at INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS profiles(
          user_id INTEGER PRIMARY KEY, age INTEGER, preferred_language TEXT DEFAULT 'en',
          city TEXT, updated_at TEXT, FOREIGN KEY(user_id) REFERENCES users(id)
        );
        CREATE TABLE IF NOT EXISTS search_history(
          id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
          query TEXT NOT NULL, searched_at TEXT NOT NULL,
          FOREIGN KEY(user_id) REFERENCES users(id)
        );
        CREATE TABLE IF NOT EXISTS custom_conditions(
          id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL UNIQUE,
          created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS custom_plants(
          id INTEGER PRIMARY KEY AUTOINCREMENT, leaf TEXT NOT NULL,
          scientific TEXT NOT NULL DEFAULT '', image TEXT NOT NULL DEFAULT '',
          topics TEXT NOT NULL, usage TEXT NOT NULL, safety TEXT NOT NULL,
          created_at TEXT NOT NULL
        );
        """)
        cols = [r[1] for r in con.execute("PRAGMA table_info(users)").fetchall()]
        if "phone" not in cols:
            con.execute("ALTER TABLE users ADD COLUMN phone TEXT")

# Starter evidence-aware catalogue from the supplied HTML. Traditional-use notes are not proof of treatment.
PLANTS = [
 {"leaf":"Tulsi (Holy Basil)","scientific":"Ocimum tenuiflorum","image":"https://commons.wikimedia.org/wiki/Special:FilePath/Ocimum_tenuiflorum1.jpg","topics":["cough","cold","fever","sore throat","bronchitis","low blood pressure","low bp"],"usage":"Traditional-use information only. This preparation has not been clinically validated as a treatment for cough, cold, fever, sore throat, bronchitis or low blood pressure.","preparation":"User-submitted traditional preparation note (unverified): Boil 5–6 fresh leaves in a cup of water for 5 minutes. Strain and drink as tea 2–3 times daily. Add honey if desired. This is displayed for cultural/educational reference only; the frequency and safety have not been established by this project or a laboratory.","safety":"This is not a medically validated dose or treatment. Do not use Tulsi tea to treat low blood pressure or delay medical care. Ask a qualified clinician or pharmacist before use, especially during pregnancy, breastfeeding, in children, or when taking medicines. Stop if an adverse reaction occurs."},
 {"leaf":"Neem","scientific":"Azadirachta indica","image":"https://commons.wikimedia.org/wiki/Special:FilePath/Azadirachta_indica_leaves.jpg","topics":["skin infection","wounds","acne","fungal infection","scabies"],"usage":"The supplied page describes traditional external use. Evidence and suitability vary by condition and preparation.","safety":"Do not ingest neem oil. Avoid self-treating infections; seek medical advice, especially for spreading redness, fever, or wounds."},
 {"leaf":"Mulberry","scientific":"Morus alba","image":"https://commons.wikimedia.org/wiki/Special:FilePath/Morus_alba_leaf.jpg","topics":["diarrhea","dysentery","loose motion"],"usage":"Traditional-use topic only; no dosage recommendation is provided.","safety":"Oral rehydration is important for diarrhoea. Seek care for blood in stool, dehydration, severe pain, fever, or symptoms in infants."},
 {"leaf":"Giloy (Guduchi)","scientific":"Tinospora cordifolia","image":"https://commons.wikimedia.org/wiki/Special:FilePath/Tinospora_cordifolia.jpg","topics":["jaundice","liver problem","fever","immunity"],"usage":"Traditional-use topic only. No self-treatment instructions are provided.","safety":"Giloy has been associated with liver injury. Do not use to treat jaundice or liver disease; obtain medical assessment."},
 {"leaf":"Malabar Nut (Vasaka)","scientific":"Justicia adhatoda","image":"https://commons.wikimedia.org/wiki/Special:FilePath/Adhatoda_vasica.jpg","topics":["cough","asthma","bronchitis","congestion"],"usage":"Traditional-use topic only; it is not a proven asthma treatment.","safety":"Asthma can become life-threatening. Follow the prescribed inhaler/action plan and seek urgent care for breathing difficulty."},
 {"leaf":"Wild Mint (Pudina)","scientific":"Mentha arvensis","image":"https://commons.wikimedia.org/wiki/Special:FilePath/Mentha_arvensis.jpg","topics":["stomach pain","gas","indigestion","bloating","nausea"],"usage":"Mint is commonly used as a food or tea; this does not establish treatment efficacy.","safety":"May worsen reflux in some people. Persistent or severe abdominal pain needs medical evaluation."},
 {"leaf":"Moringa (Drumstick)","scientific":"Moringa oleifera","image":"https://commons.wikimedia.org/wiki/Special:FilePath/Moringa_oleifera_leaves.jpg","topics":["malnutrition","anemia","weakness","joint pain","inflammation"],"usage":"Moringa leaves are used as food. They do not replace evaluation or treatment of anaemia or malnutrition.","safety":"Avoid concentrated extracts without professional advice, especially during pregnancy or when taking medicines."},
 {"leaf":"Guava","scientific":"Psidium guajava","image":"https://commons.wikimedia.org/wiki/Special:FilePath/Guava_leaves.jpg","topics":["diarrhea","dysentery","stomach upset","toothache"],"usage":"Traditional-use topic only; not a substitute for oral rehydration or dental care.","safety":"Seek care for dehydration, blood in stool, fever, or persistent symptoms. Toothache may indicate infection."},
 {"leaf":"Bael (Stone Apple)","scientific":"Aegle marmelos","image":"https://commons.wikimedia.org/wiki/Special:FilePath/Aegle_marmelos_leaves.jpg","topics":["diarrhea","dysentery","constipation","stomach pain"],"usage":"Traditional-use topic only; reliable dose and effectiveness are not established here.","safety":"Avoid self-treatment of severe or persistent bowel symptoms; seek clinician advice."},
 {"leaf":"Lemongrass","scientific":"Cymbopogon citratus","image":"https://commons.wikimedia.org/wiki/Special:FilePath/Cymbopogon_citratus.jpg","topics":["fever","anxiety","sleep problem","stomach pain","cold"],"usage":"Commonly consumed as tea or food; not a treatment for fever or anxiety disorders.","safety":"Avoid concentrated preparations without medical advice, particularly during pregnancy or with medicines."},
 {"leaf":"Papaya","scientific":"Carica papaya","image":"https://commons.wikimedia.org/wiki/Special:FilePath/Carica_papaya_leaves.jpg","topics":["dengue","fever","platelet low","digestion","piles","hemorrhoids","haemorrhoids"],"usage":"Papaya leaf is sometimes promoted for dengue, but evidence is insufficient to recommend it as treatment.","safety":"Dengue requires medical monitoring. Do not delay care or rely on papaya leaf products."},
 {"leaf":"Curry Leaf","scientific":"Murraya koenigii","image":"https://commons.wikimedia.org/wiki/Special:FilePath/Murraya_koenigii.jpg","topics":["diabetes","hair loss","nausea","digestion","cholesterol"],"usage":"Curry leaves are food; they are not a replacement for diabetes or cholesterol treatment.","safety":"Discuss concentrated products with a clinician, especially when taking glucose-lowering medicines."},
 {"leaf":"Betel Leaf (Paan)","scientific":"Piper betle","image":"https://commons.wikimedia.org/wiki/Special:FilePath/Piper_betle.jpg","topics":["cough","cold","headache","wounds","bad breath"],"usage":"Traditional-use topic only. Do not apply unsterile preparations to wounds.","safety":"Avoid betel quid with areca nut or tobacco; these are associated with oral cancer."},
 {"leaf":"Aloe Vera","scientific":"Aloe vera","image":"https://commons.wikimedia.org/wiki/Special:FilePath/Aloe_vera.jpg","topics":["burn","skin irritation","wound","sunburn","constipation","mental depression","depression","low mood"],"usage":"Aloe gel may soothe some minor skin irritation, but do not apply to serious burns or deep wounds.","safety":"Do not ingest aloe latex. Serious burns, infected wounds, or worsening symptoms need medical care."},
 {"leaf":"Soursop (Graviola)","scientific":"Annona muricata","image":"https://commons.wikimedia.org/wiki/Special:FilePath/Annona_muricata_leaves.jpg","topics":["inflammation","sleep problem","fever","joint pain"],"usage":"No medicinal preparation is recommended by this application.","safety":"Do not use as a cancer treatment. Concentrated or prolonged use may carry neurological risks."}
]

# Additional botanical profiles requested for migraine, leg pain and wider discovery.
PLANTS += [
 {"leaf":"Ginger (Adrak)","scientific":"Zingiber officinale","image":"https://commons.wikimedia.org/wiki/Special:FilePath/Zingiber_officinale_plant.jpg","topics":["migraine","headache","nausea","indigestion","joint pain","muscle pain","leg pain"],"usage":"Ginger is used as a culinary spice and in traditional preparations. It has been studied for nausea and headache, but this entry is not a treatment recommendation.","safety":"May cause heartburn and can interact with blood-thinning medicines. Ask a clinician before using concentrated supplements."},
 {"leaf":"Turmeric (Haldi)","scientific":"Curcuma longa","image":"https://commons.wikimedia.org/wiki/Special:FilePath/Curcuma_longa.jpg","topics":["leg pain","muscle pain","joint pain","arthritis","inflammation","knee pain","back pain"],"usage":"Turmeric is widely used as food and in Ayurveda. Food use is different from concentrated curcumin supplements; benefit for pain is not established by this app.","safety":"Concentrated products may interact with medicines and may be unsuitable with gallbladder or bleeding disorders. Seek advice before use."},
 {"leaf":"Brahmi","scientific":"Bacopa monnieri","image":"https://commons.wikimedia.org/wiki/Special:FilePath/Bacopa_monnieri.jpg","topics":["migraine","headache","stress","memory","anxiety","sleep problems"],"usage":"Brahmi has a history of traditional use. There is not enough reliable evidence here to recommend it for migraine or other neurological conditions.","safety":"May cause digestive effects and interact with medicines. Do not use it instead of prescribed migraine treatment."},
 {"leaf":"Ashwagandha","scientific":"Withania somnifera","image":"https://commons.wikimedia.org/wiki/Special:FilePath/Withania_somnifera.jpg","topics":["leg pain","muscle pain","stress","sleep problems","joint pain","weakness"],"usage":"Ashwagandha is used in some Ayurvedic preparations. This listing does not establish that it treats pain, stress or sleep disorders.","safety":"Can affect the liver and thyroid and may interact with medicines. Avoid during pregnancy; consult a clinician before use."},
 {"leaf":"Bala","scientific":"Sida cordifolia","image":"https://commons.wikimedia.org/wiki/Special:FilePath/Sida_cordifolia.jpg","topics":["leg pain","muscle pain","weakness","joint pain"],"usage":"Bala is described in traditional Ayurveda for strength and musculoskeletal wellness; clinical benefit is not established here.","safety":"Some Sida products may contain stimulant alkaloids and can affect heart rate or blood pressure. Do not self-medicate."},
 {"leaf":"Nirgundi","scientific":"Vitex negundo","image":"https://commons.wikimedia.org/wiki/Special:FilePath/Vitex_negundo.jpg","topics":["leg pain","joint pain","muscle pain","swelling","back pain"],"usage":"Nirgundi leaves and oils have traditional external-use associations for aches. This is not proof of pain relief or a recommendation to apply it.","safety":"Skin irritation or allergy is possible. Avoid broken skin and seek assessment for unexplained or persistent leg pain."},
 {"leaf":"Shallaki (Indian Frankincense)","scientific":"Boswellia serrata","image":"https://commons.wikimedia.org/wiki/Special:FilePath/Boswellia_serrata.jpg","topics":["leg pain","joint pain","arthritis","knee pain","inflammation"],"usage":"Boswellia resin is used in some traditional products and studied for joint symptoms; evidence varies and it is not a proven cure.","safety":"May cause stomach upset or interact with medicines. Discuss supplements with a qualified clinician."},
 {"leaf":"Jatamansi","scientific":"Nardostachys jatamansi","image":"https://commons.wikimedia.org/wiki/Special:FilePath/Nardostachys_jatamansi.jpg","topics":["migraine","headache","stress","sleep problems"],"usage":"Jatamansi has traditional Ayurvedic uses. Reliable evidence for migraine treatment is insufficient; no dose is provided.","safety":"Product quality and safety can vary. Avoid self-treatment, especially during pregnancy or when taking sedatives."},
 {"leaf":"Arjuna","scientific":"Terminalia arjuna","image":"https://commons.wikimedia.org/wiki/Special:FilePath/Terminalia_arjuna.jpg","topics":["heart health","high blood pressure","cholesterol"],"usage":"Arjuna bark is used in traditional formulations for heart health, but it is not a substitute for cardiovascular treatment.","safety":"May interact with heart and blood-pressure medicines. Chest pain, breathlessness or fainting needs urgent medical care."},
 {"leaf":"Amla (Indian Gooseberry)","scientific":"Phyllanthus emblica","image":"https://commons.wikimedia.org/wiki/Special:FilePath/Phyllanthus_emblica.jpg","topics":["digestion","hair health","weakness","nutrition","constipation"],"usage":"Amla is commonly eaten as food and used in Ayurveda. Food use should not be confused with treatment of disease.","safety":"Concentrated products may interact with blood-sugar or blood-thinning medicines."},
 {"leaf":"Triphala ingredients (Haritaki)","scientific":"Terminalia chebula","image":"https://commons.wikimedia.org/wiki/Special:FilePath/Terminalia_chebula.jpg","topics":["constipation","digestion","bloating"],"usage":"Haritaki is one of the three fruits used in Triphala, a traditional Ayurvedic formulation. Effectiveness and product quality vary.","safety":"May cause loose stools and interact with medicines. Avoid use in children or during pregnancy unless advised by a clinician."},
 {"leaf":"Shatavari","scientific":"Asparagus racemosus","image":"https://commons.wikimedia.org/wiki/Special:FilePath/Asparagus_racemosus.jpg","topics":["digestive health","women health","menopause"],"usage":"Shatavari is used in traditional Ayurveda. This entry does not establish effectiveness for hormonal or reproductive conditions.","safety":"Avoid self-treatment during pregnancy, breastfeeding or with hormone-sensitive conditions; seek professional advice."}
]


# Additional plant knowledge profiles. These are educational associations, not treatment advice.
PLANTS += [
 {"leaf":"Peppermint","scientific":"Mentha × piperita","image":"https://commons.wikimedia.org/wiki/Special:FilePath/Mentha_x_piperita.jpg","topics":["headache","migraine","nausea","indigestion","muscle pain"],"usage":"Peppermint is used as a culinary herb. Some topical products have been studied for tension-type headache, but this does not establish that the plant treats migraine.","safety":"Essential oils are concentrated and can irritate skin or eyes. Do not apply near the face of children or ingest essential oil."},
 {"leaf":"Feverfew","scientific":"Tanacetum parthenium","image":"https://commons.wikimedia.org/wiki/Special:FilePath/Tanacetum_parthenium.jpg","topics":["migraine","headache","fever"],"usage":"Feverfew has been studied for migraine prevention, but research findings are mixed. This listing is not a recommendation to take it.","safety":"May cause mouth ulcers, allergy and interactions, including with blood thinners. Avoid during pregnancy and consult a clinician."},
 {"leaf":"Lavender","scientific":"Lavandula angustifolia","image":"https://commons.wikimedia.org/wiki/Special:FilePath/Lavandula_angustifolia.jpg","topics":["headache","migraine","stress","sleep problems"],"usage":"Lavender is used in fragrance and traditional relaxation practices. Evidence for migraine benefit is limited.","safety":"Essential oil may cause skin irritation or allergy. Do not ingest essential oil; seek care for severe headache."},
 {"leaf":"Ashoka (Saraca)","scientific":"Saraca asoca","image":"https://commons.wikimedia.org/wiki/Special:FilePath/Saraca_asoca.jpg","topics":["women health","menstrual pain"],"usage":"Ashoka is used in some traditional Ayurvedic formulations. This entry does not establish efficacy for reproductive or menstrual conditions.","safety":"Avoid self-medication, especially during pregnancy or when taking medicines. Seek medical assessment for severe pain or heavy bleeding."},
 {"leaf":"Castor Plant","scientific":"Ricinus communis","image":"https://commons.wikimedia.org/wiki/Special:FilePath/Ricinus_communis.jpg","topics":["joint pain","muscle pain","leg pain"],"usage":"Castor oil has traditional external-use associations. The seeds are highly toxic and this app does not recommend using the plant or homemade preparations.","safety":"Never ingest castor seeds or homemade extracts. Avoid applying products to broken skin; discuss any topical product with a clinician."},
 {"leaf":"Fenugreek (Methi)","scientific":"Trigonella foenum-graecum","image":"https://commons.wikimedia.org/wiki/Special:FilePath/Trigonella_foenum-graecum.jpg","topics":["joint pain","inflammation","digestion","diabetes"],"usage":"Fenugreek is commonly used as food and in traditional preparations. Food use is not a treatment for diabetes or pain.","safety":"May lower blood sugar and interact with medicines; avoid medicinal doses during pregnancy unless prescribed."},
 {"leaf":"Garlic","scientific":"Allium sativum","image":"https://commons.wikimedia.org/wiki/Special:FilePath/Allium_sativum.jpg","topics":["high cholesterol","blood pressure","cold","inflammation"],"usage":"Garlic is a common food. Evidence for supplements varies and it should not replace prescribed cardiovascular treatment.","safety":"Concentrated supplements may increase bleeding risk and interact with anticoagulants or surgery."},
 {"leaf":"Licorice (Yashtimadhu)","scientific":"Glycyrrhiza glabra","image":"https://commons.wikimedia.org/wiki/Special:FilePath/Glycyrrhiza_glabra.jpg","topics":["sore throat","cough","indigestion"],"usage":"Licorice is used in traditional preparations and foods. This is not a recommendation for treating respiratory or digestive disease.","safety":"Glycyrrhizin-containing licorice can raise blood pressure, lower potassium and interact with medicines. Avoid unsupervised use."},
 {"leaf":"Shunthi (Dry Ginger)","scientific":"Zingiber officinale","image":"https://commons.wikimedia.org/wiki/Special:FilePath/Zingiber_officinale.jpg","topics":["migraine","headache","nausea","leg pain","muscle pain"],"usage":"Dry ginger is used in Ayurveda and cooking. It may be discussed as a traditional ingredient, not a proven treatment for migraine or leg pain.","safety":"May cause heartburn and interact with blood-thinning medicines. Ask a clinician before using concentrated formulations."},
 {"leaf":"Rasna","scientific":"Pluchea lanceolata","image":"https://commons.wikimedia.org/wiki/Special:FilePath/Pluchea_lanceolata.jpg","topics":["leg pain","joint pain","muscle pain","arthritis"],"usage":"Rasna is used in some traditional Ayurvedic musculoskeletal formulations. Clinical benefit is not established by this app.","safety":"Plant identity and product quality can vary. Do not self-prescribe or delay assessment of unexplained leg pain."}
]


# Requested Vana Veda additions (educational traditional-use associations only).
PLANTS += [
 {"leaf":"Leucas aspera (Thumbai)","scientific":"Leucas aspera","image":"https://commons.wikimedia.org/wiki/Special:FilePath/Leucas_aspera.jpg","topics":["sinusitis","sinusitis symptoms","sinus congestion"],"usage":"Leucas aspera has traditional-use associations in parts of South Asia. There is not enough reliable clinical evidence to recommend it for sinusitis.","safety":"Do not put plant juice, oils or homemade preparations into the nose. Persistent sinus symptoms, high fever, facial swelling or severe headache need medical assessment."},
 {"leaf":"Radish","scientific":"Raphanus sativus","image":"https://commons.wikimedia.org/wiki/Special:FilePath/Raphanus_sativus.jpg","topics":["piles","hemorrhoids","haemorrhoids"],"usage":"Radish is a food. Eating vegetables and fibre may support bowel regularity, but radish does not cure piles.","safety":"Seek medical advice for rectal bleeding, severe pain, a lump, or persistent symptoms. Do not delay evaluation because bleeding may have other causes."},
 {"leaf":"Jasmine","scientific":"Jasminum sambac","image":"https://commons.wikimedia.org/wiki/Special:FilePath/Jasminum_sambac.jpg","topics":["mental depression","depression","low mood","stress"],"usage":"Jasmine is used traditionally in fragrance and relaxation practices; it is not an established treatment for depression.","safety":"Depression deserves professional support. Do not ingest essential oils or use jasmine instead of prescribed care. If there is immediate risk of self-harm, contact local emergency services or a crisis service."},
 {"leaf":"Lemon","scientific":"Citrus limon","image":"https://commons.wikimedia.org/wiki/Special:FilePath/Citrus_limon.jpg","topics":["bad breath","halitosis"],"usage":"Lemon is a food, but acidic lemon juice is not a proven remedy for bad breath and frequent exposure can damage tooth enamel.","safety":"Do not rub lemon on teeth or gums. Persistent bad breath may be related to dental or medical issues; see a dentist for ongoing symptoms."}
]

AYURVEDIC_MEDICINES = {
 "migraine": [
  {"name":"Brahmi-based preparations","traditional_use":"Used traditionally in some formulations for mental well-being; not a proven migraine treatment.","caution":"Do not replace prescribed migraine medicines. Check interactions and product quality with a qualified clinician."},
  {"name":"Jatamansi-based preparations","traditional_use":"Traditional calming-use association; evidence for migraine relief is insufficient.","caution":"May interact with sedating medicines. Avoid self-prescribing."},
  {"name":"Ginger preparations","traditional_use":"Ginger is traditionally used for nausea and has been studied in headache contexts; results are not a guarantee.","caution":"Check with a clinician if you take blood thinners or have reflux."}],
 "headache": [
  {"name":"Ginger-based traditional preparations","traditional_use":"Ginger is used in traditional food and herbal preparations and has been studied for nausea associated with headache; this is not a proven headache treatment.","caution":"May cause reflux and interact with blood-thinning medicines. Seek medical advice for frequent or severe headaches."}],
 "leg pain": [
  {"name":"Mahanarayan Taila","traditional_use":"A traditional external massage oil used in Ayurveda for aches and stiffness.","caution":"Evidence is limited; avoid on broken or irritated skin. Massage is not suitable for a swollen, hot or possibly clotted leg."},
  {"name":"Dashamoola preparations","traditional_use":"A classical group of ten roots used in some Ayurvedic formulations for musculoskeletal complaints.","caution":"Oral formulations vary; do not self-dose. Check ingredients, interactions and quality with a qualified practitioner."},
  {"name":"Yogaraja Guggulu","traditional_use":"A traditional formulation used for joint and musculoskeletal complaints.","caution":"May interact with medicines and may not be suitable for everyone; clinician review is essential."},
  {"name":"Shallaki (Boswellia) preparations","traditional_use":"Used in some products for joint discomfort; evidence is mixed and does not establish treatment for leg pain.","caution":"Check for interactions and do not delay diagnosis of persistent pain."}]
}

# Directory is deliberately a broad starter index, not a claim to contain every disease.
CONDITIONS = sorted(set("""acne allergic rhinitis allergies alzheimer disease anemia angina anxiety arthritis asthma autism back pain bacterial infection baldness bed sores bipolar disorder bladder infection blood pressure blurred vision bronchitis burns cancer cataract chickenpox cholera chronic kidney disease cirrhosis cold common cold conjunctivitis constipation coronary artery disease covid-19 dandruff dementia dengue depression diabetes diarrhea digestive problems eczema endometriosis epilepsy fatty liver disease fever fibromyalgia flu food poisoning fungal infection gas gastritis gastroenteritis glaucoma gout hair loss hay fever headache heart attack heart disease hepatitis herpes high cholesterol high blood pressure hiv hives hormonal imbalance insomnia irritable bowel syndrome jaundice joint pain leg pain leg pains pain in legs calf pain thigh pain knee pain migraine headache tension headache kidney stones leprosy leukemia liver disease lung disease lupus malaria malnutrition measles migraine mouth ulcers multiple sclerosis mumps muscle pain nausea neck pain obesity osteoarthritis osteoporosis ovarian cysts panic attacks parkinson disease piles pneumonia polycystic ovary syndrome psoriasis rabies rash respiratory infection rheumatoid arthritis ringworm scabies sciatica seizures shingles sinusitis skin infection sleep apnea sleep problems sore throat stroke stress sunburn thyroid disease tonsillitis toothache tuberculosis urinary tract infection vitamin deficiency vomiting warts wounds yeast infection""".split()))

def current_user():
    uid = session.get("user_id")
    if not uid: return None
    with db() as con:
        row = con.execute("SELECT id,email,name,phone FROM users WHERE id=?", (uid,)).fetchone()
        if not row: return None
        user = dict(row)
        user["is_admin"] = is_admin_user(user)
        return user

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not current_user(): return jsonify(error="Please sign in first."), 401
        return fn(*args, **kwargs)
    return wrapper

def is_admin_user(user=None):
    user = user or current_user()
    allowed = {x.strip().lower() for x in os.getenv("ADMIN_EMAILS", "").split(",") if x.strip()}
    return bool(user and user.get("email", "").lower() in allowed)

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        user = current_user()
        if not user:
            return jsonify(error="Please sign in first."), 401
        if not is_admin_user(user):
            return jsonify(error="Admin access is not enabled for this account. Add your email to ADMIN_EMAILS in .env."), 403
        return fn(*args, **kwargs)
    return wrapper

def send_otp(email, code):
    host = os.getenv("SMTP_HOST"); user = os.getenv("SMTP_USER"); password = os.getenv("SMTP_PASSWORD")
    port = int(os.getenv("SMTP_PORT", "587"))
    if not all([host, user, password]):
        print(f"[DEV OTP] {email}: {code}")
        return False
    msg = EmailMessage(); msg["Subject"] = "Your Vana Veda verification code"
    msg["From"] = os.getenv("SMTP_FROM", user); msg["To"] = email
    msg.set_content(f"Your Vana Veda OTP is {code}. It expires in 5 minutes. Do not share it.")
    with smtplib.SMTP(host, port, timeout=20) as server:
        server.starttls(context=ssl.create_default_context()); server.login(user, password); server.send_message(msg)
    return True

def send_sms(phone, code):
    sid=os.getenv("TWILIO_ACCOUNT_SID"); token=os.getenv("TWILIO_AUTH_TOKEN"); sender=os.getenv("TWILIO_FROM_NUMBER")
    if not all([sid,token,sender]):
        print(f"[DEV OTP] {phone}: {code}")
        return False
    url=f"https://api.twilio.com/2010-04-01/Accounts/{sid}/Messages.json"
    body=urllib.parse.urlencode({"From":sender,"To":phone,"Body":f"Your Vana Veda verification code is {code}. It expires in 5 minutes."}).encode()
    auth=base64.b64encode(f"{sid}:{token}".encode()).decode()
    req=urllib.request.Request(url,data=body,headers={"Authorization":"Basic "+auth})
    with urllib.request.urlopen(req,timeout=20) as response:
        if response.status not in (200,201): raise RuntimeError("SMS delivery failed")
    return True

@app.post("/api/auth/request-otp")
def request_otp():
    data=request.json or {}; method=data.get("method","email")
    if method == "phone":
        phone=re.sub(r"[\s()-]","",str(data.get("phone","")))
        if not re.fullmatch(r"\+[1-9]\d{7,14}",phone):
            return jsonify(error="Enter phone with country code, e.g. +919876543210."),400
        identifier="phone:"+phone; destination=phone
    else:
        email=str(data.get("email","")).strip().lower()
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+",email): return jsonify(error="Enter a valid email address."),400
        identifier=email; destination=email
    code=f"{secrets.randbelow(1000000):06d}"; now=int(time.time())
    digest=hashlib.sha256((app.secret_key+identifier+code).encode()).hexdigest()
    with db() as con:
        con.execute("DELETE FROM otp_codes WHERE email=? OR expires_at<?",(identifier,now))
        con.execute("INSERT INTO otp_codes(email,code_hash,expires_at,created_at) VALUES(?,?,?,?)",(identifier,digest,now+300,now))
    try: delivered=send_sms(destination,code) if method=="phone" else send_otp(destination,code)
    except Exception:
        app.logger.exception("OTP delivery failed")
        return jsonify(error="Could not deliver OTP. Check your SMS/email provider settings."),500
    channel="phone" if method=="phone" else "email"
    return jsonify(message=(f"OTP sent to your {channel}." if delivered else f"Development mode: OTP generated. Check the Flask terminal for the code."),development_mode=not delivered,method=method,destination=destination)

@app.post("/api/auth/verify-otp")
def verify_otp():
    data=request.json or {}; method=data.get("method","email")
    if method=="phone":
        phone=re.sub(r"[\s()-]","",str(data.get("phone",""))); identifier="phone:"+phone
        if not re.fullmatch(r"\+[1-9]\d{7,14}",phone): return jsonify(error="Invalid phone number."),400
        email_value=None
    else:
        email=str(data.get("email","")).strip().lower(); identifier=email; email_value=email
    code=str(data.get("otp","")).strip(); name=str(data.get("name","")).strip()[:80]
    now=int(time.time()); digest=hashlib.sha256((app.secret_key+identifier+code).encode()).hexdigest()
    with db() as con:
        row=con.execute("SELECT * FROM otp_codes WHERE email=? ORDER BY id DESC LIMIT 1",(identifier,)).fetchone()
        if not row or row["expires_at"]<now or row["attempts"]>=5: return jsonify(error="OTP expired or unavailable. Request a new code."),400
        if not secrets.compare_digest(row["code_hash"],digest):
            con.execute("UPDATE otp_codes SET attempts=attempts+1 WHERE id=?",(row["id"],)); return jsonify(error="Incorrect OTP."),400
        if method=="phone":
            user=con.execute("SELECT * FROM users WHERE phone=?",(phone,)).fetchone()
            if not user:
                placeholder=identifier+"@phone.vanaveda.invalid"
                cur=con.execute("INSERT INTO users(email,name,phone,created_at) VALUES(?,?,?,?)",(placeholder,name or phone,phone,datetime.now(timezone.utc).isoformat()))
                uid=cur.lastrowid; con.execute("INSERT INTO profiles(user_id,updated_at) VALUES(?,?)",(uid,datetime.now(timezone.utc).isoformat()))
            else: uid=user["id"]
        else:
            user=con.execute("SELECT * FROM users WHERE email=?",(email_value,)).fetchone()
            if not user:
                cur=con.execute("INSERT INTO users(email,name,created_at) VALUES(?,?,?)",(email_value,name or email_value.split("@")[0],datetime.now(timezone.utc).isoformat()))
                uid=cur.lastrowid; con.execute("INSERT INTO profiles(user_id,updated_at) VALUES(?,?)",(uid,datetime.now(timezone.utc).isoformat()))
            else: uid=user["id"]
        con.execute("DELETE FROM otp_codes WHERE email=?",(identifier,))
    session.clear(); session["user_id"]=uid; session.permanent=True
    return jsonify(user=current_user())

@app.post("/api/auth/logout")
def logout():
    session.clear()
    return jsonify(message="Signed out.")

@app.get("/api/me")
def me():
    user = current_user()
    if not user: return jsonify(user=None)
    with db() as con:
        profile = con.execute("SELECT age,preferred_language,city FROM profiles WHERE user_id=?", (user["id"],)).fetchone()
    return jsonify(user=user, profile=dict(profile) if profile else {})

@app.post("/api/profile")
@login_required
def save_profile():
    user = current_user()
    data = request.json or {}
    age = data.get("age")
    if age not in (None, ""):
        try: age = int(age)
        except: return jsonify(error="Age must be a number."), 400
        if not 1 <= age <= 120: return jsonify(error="Enter a valid age."), 400
    name = str(data.get("name","")).strip()[:80]
    with db() as con:
        con.execute("UPDATE users SET name=? WHERE id=?", (name or user["name"], user["id"]))
        con.execute("""INSERT INTO profiles(user_id,age,preferred_language,city,updated_at)
          VALUES(?,?,?,?,?) ON CONFLICT(user_id) DO UPDATE SET age=excluded.age,
          preferred_language=excluded.preferred_language,city=excluded.city,updated_at=excluded.updated_at""",
          (user["id"], age, data.get("preferred_language","en")[:12], str(data.get("city",""))[:100], datetime.now(timezone.utc).isoformat()))
    return jsonify(message="Profile saved.")

@app.get("/api/history")
@login_required
def history():
    user = current_user()
    with db() as con:
        rows = con.execute("SELECT query,searched_at FROM search_history WHERE user_id=? ORDER BY id DESC LIMIT 100",(user["id"],)).fetchall()
    return jsonify(history=[dict(r) for r in rows])

@app.get("/api/diseases")
def diseases():
    q = request.args.get("q","").strip().lower()
    with db() as con:
        custom_names = [r[0] for r in con.execute("SELECT name FROM custom_conditions ORDER BY name")]
    all_names = sorted(set(CONDITIONS + custom_names))
    names = [x for x in all_names if q in x] if q else all_names
    return jsonify(conditions=names, total=len(names), note="Community additions are educational and require clinical review; this is not a complete global disease catalogue.")



@app.post("/api/translate")
def translate_text():
    """Translate speech text for the selected UI language; return original text if service is unavailable."""
    data = request.get_json(silent=True) or {}
    text_value = str(data.get("text", ""))[:4500]
    target = re.sub(r"[^a-z]", "", str(data.get("target", "en")).lower())[:8] or "en"
    if not text_value or target == "en":
        return jsonify(text=text_value)
    try:
        params = urllib.parse.urlencode({"client":"gtx","sl":"auto","tl":target,"dt":"t","q":text_value})
        req = urllib.request.Request("https://translate.googleapis.com/translate_a/single?"+params,
            headers={"User-Agent":"Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=8) as response:
            payload = json.loads(response.read().decode("utf-8"))
        translated = "".join(part[0] for part in payload[0] if part and part[0])
        return jsonify(text=translated or text_value, translated=bool(translated))
    except Exception:
        return jsonify(text=text_value, translated=False)

@app.get("/api/search")
def search():
    raw_q = request.args.get("q", "").strip().lower()
    mode = request.args.get("mode", "all").strip().lower()
    if mode not in {"all", "condition", "plant", "scientific"}: mode = "all"
    if not raw_q: return jsonify(error="Enter a disease or symptom."), 400
    q = re.sub(r"[^a-z0-9\s-]", " ", raw_q)
    q = re.sub(r"\s+", " ", q).strip()
    aliases = {
      "leg pains":"leg pain", "pain in legs":"leg pain", "pain in leg":"leg pain",
      "calf pain":"leg pain", "thigh pain":"leg pain", "painful legs":"leg pain",
      "pain in calf":"leg pain", "pain in thigh":"leg pain", "muscle ache":"muscle pain",
      "migraine headache":"migraine", "migraines":"migraine", "head pain":"headache",
      "headaches":"headache", "migraine pain":"migraine", "fever few":"fever", "sinusitis":"sinusitis", "sinus":"sinusitis", "synusitas":"sinusitis", "sinusitis":"sinusitis", "piles":"piles", "hemorrhoid":"piles", "haemorrhoids":"piles", "bad breath":"bad breath", "halitosis":"bad breath", "low bp":"low blood pressure", "low blood pressure":"low blood pressure", "mental depression":"mental depression"
    }
    q = aliases.get(q, q)
    # Use full phrase and useful symptom tokens; avoid matching unrelated short words.
    terms = [q] + [w for w in q.split() if len(w) > 3]
    matches = []
    for plant in PLANTS:
        topic_text = [t.lower() for t in plant["topics"]]
        name_match = q in plant["leaf"].lower()
        scientific_match = q in plant["scientific"].lower()
        topic_match = any(term == topic or term in topic or topic in term for term in terms for topic in topic_text)
        if (mode == "condition" and topic_match) or (mode == "plant" and name_match) or (mode == "scientific" and scientific_match) or (mode == "all" and (topic_match or name_match or scientific_match)):
            matches.append(plant)
    with db() as con:
        for row in con.execute("SELECT leaf,scientific,image,topics,usage,safety FROM custom_plants"):
            import json
            custom = {"leaf":row[0],"scientific":row[1],"image":row[2],"topics":json.loads(row[3]),"usage":row[4],"safety":row[5]}
            topic_match = any(term == topic.lower() or term in topic.lower() or topic.lower() in term for term in terms for topic in custom["topics"])
            name_match = q in custom["leaf"].lower()
            scientific_match = bool(custom["scientific"]) and q in custom["scientific"].lower()
            if (mode == "condition" and topic_match) or (mode == "plant" and name_match) or (mode == "scientific" and scientific_match) or (mode == "all" and (topic_match or name_match or scientific_match)):
                matches.append(custom)
    # Remove duplicate plant cards while preserving catalogue order.
    seen_plants=set(); matches=[p for p in matches if not (p["leaf"].lower() in seen_plants or seen_plants.add(p["leaf"].lower()))]
    known = next((c for c in CONDITIONS if c == q or q in c or c in q), q if q in CONDITIONS else None)
    ayurveda_key = "leg pain" if any(x in q for x in ("leg", "calf", "thigh", "muscle", "knee", "joint", "arthritis")) else ("migraine" if "migraine" in q else ("headache" if "headache" in q else None))
    medicines = AYURVEDIC_MEDICINES.get(ayurveda_key, [])
    user = current_user()
    if user:
        with db() as con:
            con.execute("INSERT INTO search_history(user_id,query,searched_at) VALUES(?,?,?)",
                        (user["id"],raw_q,datetime.now(timezone.utc).isoformat()))
    urgent_note = "Fainting, confusion, chest pain or severe weakness with low blood pressure needs urgent medical attention. Do not try to raise blood pressure with herbs." if any(x in q for x in ("low blood pressure", "low bp")) else ("If depression includes thoughts of self-harm or immediate danger, seek urgent help now and contact emergency services or a trusted person." if any(x in q for x in ("depression", "mental depression")) else ("One-sided leg swelling, warmth, redness or sudden severe pain needs urgent medical assessment. Leg pain with chest pain or shortness of breath is an emergency." if any(x in q for x in ("leg", "calf", "thigh")) else ""))
    return jsonify(query=raw_q, normalized_query=q, condition=known, plants=matches,
                   ayurvedic_medicines=medicines, urgent_note=urgent_note,
                   evidence_notice="Traditional-use associations only; not proof of safety or effectiveness.",
                   no_verified_plant=not bool(matches),
                   safety="This educational app does not diagnose or prescribe. Do not stop prescribed treatment or delay medical care.")



@app.get("/api/assistant")
def botanical_assistant():
    """A catalogue-grounded assistant: it only explains records already in the app."""
    question = re.sub(r"\s+", " ", request.args.get("q", "").strip())[:240]
    if len(question) < 2:
        return jsonify(error="Ask a botanical question (at least 2 characters)."), 400
    q = question.lower()
    # Prefer direct plant-name lookups; otherwise use the existing condition matcher.
    all_items = list(PLANTS)
    with db() as con:
        for row in con.execute("SELECT leaf,scientific,image,topics,usage,safety FROM custom_plants"):
            all_items.append({"leaf":row[0],"scientific":row[1],"image":row[2],"topics":json.loads(row[3]),"usage":row[4],"safety":row[5]})
    found = [p for p in all_items if p["leaf"].lower() in q or (p.get("scientific") and p["scientific"].lower() in q)]
    if not found:
        # Reuse the same catalogue matching logic via topic text without generating claims.
        terms = [w for w in re.findall(r"[a-zA-Z]{4,}", q)]
        found = [p for p in all_items if any(any(t in topic.lower() or topic.lower() in t for t in terms) for topic in p.get("topics", []))]
    found = found[:5]
    if found:
        answer = "I found these catalogue entries. " + " ".join(f"{p['leaf']} ({p.get('scientific') or 'scientific name not recorded'}): {p.get('usage','No educational note recorded')} Safety: {p.get('safety','No safety note recorded')}" for p in found)
        heading = "Catalogue-grounded information"
    else:
        answer = "I could not find a matching entry in the current catalogue. I will not invent a plant recommendation or claim that a herb treats this condition. Try a plant's common/scientific name or a supported symptom, and consult a qualified healthcare professional for medical advice."
        heading = "No matching reviewed catalogue entry"
    return jsonify(heading=heading, answer=answer, plants=[{"leaf":p["leaf"],"scientific":p.get("scientific","")} for p in found], disclaimer="Educational botanical information only. Traditional use is not proof of clinical effectiveness. This assistant is not a diagnosis or treatment service.")

@app.get("/api/plants")
def list_plants():
    import json
    items = list(PLANTS)
    with db() as con:
        for row in con.execute("SELECT leaf,scientific,image,topics,usage,safety FROM custom_plants ORDER BY leaf"):
            items.append({"leaf":row[0],"scientific":row[1],"image":row[2],"topics":json.loads(row[3]),"usage":row[4],"safety":row[5]})
    return jsonify(plants=items, total=len(items))

@app.post("/api/catalogue/add")
def add_catalogue_item():
    """Add an educational disease topic or plant profile to the local catalogue."""
    import json
    data = request.get_json(silent=True) or {}
    kind = str(data.get("kind", "")).strip().lower()
    now = datetime.now(timezone.utc).isoformat()
    if kind == "disease":
        name = re.sub(r"\s+", " ", str(data.get("name", "")).strip().lower())
        if len(name) < 2 or len(name) > 80:
            return jsonify(error="Enter a disease or symptom name (2–80 characters)."), 400
        try:
            with db() as con:
                con.execute("INSERT INTO custom_conditions(name,created_at) VALUES(?,?)", (name, now))
        except sqlite3.IntegrityError:
            return jsonify(error="This disease or symptom is already in the catalogue."), 409
        return jsonify(message="Disease or symptom added to the catalogue.", name=name)
    if kind == "plant":
        leaf = str(data.get("leaf", "")).strip()
        scientific = str(data.get("scientific", "")).strip()
        image = str(data.get("image", "")).strip()
        topics = data.get("topics", [])
        usage = str(data.get("usage", "")).strip()
        safety = str(data.get("safety", "")).strip()
        if not leaf or len(leaf) > 100 or not isinstance(topics, list) or not topics:
            return jsonify(error="Enter a plant name and at least one related disease or symptom."), 400
        if image and not image.startswith(("https://", "http://")):
            return jsonify(error="Plant image must be an http or https URL."), 400
        topics = [re.sub(r"\s+", " ", str(t).strip().lower()) for t in topics if str(t).strip()]
        if not topics:
            return jsonify(error="Add at least one related disease or symptom."), 400
        usage = usage or "User-added traditional knowledge note. Not clinically verified."
        safety = safety or "User-added entry: check with a qualified healthcare professional before using any plant or product."
        with db() as con:
            con.execute("INSERT INTO custom_plants(leaf,scientific,image,topics,usage,safety,created_at) VALUES(?,?,?,?,?,?,?)",
                        (leaf, scientific, image, json.dumps(topics), usage, safety, now))
        return jsonify(message="Plant profile added. It will appear when a related topic is searched.", name=leaf)
    return jsonify(error="Choose whether you are adding a disease/symptom or a plant."), 400

@app.get("/")
def home_page():
    return render_template("index.html")

@app.get("/health")
def health_check():
    return jsonify(status="ok", application="Vana Veda AI")

@app.get("/admin")
def admin_page():
    user = current_user()
    if not user:
        return render_template("index.html")
    if not is_admin_user(user):
        return "Admin access is not enabled for this account. Configure ADMIN_EMAILS in .env.", 403
    return render_template("admin.html", admin_email=user.get("email", ""))

@app.get("/api/admin/overview")
@admin_required
def admin_overview():
    with db() as con:
        users = con.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        searches = con.execute("SELECT COUNT(*) FROM search_history").fetchone()[0]
        custom_plants = con.execute("SELECT COUNT(*) FROM custom_plants").fetchone()[0]
        custom_conditions = con.execute("SELECT COUNT(*) FROM custom_conditions").fetchone()[0]
    return jsonify(users=users, searches=searches, built_in_plants=len(PLANTS), custom_plants=custom_plants, built_in_conditions=len(CONDITIONS), custom_conditions=custom_conditions, total_plants=len(PLANTS)+custom_plants)

@app.get("/api/admin/analytics")
@admin_required
def admin_analytics():
    with db() as con:
        daily = con.execute("SELECT substr(searched_at,1,10) AS day, COUNT(*) AS total FROM search_history WHERE searched_at >= ? GROUP BY day ORDER BY day", ((datetime.now(timezone.utc)-timedelta(days=6)).date().isoformat(),)).fetchall()
        popular = con.execute("SELECT lower(query) AS query, COUNT(*) AS total FROM search_history GROUP BY lower(query) ORDER BY total DESC LIMIT 8").fetchall()
        total = con.execute("SELECT COUNT(*) FROM search_history").fetchone()[0]
        active = con.execute("SELECT COUNT(DISTINCT user_id) FROM search_history WHERE searched_at >= ?", ((datetime.now(timezone.utc)-timedelta(days=30)).isoformat(),)).fetchone()[0]
    return jsonify(daily=[dict(x) for x in daily], popular=[dict(x) for x in popular], total_searches=total, active_searchers_30d=active)

@app.get("/api/admin/catalogue")
@admin_required
def admin_catalogue():
    with db() as con:
        plants = [dict(r) for r in con.execute("SELECT id,leaf,scientific,image,topics,usage,safety,created_at FROM custom_plants ORDER BY id DESC")]
        conditions = [dict(r) for r in con.execute("SELECT id,name,created_at FROM custom_conditions ORDER BY name")]
    for item in plants:
        item["topics"] = json.loads(item["topics"] or "[]")
    return jsonify(custom_plants=plants, custom_conditions=conditions, built_in_plants=[{"leaf":x["leaf"],"scientific":x["scientific"],"topics":x["topics"]} for x in PLANTS])

@app.put("/api/admin/plants/<int:plant_id>")
@admin_required
def admin_update_plant(plant_id):
    data = request.get_json(silent=True) or {}
    leaf = str(data.get("leaf", "")).strip()[:100]
    scientific = str(data.get("scientific", "")).strip()[:160]
    image = str(data.get("image", "")).strip()[:500]
    topics = data.get("topics", [])
    usage = str(data.get("usage", "")).strip()[:2000]
    safety = str(data.get("safety", "")).strip()[:2000]
    if not leaf or not isinstance(topics, list) or not topics:
        return jsonify(error="Plant name and at least one topic are required."), 400
    if image and not image.startswith(("https://", "http://")):
        return jsonify(error="Image URL must start with http:// or https://."), 400
    topics = [re.sub(r"\s+", " ", str(t).strip().lower()) for t in topics if str(t).strip()]
    with db() as con:
        cur = con.execute("UPDATE custom_plants SET leaf=?,scientific=?,image=?,topics=?,usage=?,safety=? WHERE id=?", (leaf, scientific, image, json.dumps(topics), usage, safety, plant_id))
        if cur.rowcount == 0:
            return jsonify(error="Custom plant profile not found."), 404
    return jsonify(message="Plant profile updated successfully.")

@app.delete("/api/admin/plants/<int:plant_id>")
@admin_required
def admin_delete_plant(plant_id):
    with db() as con:
        cur = con.execute("DELETE FROM custom_plants WHERE id=?", (plant_id,))
        if cur.rowcount == 0:
            return jsonify(error="Custom plant profile not found."), 404
    return jsonify(message="Custom plant profile deleted.")

@app.delete("/api/admin/conditions/<int:condition_id>")
@admin_required
def admin_delete_condition(condition_id):
    with db() as con:
        cur = con.execute("DELETE FROM custom_conditions WHERE id=?", (condition_id,))
        if cur.rowcount == 0:
            return jsonify(error="Custom condition not found."), 404
    return jsonify(message="Custom condition deleted.")

@app.get("/api/admin/export.csv")
@admin_required
def admin_export():
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Plant", "Scientific name", "Image URL", "Topics", "Traditional knowledge", "Safety note", "Record type"])
    for plant in PLANTS:
        writer.writerow([plant["leaf"], plant["scientific"], plant["image"], ", ".join(plant["topics"]), plant["usage"], plant["safety"], "Built-in (read-only)"])
    with db() as con:
        rows = con.execute("SELECT leaf,scientific,image,topics,usage,safety FROM custom_plants ORDER BY leaf").fetchall()
    for row in rows:
        writer.writerow([row[0],row[1],row[2],", ".join(json.loads(row[3] or "[]")),row[4],row[5],"Custom"])
    from flask import Response
    return Response("\ufeff" + output.getvalue(), mimetype="text/csv", headers={"Content-Disposition":"attachment; filename=vanaveda_catalogue.csv"})

# Optional Google OAuth. Configure credentials in .env and install Authlib.
oauth = None
if OAuth and os.getenv("GOOGLE_CLIENT_ID") and os.getenv("GOOGLE_CLIENT_SECRET"):
    oauth = OAuth(app)
    oauth.register(name="google", client_id=os.getenv("GOOGLE_CLIENT_ID"),
      client_secret=os.getenv("GOOGLE_CLIENT_SECRET"),
      server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
      client_kwargs={"scope":"openid email profile"})

@app.get("/auth/google")
def google_login():
    if not oauth: return "Google sign-in is not configured. Add credentials to .env.", 503
    redirect_uri = os.getenv("GOOGLE_REDIRECT_URI", "http://127.0.0.1:5000/auth/google/callback")
    return oauth.google.authorize_redirect(redirect_uri)

@app.get("/auth/google/callback")
def google_callback():
    if not oauth: return "Google sign-in is not configured.", 503
    token = oauth.google.authorize_access_token()
    info = token.get("userinfo") or oauth.google.userinfo()
    email = info.get("email","").lower()
    if not email or not info.get("email_verified"): return "Google email is not verified.", 400
    name, sub = info.get("name",""), info.get("sub")
    with db() as con:
        user = con.execute("SELECT * FROM users WHERE email=? OR google_sub=?", (email,sub)).fetchone()
        if user:
            uid=user["id"]; con.execute("UPDATE users SET google_sub=?,name=? WHERE id=?",(sub,name,uid))
        else:
            cur=con.execute("INSERT INTO users(email,name,google_sub,created_at) VALUES(?,?,?,?)",
              (email,name,sub,datetime.now(timezone.utc).isoformat()))
            uid=cur.lastrowid
            con.execute("INSERT INTO profiles(user_id,updated_at) VALUES(?,?)",(uid,datetime.now(timezone.utc).isoformat()))
    session.clear(); session["user_id"]=uid; session.permanent=True
    return render_template("index.html")

init_db()
if __name__ == "__main__":
    app.run(host=os.getenv("HOST", "127.0.0.1"), port=int(os.getenv("PORT", "5000")), debug=os.getenv("FLASK_DEBUG", "0")=="1")
