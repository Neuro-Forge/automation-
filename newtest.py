"""
Admission Portal — Auto-Fill Bot (Kerala Edition v5)

FIXES from v4:
  • Removed form.submit() strategy — it bypassed validation causing "field required" errors
  • Added field-value verification: confirms each field has a value after filling
  • Navigation waits for the NEXT step's landmark field to be VISIBLE before proceeding
  • Blood group, Phone, Email, Course — all re-verified before clicking next
  • Button click: tries text match first, then scans ALL buttons by class for the green one
  • If nav fails, waits up to 30s for user to click manually (fallback)

INSTALL:  pip install selenium faker webdriver-manager
RUN:      python admission_form_bot.py
"""

import os, sys, time, random, logging
from datetime import datetime, timedelta

try:
    from faker import Faker
except ImportError:
    sys.exit("pip install faker")

try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait, Select
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.chrome.service import Service as CS
    from selenium.webdriver.firefox.service import Service as FS
    from selenium.common.exceptions import (
        TimeoutException, StaleElementReferenceException,
        ElementNotInteractableException, ElementClickInterceptedException,
        NoSuchElementException,
    )
except ImportError:
    sys.exit("pip install selenium")

try:
    from webdriver_manager.chrome import ChromeDriverManager
    from webdriver_manager.firefox import GeckoDriverManager
    WDM = True
except ImportError:
    WDM = False

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("admission_bot.log", encoding="utf-8"),
    ],
)
log = logging.getLogger("Bot")
fake = Faker("en_IN")


# ══════════════════════════════════════════════════════════════════════════════
#  KERALA NAMES — split by community
# ══════════════════════════════════════════════════════════════════════════════

HINDU_MALE_FIRST = [
    "Adarsh","Adharsh","Adithyan","Ajith","Akhil","Akshay","Anand","Aneesh",
    "Anoop","Arjun","Arun","Aswin","Athul","Deepak","Dev","Devraj","Dibin",
    "Dileep","Gokul","Gopal","Govind","Harikrishna","Harisankar","Harish",
    "Jithin","Kiran","Kishore","Krishna","Krishnadev","Lijo","Lijosh","Lijin",
    "Madhav","Madhavan","Manoj","Manu","Midhun","Milan","Naveen","Nihal",
    "Nikhil","Nilesh","Nithin","Pranav","Prasanth","Praveen","Rajeev",
    "Rajesh","Rakesh","Ratheesh","Rithesh","Robin","Rohit","Roshan","Sachin",
    "Sandeep","Santhosh","Sarath","Sarin","Sreejith","Sreekanth","Sreeram",
    "Sreerag","Subash","Sudheesh","Suraj","Tijo","Unni","Varun","Vignesh",
    "Vijay","Vijesh","Vineeth","Vishnu","Vivek","Vyshak","Nandhu","Sajin",
    "Sajan","Sooraj","Shyam","Sijin","Sivin","Livin","Vikas",
]

HINDU_FEMALE_FIRST = [
    "Abhirami","Adithya","Amitha","Ammu","Amritha","Anagha","Anjali","Anjana",
    "Anu","Anupama","Archana","Ardra","Arunima","Ashitha","Athira","Bhavana",
    "Bindhu","Chithra","Deepa","Deepika","Deepthi","Devika","Divya","Drishya",
    "Gayathri","Geethu","Gopika","Gowri","Greeshma","Hema","Indu","Janaki",
    "Jaya","Jayasree","Jyothi","Kala","Kavitha","Keerthi","Krishnapriya",
    "Lakshmi","Lekha","Meera","Megha","Merin","Nandana","Nanditha","Navya",
    "Neethu","Nidhi","Nimisha","Nisha","Nithya","Parvathi","Pooja","Poornima",
    "Priya","Priyanka","Raji","Rakhi","Ranjitha","Rasmi","Reshma","Revathi",
    "Riya","Sandhya","Sangeetha","Saranya","Sarika","Seema","Shilpa","Shreya",
    "Shyamala","Sindhu","Smitha","Sneha","Soorya","Soumya","Sreedevi",
    "Sreelakshmi","Sreevidya","Subha","Sudha","Sumitha","Sunitha","Swathi",
    "Theertha","Uma","Varsha","Vidya","Vijayalakshmi","Vinitha","Yamuna",
    "Malu","Minu","Lija","Lisha","Liya","Anjitha","Anusha","Anusree",
]

HINDU_MALE_PARENT = [
    "Achutha","Ashokan","Balakrishnan","Balachandran","Chandrasekharan",
    "Chandran","Damodaran","Devadas","Dinesh","Divakaran","Gangadharan",
    "Gireesh","Gopalakrishnan","Haridasan","Hariharan","Kesavan",
    "Krishnakumar","Kumaran","Madhavan","Mahadevan","Muraleedharan",
    "Murali","Narayanan","Neelakantan","Padmanabhan","Prakashan","Raghavan",
    "Raghunathan","Rajendran","Ramachandran","Ramakrishnan","Rajan","Rajesh",
    "Ramesh","Satheesh","Sasidharan","Shaji","Sivarajan","Sivaprasad",
    "Sudhakaran","Suresh","Sreekumar","Sreedharan","Unnikrishnan",
    "Vijayan","Vijayakumar","Vinod","Viswanathan",
]

HINDU_FEMALE_PARENT = [
    "Ambika","Ammu","Devaki","Girija","Geetha","Indira","Indulekha",
    "Jaya","Jayasree","Jayalakshmi","Jyothi","Kala","Kalyani","Kamala",
    "Kavitha","Karthyayani","Lakshmi","Lathika","Leela","Madhavi","Malathi",
    "Meena","Meenakshi","Meera","Nirmala","Omana","Padma","Padmavathi",
    "Parvathi","Radha","Rajalakshmi","Rajani","Rani","Revathi","Rohini",
    "Sarada","Saritha","Sarojam","Savithri","Shylaja","Sobha","Sreedevi",
    "Sreelatha","Sudha","Sulochana","Sumathi","Sumithra","Sunitha","Usha",
    "Vasantha","Vasanthakumari","Vidya","Vijayalakshmi","Thankamma",
]

HINDU_SURNAMES = [
    "Nair","Menon","Pillai","Varma","Kurup","Panikkar","Namboothiri",
    "Thampi","Kaimal","Unnithan","Pothuval","Nambiar","Warrier",
    "Krishnan","Mohan","Vijayan","Gopalan","Chandran","Das","Rajan",
    "Suresh","Ramesh","Kumar","Babu","Raj",
]

CHRISTIAN_MALE_FIRST = [
    "Aldrin","Alvin","Alwin","Anson","Antony","Augustin","Basil","Benny",
    "Bijo","Bijin","Bibin","Blesson","Bobby","Christy","Denis","Edwin",
    "Eldho","Eldhose","Emil","Felix","George","Joel","Jobin","John",
    "Jose","Justin","Lijo","Livin","Noel","Robin","Samuel","Savio",
    "Selvin","Shawn","Thomas","Timon","Tinu","Tomson","Tony","Benson",
    "Binoy","Binu","Cibin","Denny","Dinto","Dinu","Kevin","Linto",
    "Mathew","Milan","Philip","Roshan","Saju","Sibin","Simon","Sinto",
]

CHRISTIAN_FEMALE_FIRST = [
    "Aksa","Aleena","Aleesha","Alina","Ana","Ancy","Aneeta","Anisha",
    "Annu","Beena","Blessy","Elsa","Hana","Irin","Jasna","Jasmine",
    "Jesna","Jisha","Jincy","Jini","Liji","Linda","Lisha","Liya",
    "Merin","Mily","Minu","Molly","Nimisha","Nisha","Roselin","Rosemary",
    "Rosemol","Roshni","Sajitha","Sandra","Seema","Sheeba","Sharon",
    "Shirley","Shiny","Smitha","Sneha","Soumya","Sudha","Suja","Sumitha",
    "Sunitha","Swathi","Tessy","Thresia","Vinitha",
]

CHRISTIAN_MALE_PARENT = [
    "Abraham","Antony","Augustin","Babu","Benny","Chacko","George",
    "Ittichen","Jacob","Johny","Jose","Joseph","Kuriakose","Mathew",
    "Philip","Samuel","Shaji","Simon","Thomas","Thomaskutty","Varghese",
    "Binu","Binoy","Bobby","Denis","Joshy","Lijo","Manu","Saju","Tony",
]

CHRISTIAN_FEMALE_PARENT = [
    "Ammini","Anitha","Annamma","Asha","Beena","Bindhu","Deepa","Elsa",
    "Jaya","Jyothi","Leela","Leelamma","Mary","Mini","Molly","Nisha",
    "Rosamma","Sheeba","Sheela","Smitha","Sunitha","Thankamma","Thresia",
]

CHRISTIAN_SURNAMES = [
    "Thomas","Mathew","George","Abraham","Jacob","Kurian","Joseph",
    "Paul","Philip","John","Samuel","Simon","Chacko","Varghese",
    "Ittoop","Oommen","Raju","Antony","Babu",
]

MUSLIM_MALE_FIRST = [
    "Aabid","Aadil","Aamir","Adnan","Ajmal","Ajnas","Ajsal","Amaan",
    "Amjad","Anshad","Arshad","Arshan","Aseel","Asif","Atif","Fabin",
    "Fahad","Faiz","Faizan","Faizal","Faris","Farook","Fasil","Febin",
    "Feroz","Firoz","Fiyaz","Habeeb","Haneef","Hani","Haroon","Hashim",
    "Hisham","Ibin","Ijas","Irfan","Ismail","Liyaqath","Minhaj",
    "Mohammed","Mubin","Mubarak","Mujeeb","Muhammed","Naseer","Nihal",
    "Noufal","Riyaz","Sahal","Saheer","Shahin","Shafin","Shahid",
    "Shaneeb","Shanid","Tijo","Umar","Yaseen","Zaid","Zain","Nishad",
    "Raihan","Sameer","Samir","Suhail","Thanseer","Waseem",
]

MUSLIM_FEMALE_FIRST = [
    "Afna","Afreen","Afsana","Aisha","Alfiya","Ameena","Amina","Ayesha",
    "Ayisha","Azra","Fathima","Fathimath","Hana","Haseena","Irshana",
    "Jasna","Jasmine","Mariyam","Nasrin","Niya","Rahila","Raihana",
    "Rasiya","Reshma","Riyamol","Rukhsana","Sahla","Sana","Shahana",
    "Shamna","Shamitha","Shifa","Shirin","Suhana","Sumayya","Thahira",
    "Zainab","Zuhra","Nimisha","Nisha",
]

MUSLIM_MALE_PARENT = [
    "Abdurahiman","Aboobacker","Aboobakkar","Basheer","Farooq","Haneef",
    "Hassan","Hussain","Ibrahim","Ismail","Kabeer","Majeed","Mohammed",
    "Musthafa","Noushad","Rasheed","Rashid","Salam","Shajahan","Shereef",
    "Sidhique","Sulaiman","Yusuf","Zainuddin",
]

MUSLIM_FEMALE_PARENT = [
    "Ameena","Amina","Ayesha","Fathima","Haseena","Khadija","Mariyam",
    "Nasreen","Rahila","Rahmatha","Rukhsana","Sahla","Sajida","Shahana",
    "Shameem","Sumayya","Thahira","Zainab","Zuhra",
]

MUSLIM_SURNAMES = [
    "Ali","Hassan","Hussain","Ibrahim","Rashid","Salam","Rahman",
    "Hameed","Shereef","Basheer","Kabeer","Siddiqui","Khan",
]

KERALA_PLACES = [
    ("Thiruvananthapuram","Thiruvananthapuram"),("Thiruvananthapuram","Neyyattinkara"),
    ("Thiruvananthapuram","Attingal"),("Thiruvananthapuram","Varkala"),
    ("Kollam","Kollam"),("Kollam","Punalur"),("Kollam","Karunagappally"),
    ("Pathanamthitta","Pathanamthitta"),("Pathanamthitta","Thiruvalla"),
    ("Pathanamthitta","Adoor"),("Alappuzha","Alappuzha"),
    ("Alappuzha","Cherthala"),("Alappuzha","Kayamkulam"),
    ("Kottayam","Kottayam"),("Kottayam","Changanacherry"),
    ("Kottayam","Ettumanoor"),("Kottayam","Pala"),("Kottayam","Vaikom"),
    ("Idukki","Thodupuzha"),("Idukki","Munnar"),("Idukki","Adimali"),
    ("Ernakulam","Kochi"),("Ernakulam","Aluva"),("Ernakulam","Perumbavoor"),
    ("Ernakulam","Angamaly"),("Ernakulam","Muvattupuzha"),
    ("Thrissur","Thrissur"),("Thrissur","Chalakudy"),("Thrissur","Irinjalakuda"),
    ("Thrissur","Kunnamkulam"),("Palakkad","Palakkad"),("Palakkad","Ottappalam"),
    ("Malappuram","Malappuram"),("Malappuram","Manjeri"),
    ("Malappuram","Perinthalmanna"),("Malappuram","Tirur"),
    ("Malappuram","Ponnani"),("Malappuram","Nilambur"),
    ("Kozhikode","Kozhikode"),("Kozhikode","Vadakara"),("Kozhikode","Feroke"),
    ("Wayanad","Kalpetta"),("Wayanad","Mananthavady"),
    ("Kannur","Kannur"),("Kannur","Thalassery"),("Kannur","Payyanur"),
    ("Kasaragod","Kasaragod"),("Kasaragod","Kanhangad"),
]

KERALA_LOCALITIES = [
    "Peroorkada","Vattiyoorkavu","Kazhakkoottam","Pattom","Kesavadasapuram",
    "Nalanchira","Thampanoor","Kowdiar","Pappanamcode","Sreekaryam",
    "Ulloor","Kaithamukku","Vazhuthacaud","Poojappura","Thirumala",
    "Kadavanthara","Edappally","Vytilla","Kakkanad","Thrikkakara","Aluva",
    "Perumbavoor","Angamaly","Kaloor","Palarivattom","Panampilly Nagar",
    "Thevara","Tripunithura","Maradu","Eloor","Chalakudy","Irinjalakuda",
    "Ollur","Kunnamkulam","Palayam","Nadakkave","Feroke","Beypore",
    "West Hill","Chevayur","Thiruvambady","Tirur","Perinthalmanna",
    "Manjeri","Ponnani","Nilambur","Mundakkal","Chinnakada","Kottarakkara",
    "Anchal","Punalur","Cherthala","Ambalapuzha","Haripad","Kayamkulam",
    "Changanacherry","Ettumanoor","Pala","Thodupuzha","Vaikom",
    "Ottappalam","Shoranur","Thalassery","Mattannur","Payyanur",
    "Kanhangad","Nileshwar","Pathanamthitta","Thiruvalla","Adoor",
]

KERALA_STREET_TYPES = [
    "Road","Lane","Nagar","Colony","Junction","Puram","Nada",
    "Parambu","Street","Main Road","Bye Lane","Cross Road",
]

OCCUPATIONS = [
    "Government Employee","KSRTC Driver","Kerala Police Officer",
    "Teacher","High School Teacher","College Lecturer","Headmaster",
    "Farmer","Rubber Tapper","Coconut Farmer","Business Owner",
    "Textile Shop Owner","Grocery Shop Owner","Driver",
    "Autorickshaw Driver","Taxi Driver","Bus Driver",
    "Electrician","Carpenter","Plumber","Mason",
    "Nurse","Staff Nurse","Doctor","Ayurvedic Doctor",
    "Engineer","Civil Engineer","Electrical Engineer",
    "Accountant","Lawyer","Army Officer","Navy Officer",
    "Bank Employee","SBI Employee","Shop Owner","Contractor",
    "Daily Wage Worker","Fisherman","Retired Government Employee",
    "Retired Teacher","Gulf Employee","NRI Worker","Security Guard",
]

SOURCE_OPTIONS = ["Social media","Newspaper advertisement","Digital marketing","Others"]
BLOOD_OPTIONS  = ["A+","A-","B+","B-","O+","O-","AB+","AB-"]

# Exact field IDs
ID_COURSE      = "id_course"
ID_ADDON       = "id_addon_course"
ID_SOURCE      = "id_source"
ID_NAME        = "id_name"
ID_DOB         = "id_dob"
ID_GENDER      = "id_gender"
ID_AADHAR      = "id_aadhar_number"
ID_PHONE       = "id_phone"
ID_EMAIL       = "id_email"
ID_BLOOD       = "id_blood_group"
ID_CATEGORY    = "id_category"
ID_PERM_ADDR   = "id_permanent_address"
ID_CORR_ADDR   = "id_correspondence_address"
ID_STATE       = "id_state"
ID_CITY        = "id_city"
ID_FATHER_NAME = "id_father_name"
ID_FATHER_MOB  = "id_father_mobile"
ID_FATHER_OCC  = "id_father_occupation"
ID_MOTHER_NAME = "id_mother_name"
ID_MOTHER_MOB  = "id_mother_mobile"
ID_MOTHER_OCC  = "id_mother_occupation"
ID_GUARD_NAME  = "id_guardian_name"
ID_GUARD_MOB   = "id_guardian_mobile"
ID_DOC_10      = "id_doc_10th"
ID_DOC_11      = "id_doc_11th"
ID_DOC_12      = "id_doc_12th"
ID_DOC_AADHAR  = "id_doc_aadhar"

COMMUNITIES = ["Hindu","Hindu","Hindu","Christian","Muslim","Muslim"]


# ══════════════════════════════════════════════════════════════════════════════
#  NAME & DATA GENERATORS
# ══════════════════════════════════════════════════════════════════════════════

def _make_student_name(community, gender):
    if community == "Hindu":
        return f"{random.choice(HINDU_MALE_FIRST if gender=='male' else HINDU_FEMALE_FIRST)} {random.choice(HINDU_SURNAMES)}"
    elif community == "Christian":
        return f"{random.choice(CHRISTIAN_MALE_FIRST if gender=='male' else CHRISTIAN_FEMALE_FIRST)} {random.choice(CHRISTIAN_SURNAMES)}"
    else:
        return f"{random.choice(MUSLIM_MALE_FIRST if gender=='male' else MUSLIM_FEMALE_FIRST)} {random.choice(MUSLIM_SURNAMES)}"

def _make_father(community):
    if community == "Hindu":
        return f"{random.choice(HINDU_MALE_PARENT)} {random.choice(HINDU_SURNAMES)}"
    elif community == "Christian":
        return f"{random.choice(CHRISTIAN_MALE_PARENT)} {random.choice(CHRISTIAN_SURNAMES)}"
    return f"{random.choice(MUSLIM_MALE_PARENT)} {random.choice(MUSLIM_SURNAMES)}"

def _make_mother(community):
    if community == "Hindu":
        return f"{random.choice(HINDU_FEMALE_PARENT)} {random.choice(HINDU_SURNAMES)}"
    elif community == "Christian":
        return f"{random.choice(CHRISTIAN_FEMALE_PARENT)} {random.choice(CHRISTIAN_SURNAMES)}"
    return f"{random.choice(MUSLIM_FEMALE_PARENT)} {random.choice(MUSLIM_SURNAMES)}"

def _religion(community):
    return {"Hindu":"Hindu","Christian":"Christian","Muslim":"Islam"}[community]

def kerala_address(city, district):
    h   = f"{random.randint(1,99)}/{random.choice(['A','B','C','D',''])}"
    loc = random.choice(KERALA_LOCALITIES)
    st  = random.choice(KERALA_STREET_TYPES)
    pin = "6"+"".join(str(random.randint(0,9)) for _ in range(5))
    return f"{h.rstrip('/')}, {loc} {st}, {city}, {district} District, Kerala - {pin}"

def gmail_addr(name):
    p = name.lower().split()
    f, l = p[0], (p[-1] if len(p)>1 else "")
    opts = [
        f"{f}{random.randint(1990,2007)}@gmail.com",
        f"{f}.{l}{random.randint(1,99)}@gmail.com",
        f"{f}{l[:1] if l else ''}{random.randint(10,99)}@gmail.com",
        f"{f}{random.randint(100,999)}@gmail.com",
    ]
    return random.choice(opts).replace("..",".")


# ══════════════════════════════════════════════════════════════════════════════
#  STUDENT MODEL
# ══════════════════════════════════════════════════════════════════════════════

class Student:
    def __init__(self):
        self.community = random.choice(COMMUNITIES)
        g              = random.choice(["male","female"])
        self.name      = _make_student_name(self.community, g)
        age            = random.randint(17,22)
        dob            = datetime.now() - timedelta(days=age*365+random.randint(0,364))
        self.dob_iso   = dob.strftime("%Y-%m-%d")
        self.gender    = "Male" if g=="male" else "Female"
        self.aadhaar   = "".join(str(random.randint(0,9)) for _ in range(12))
        self.phone     = "9"+"".join(str(random.randint(0,9)) for _ in range(9))
        self.email     = gmail_addr(self.name)
        self.blood     = random.choice(BLOOD_OPTIONS)
        self.religion  = _religion(self.community)
        dist, city     = random.choice(KERALA_PLACES)
        self.state     = "Kerala"
        self.city      = city
        self.perm      = kerala_address(city, dist)
        self.corr      = kerala_address(city, dist)
        self.father    = _make_father(self.community)
        self.f_mob     = "9"+"".join(str(random.randint(0,9)) for _ in range(9))
        self.f_occ     = random.choice(OCCUPATIONS)
        self.mother    = _make_mother(self.community)
        self.m_mob     = "8"+"".join(str(random.randint(0,9)) for _ in range(9))
        self.m_occ     = random.choice(OCCUPATIONS)
        self.guardian  = self.father
        self.g_mob     = self.f_mob

    def summary(self):
        return (
            f"  Student  : {self.name}  ({self.gender}, {self.community})\n"
            f"  DOB      : {self.dob_iso}  |  Blood: {self.blood}  |  Religion: {self.religion}\n"
            f"  Phone    : {self.phone}\n"
            f"  Email    : {self.email}\n"
            f"  Aadhaar  : {self.aadhaar}\n"
            f"  Address  : {self.perm}\n"
            f"  Father   : {self.father}  ({self.f_mob})  —  {self.f_occ}\n"
            f"  Mother   : {self.mother}  ({self.m_mob})  —  {self.m_occ}"
        )


# ══════════════════════════════════════════════════════════════════════════════
#  BROWSER
# ══════════════════════════════════════════════════════════════════════════════

def make_driver():
    try:
        opts = webdriver.ChromeOptions()
        opts.add_argument("--start-maximized")
        opts.add_argument("--disable-notifications")
        opts.add_argument("--disable-blink-features=AutomationControlled")
        opts.add_experimental_option("excludeSwitches",["enable-automation"])
        opts.add_experimental_option("useAutomationExtension",False)
        svc = CS(ChromeDriverManager().install()) if WDM else None
        drv = webdriver.Chrome(service=svc,options=opts) if svc else webdriver.Chrome(options=opts)
        drv.execute_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined})")
        log.info("Chrome started")
        return drv
    except Exception as e:
        log.warning(f"Chrome failed: {e}")
    try:
        opts = webdriver.FirefoxOptions()
        svc  = FS(GeckoDriverManager().install()) if WDM else None
        drv  = webdriver.Firefox(service=svc,options=opts) if svc else webdriver.Firefox(options=opts)
        log.info("Firefox started")
        return drv
    except Exception as e:
        sys.exit(f"No browser: {e}")


# ══════════════════════════════════════════════════════════════════════════════
#  FIELD HELPERS
# ══════════════════════════════════════════════════════════════════════════════

def _get(driver, eid):
    try:    return driver.find_element(By.ID, eid)
    except: return None

def _show(driver, el):
    driver.execute_script(
        "arguments[0].style.cssText='display:block!important;"
        "visibility:visible!important;opacity:1!important;';", el)

def _val(driver, eid):
    """Return current value of a field (for verification)."""
    el = _get(driver, eid)
    if not el: return ""
    try:
        v = el.get_attribute("value") or ""
        return v.strip()
    except:
        return ""

def fill_text(driver, eid, value, retries=3):
    """Fill text with verification — retries up to 3 times."""
    for attempt in range(retries):
        el = _get(driver, eid)
        if not el: return False
        try:
            driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
            try: el.click()
            except: pass
            el.clear()
            el.send_keys(value)
            time.sleep(0.15)
            # Verify the value stuck
            got = _val(driver, eid)
            if got == value or value in got:
                return True
        except (ElementNotInteractableException, ElementClickInterceptedException):
            pass
        # JS fallback
        try:
            driver.execute_script(
                "arguments[0].value='';"
                "arguments[0].value=arguments[1];"
                "arguments[0].dispatchEvent(new Event('input',{bubbles:true}));"
                "arguments[0].dispatchEvent(new Event('change',{bubbles:true}));",
                el, value)
            time.sleep(0.15)
            got = _val(driver, eid)
            if got == value or value in got:
                return True
        except Exception as e:
            log.debug(f"fill_text #{eid} attempt {attempt+1}: {e}")
        time.sleep(0.3)
    log.warning(f"  ⚠  #{eid} may not have value after {retries} attempts")
    return False

def fill_date(driver, eid, iso):
    el = _get(driver, eid)
    if not el: return False
    for _ in range(3):
        driver.execute_script(
            "arguments[0].value=arguments[1];"
            "arguments[0].dispatchEvent(new Event('input',{bubbles:true}));"
            "arguments[0].dispatchEvent(new Event('change',{bubbles:true}));",
            el, iso)
        time.sleep(0.15)
        if _val(driver, eid) == iso:
            return True
    return False

def fill_select(driver, eid, want, retries=3):
    """Fill select with verification — retries if value not set."""
    for attempt in range(retries):
        el = _get(driver, eid)
        if not el: return False
        try:
            sel  = Select(el)
            opts = sel.options
            chosen = None

            # Try exact match
            for o in opts:
                if o.text.strip().lower() == want.lower():
                    chosen = o.text; break
            # Partial match
            if not chosen:
                for o in opts:
                    if want and want.lower() in o.text.lower():
                        chosen = o.text; break
            # First real option
            if not chosen:
                real = [o for o in opts
                        if o.get_attribute("value") not in ("",None)
                        and o.text.strip() not in ("---------","----------",
                            "Select Add-on Course","Select Source")]
                if real:
                    chosen = random.choice(real).text

            if chosen:
                sel.select_by_visible_text(chosen)
                time.sleep(0.2)
                # Verify
                cur = _val(driver, eid)
                if cur and cur not in ("","---------","----------"):
                    return True
        except Exception as e:
            log.debug(f"fill_select #{eid} attempt {attempt+1}: {e}")
        time.sleep(0.3)
    log.warning(f"  ⚠  select #{eid} may not have value")
    return False

def fill_textarea(driver, eid, value):
    el = _get(driver, eid)
    if not el: return False
    try:
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
        el.click(); el.clear(); el.send_keys(value)
        return True
    except:
        driver.execute_script(
            "arguments[0].value=arguments[1];"
            "arguments[0].dispatchEvent(new Event('input',{bubbles:true}));"
            "arguments[0].dispatchEvent(new Event('change',{bubbles:true}));",
            el, value)
        return True

def fill_file(driver, eid, path):
    el = _get(driver, eid)
    if not el: return False
    try: _show(driver,el); el.send_keys(path); return True
    except Exception as e: log.debug(f"file #{eid}: {e}"); return False


# ══════════════════════════════════════════════════════════════════════════════
#  NAVIGATION — click the green next button
#
#  CRITICAL: form.submit() is REMOVED — it bypasses HTML5 validation
#  and causes "This field is required" errors on the next page.
#
#  We ONLY click the actual button element.
#  Step buttons from DOM:
#    index 0 → "Geometric Location" (has text, visible on step 1)
#    index 1 → "" empty text (hidden until step 2, same green class)
#    index 2 → "" empty text (hidden until step 3, same green class)
# ══════════════════════════════════════════════════════════════════════════════

def _green_buttons(driver):
    """All forward-nav green buttons in DOM order (exclude back buttons)."""
    result = []
    for btn in driver.find_elements(By.TAG_NAME, "button"):
        try:
            cls = btn.get_attribute("class") or ""
            bid = (btn.get_attribute("id") or "").lower()
            if ("006400" in cls or "h-28" in cls) and "back" not in cls.lower() and "back" not in bid:
                result.append(btn)
        except StaleElementReferenceException:
            pass
    return result

def _try_click(driver, el):
    """Click element: scroll → normal click → JS click fallback."""
    try:
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
        time.sleep(0.5)
        try:
            el.click()
        except (ElementClickInterceptedException, ElementNotInteractableException):
            driver.execute_script("arguments[0].click();", el)
        return True
    except Exception as e:
        log.debug(f"  _try_click: {e}")
        return False

def _wait_visible(driver, field_id, timeout=20):
    """Wait until field is displayed on screen."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            el = _get(driver, field_id)
            if el and el.is_displayed():
                time.sleep(0.4)
                return True
        except StaleElementReferenceException:
            pass
        time.sleep(0.4)
    return False

def _wait_for_step_manually(driver, confirm_id, label, timeout=120):
    """Last resort — print a message and wait for user to click manually."""
    print(f"\n  ⚠️   Auto-click failed. Please click  '{label}'  manually.")
    print(f"      Waiting up to {timeout}s …")
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            el = _get(driver, confirm_id)
            if el and el.is_displayed():
                return True
        except StaleElementReferenceException:
            pass
        time.sleep(0.5)
    return False

def auto_nav(driver, step_index, confirm_id):
    """
    Click the nav button for step_index (0=→step2, 1=→step3, 2=→step4)
    and wait for confirm_id to become visible.
    NO form.submit() — only real button clicks.
    """
    btn_labels  = {0:"Geometric Location", 1:"Kinship Bonds", 2:"Academic Portfolio"}
    label       = btn_labels.get(step_index, "Next")

    # Strategy 1: find by visible text (works for step 0)
    for btn in driver.find_elements(By.TAG_NAME, "button"):
        try:
            if label.lower() in btn.text.lower() and btn.is_displayed():
                if _try_click(driver, btn):
                    if _wait_visible(driver, confirm_id, 20):
                        log.info(f"  ▶  Nav {step_index+1}→{step_index+2} via text match")
                        return True
        except StaleElementReferenceException:
            pass

    # Strategy 2: green button by index
    green = _green_buttons(driver)
    log.debug(f"  Green buttons: {len(green)}, need index {step_index}")
    if len(green) > step_index:
        if _try_click(driver, green[step_index]):
            if _wait_visible(driver, confirm_id, 20):
                log.info(f"  ▶  Nav {step_index+1}→{step_index+2} via index {step_index}")
                return True

    # Strategy 3: scroll to bottom, click last green visible button
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    time.sleep(0.8)
    green2 = _green_buttons(driver)
    for btn in reversed(green2):
        try:
            if btn.is_displayed():
                if _try_click(driver, btn):
                    if _wait_visible(driver, confirm_id, 20):
                        log.info(f"  ▶  Nav {step_index+1}→{step_index+2} via scroll+last")
                        return True
                break
        except StaleElementReferenceException:
            pass

    # Strategy 4: XPath by class fragments
    for xp in [
        f"//button[contains(@class,'h-28') and contains(@class,'006400') and not(contains(@class,'back'))]",
        f"//button[contains(@class,'bg-[#006400]') and not(contains(@class,'back'))]",
    ]:
        try:
            btns = driver.find_elements(By.XPATH, xp)
            if len(btns) > step_index:
                if _try_click(driver, btns[step_index]):
                    if _wait_visible(driver, confirm_id, 20):
                        log.info(f"  ▶  Nav via XPath")
                        return True
        except Exception as e:
            log.debug(f"  XPath nav: {e}")

    # LAST RESORT: ask user to click manually
    return _wait_for_step_manually(driver, confirm_id, label, timeout=120)


# ══════════════════════════════════════════════════════════════════════════════
#  STEP FILLERS  (with verification pass at end of each step)
# ══════════════════════════════════════════════════════════════════════════════

def fill_step1(driver, s):
    log.info("  Step 1 — Identity")
    time.sleep(0.8)

    fill_select(driver, ID_COURSE,   "Computer Science") ; time.sleep(0.25)
    fill_select(driver, ID_ADDON,    "")                 ; time.sleep(0.25)
    fill_select(driver, ID_SOURCE,   random.choice(SOURCE_OPTIONS)) ; time.sleep(0.25)
    fill_text  (driver, ID_NAME,     s.name)             ; time.sleep(0.25)
    fill_date  (driver, ID_DOB,      s.dob_iso)          ; time.sleep(0.25)
    fill_select(driver, ID_GENDER,   s.gender)           ; time.sleep(0.25)
    fill_text  (driver, ID_AADHAR,   s.aadhaar)          ; time.sleep(0.25)
    fill_text  (driver, ID_PHONE,    s.phone)            ; time.sleep(0.25)
    fill_text  (driver, ID_EMAIL,    s.email)            ; time.sleep(0.25)
    fill_select(driver, ID_BLOOD,    s.blood)            ; time.sleep(0.25)
    fill_text  (driver, ID_CATEGORY, s.religion)         ; time.sleep(0.25)

    # ── Verification pass: re-fill any empty critical fields ─────────────
    _verify_and_refill(driver, [
        (ID_NAME,   "text",   s.name),
        (ID_PHONE,  "text",   s.phone),
        (ID_EMAIL,  "text",   s.email),
        (ID_AADHAR, "text",   s.aadhaar),
        (ID_DOB,    "date",   s.dob_iso),
        (ID_COURSE, "select", "Computer Science"),
        (ID_SOURCE, "select", random.choice(SOURCE_OPTIONS)),
        (ID_GENDER, "select", s.gender),
        (ID_BLOOD,  "select", s.blood),
    ])

    log.info("  ✅  Step 1 filled and verified")

def fill_step2(driver, s):
    log.info("  Step 2 — Geographic")
    time.sleep(0.6)
    fill_textarea(driver, ID_PERM_ADDR, s.perm)  ; time.sleep(0.25)
    fill_textarea(driver, ID_CORR_ADDR, s.corr)  ; time.sleep(0.25)
    fill_text    (driver, ID_STATE,     s.state)  ; time.sleep(0.25)
    fill_text    (driver, ID_CITY,      s.city)   ; time.sleep(0.25)
    _verify_and_refill(driver, [
        (ID_STATE, "text", s.state),
        (ID_CITY,  "text", s.city),
    ])
    log.info("  ✅  Step 2 filled")

def fill_step3(driver, s):
    log.info("  Step 3 — Kinship")
    time.sleep(0.6)
    fill_text(driver, ID_FATHER_NAME, s.father)  ; time.sleep(0.25)
    fill_text(driver, ID_FATHER_MOB,  s.f_mob)   ; time.sleep(0.25)
    fill_text(driver, ID_FATHER_OCC,  s.f_occ)   ; time.sleep(0.25)
    fill_text(driver, ID_MOTHER_NAME, s.mother)  ; time.sleep(0.25)
    fill_text(driver, ID_MOTHER_MOB,  s.m_mob)   ; time.sleep(0.25)
    fill_text(driver, ID_MOTHER_OCC,  s.m_occ)   ; time.sleep(0.25)
    fill_text(driver, ID_GUARD_NAME,  s.guardian); time.sleep(0.25)
    fill_text(driver, ID_GUARD_MOB,   s.g_mob)   ; time.sleep(0.25)
    _verify_and_refill(driver, [
        (ID_FATHER_NAME, "text", s.father),
        (ID_FATHER_MOB,  "text", s.f_mob),
        (ID_MOTHER_NAME, "text", s.mother),
        (ID_MOTHER_MOB,  "text", s.m_mob),
    ])
    log.info("  ✅  Step 3 filled")

def fill_step4_files(driver, s, image_path):
    log.info("  Step 4 — Files")
    time.sleep(0.6)
    fill_file(driver, ID_DOC_10,     image_path); time.sleep(0.5)
    fill_file(driver, ID_DOC_11,     image_path); time.sleep(0.5)
    fill_file(driver, ID_DOC_12,     image_path); time.sleep(0.5)
    fill_file(driver, ID_DOC_AADHAR, image_path); time.sleep(0.5)
    log.info("  ✅  Files uploaded — stopping before payment")

def _verify_and_refill(driver, fields):
    """
    After filling, check each field still has a value.
    Re-fill if empty. This catches cases where JS frameworks
    clear the value after an event fires.
    """
    time.sleep(0.3)
    for eid, kind, value in fields:
        v = _val(driver, eid)
        if not v or v in ("---------","----------"):
            log.debug(f"  Re-filling #{eid} (was empty after fill)")
            if kind == "text":
                fill_text(driver, eid, value)
            elif kind == "date":
                fill_date(driver, eid, value)
            elif kind == "select":
                fill_select(driver, eid, value)
            time.sleep(0.2)


# ══════════════════════════════════════════════════════════════════════════════
#  MAIN BOT
# ══════════════════════════════════════════════════════════════════════════════

class AdmissionBot:

    def __init__(self, url, image_path, total):
        self.url        = url
        self.image_path = os.path.abspath(image_path)
        self.total      = total
        self.driver     = make_driver()
        self.wait       = WebDriverWait(self.driver, 30)
        self.ok         = 0
        self.fail       = 0

    def _load(self):
        self.driver.get(self.url)
        try:
            self.wait.until(EC.presence_of_element_located((By.ID, ID_COURSE)))
        except TimeoutException:
            log.warning("  id_course not found after load")
        time.sleep(2.5)

    def run_one(self, n):
        s = Student()
        print("\n" + "═"*64)
        print(f"  Entry  {n} / {self.total}  —  {s.name}  ({s.community})")
        print("═"*64)
        print(s.summary())
        print("═"*64)

        self._load()

        # Step 1 → nav → Step 2
        fill_step1(self.driver, s)
        time.sleep(0.5)
        if not auto_nav(self.driver, 0, ID_PERM_ADDR):
            log.error("  Could not reach Step 2"); return "skip"
        time.sleep(0.5)

        # Step 2 → nav → Step 3
        fill_step2(self.driver, s)
        time.sleep(0.5)
        if not auto_nav(self.driver, 1, ID_FATHER_NAME):
            log.error("  Could not reach Step 3"); return "skip"
        time.sleep(0.5)

        # Step 3 → nav → Step 4
        fill_step3(self.driver, s)
        time.sleep(0.5)
        if not auto_nav(self.driver, 2, ID_DOC_10):
            log.error("  Could not reach Step 4"); return "skip"
        time.sleep(0.5)

        # Step 4: files only — stop before payment
        fill_step4_files(self.driver, s, self.image_path)

        print("\n" + "═"*64)
        print("  📁  Files uploaded — PAYMENT required manually:")
        print("      1. Scan QR / use UPI ID on screen")
        print("      2. Enter 12-digit UPI Transaction ID")
        print("      3. Upload payment screenshot")
        print("      4. Click 'Submit for Verification'")
        print("═"*64)
        input("\n  Press ENTER after payment is submitted  > ")
        return "done"

    def run(self):
        print("\n" + "═"*64)
        print(f"  Admission Auto-Fill Bot  —  {self.total} entries")
        print("  Auto-fills & auto-navigates Steps 1-3")
        print("  Uploads files in Step 4, then stops for payment")
        print("═"*64 + "\n")

        i = 1
        try:
            while i <= self.total:
                try:
                    result = self.run_one(i)
                except KeyboardInterrupt:
                    print("\n  Stopped."); break
                except Exception as e:
                    self.fail += 1
                    log.error(f"  Entry {i} error: {e}", exc_info=True)
                    result = "skip"

                if result == "done":
                    self.ok += 1
                    print(f"\n  ✅  Entry {i}/{self.total} done.")
                else:
                    self.fail += 1
                    print(f"\n  ⚠️   Entry {i} skipped.")

                i += 1
                if i <= self.total:
                    ans = input(f"\n  Continue to entry {i}/{self.total}? [Y/n]  > ").strip().lower()
                    if ans in ("n","no","q","quit"):
                        print(f"  Stopped after entry {i-1}."); break
                    print()
        finally:
            print("\n" + "═"*64)
            print(f"  Done  —  ✅ {self.ok} completed  |  ❌ {self.fail} failed")
            print(f"  Log: admission_bot.log")
            print("═"*64+"\n")
            try: self.driver.quit()
            except: pass


# ══════════════════════════════════════════════════════════════════════════════
#  CLI
# ══════════════════════════════════════════════════════════════════════════════

def main():
    print("\n" + "═"*64)
    print("  Admission Portal — Auto-Fill Bot (Kerala Edition)")
    print("═"*64)

    while True:
        url = input("\n  Enter the form URL  > ").strip()
        if url.startswith(("http://","https://")): break
        print("  Must start with http:// or https://")

    while True:
        try:
            n = int(input("\n  How many entries? (e.g. 40)  > ").strip())
            if n >= 1: break
        except ValueError: pass
        print("  Enter a positive number")

    print("\n  File for document uploads (10th/11th/12th/Aadhaar).")
    while True:
        img = input("  Full path to image/PDF  > ").strip().strip("'\"")
        if os.path.isfile(img): break
        print(f"  Not found: {img!r}")

    print(f"\n  URL     : {url}")
    print(f"  Entries : {n}")
    print(f"  File    : {img}")
    print("  Payment : manual (bot stops there)\n")

    if input("  Start? [Y/n]  > ").strip().lower() not in ("","y","yes"):
        print("Aborted."); return

    AdmissionBot(url, img, n).run()


if __name__ == "__main__":
    main()