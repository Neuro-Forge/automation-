"""
╔══════════════════════════════════════════════════════════════════════╗
║   Al Azhar Admission Portal — Auto-Fill Bot  (Kerala Edition v2)    ║
║                                                                      ║
║   FULLY AUTOMATIC — bot fills AND clicks all nav buttons             ║
║   Stops ONLY at the payment section (UPI / QR code)                 ║
║                                                                      ║
║   FLOW:                                                              ║
║   1. Bot fills Step 1 → clicks "Geometric Location" automatically    ║
║   2. Bot fills Step 2 → clicks "Kinship Bonds" automatically         ║
║   3. Bot fills Step 3 → clicks "Academic Portfolio" automatically    ║
║   4. Bot uploads files in Step 4                                     ║
║   5. ⛔ STOPS — YOU complete the payment (UPI/QR) manually           ║
║   6. Press ENTER → "Continue to next entry? [Y/n]"                   ║
║                                                                      ║
║   INSTALL:  pip install selenium faker webdriver-manager             ║
║   RUN:      python admission_form_bot.py                             ║
╚══════════════════════════════════════════════════════════════════════╝
"""

import os, sys, time, random, logging
from datetime import datetime, timedelta

# ── deps ──────────────────────────────────────────────────────────────────────
try:
    from faker import Faker
except ImportError:
    sys.exit("❌  Run: pip install faker")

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
    sys.exit("❌  Run: pip install selenium")

try:
    from webdriver_manager.chrome import ChromeDriverManager
    from webdriver_manager.firefox import GeckoDriverManager
    WDM = True
except ImportError:
    WDM = False

# ── logging ───────────────────────────────────────────────────────────────────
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
#  EXPANDED KERALA NAME & ADDRESS DATA
# ══════════════════════════════════════════════════════════════════════════════

KERALA_MALE_FIRST = [
    # A
    "Aadil", "Aakash", "Aarin", "Aarjun", "Aashiq", "Aashish", "Aavin",
    "Abidev", "Abijith", "Abhijith", "Abhilash", "Abhimanyu", "Abhin",
    "Abhinand", "Abhinav", "Abhiram", "Abhishek", "Adarsh", "Adharsh",
    "Adil", "Adithya", "Adithyan", "Adityan", "Ajay", "Ajish", "Ajmal",
    "Ajnas", "Ajsal", "Akash", "Akhin", "Akhil", "Akshay", "Alan",
    "Albin", "Aldrin", "Alfiyan", "Alind", "Alin", "Alvin", "Alwin",
    "Amaan", "Amith", "Amjad", "Amlan", "Anand", "Aneesh", "Anees",
    "Anil", "Anis", "Anish", "Anjal", "Anoop", "Anshad", "Anshil",
    "Anson", "Antony", "Anu", "Anuj", "Anujith", "Anupam", "Arjun",
    "Arjunraj", "Arshad", "Arshak", "Arshan", "Arun", "Arunkumar",
    "Aseel", "Ashin", "Ashique", "Ashnav", "Ashwin", "Asif", "Aswin",
    "Athil", "Athiraj", "Athiyan", "Athul", "Atif", "Augustin",
    # B
    "Babu", "Badusha", "Basil", "Benny", "Bibin", "Bijin", "Bijo",
    "Biju", "Bijukumar", "Binish", "Bino", "Binson", "Blesson", "Bobby",
    "Boby", "Boopesh",
    # C-D
    "Christy", "Cibin", "Ciby", "Clyde", "Deepak", "Denis", "Denny",
    "Dev", "Devaprasad", "Devdas", "Devnath", "Devraj", "Dibin",
    "Dileep", "Diljith", "Dilshad", "Dinto", "Dinu", "Dipin", "Divin",
    # E-F
    "Edwin", "Eldho", "Eldhose", "Emil", "Emin", "Fabin", "Fahad",
    "Faheez", "Faiz", "Faizan", "Faizal", "Faris", "Farook", "Fasil",
    "Febin", "Felix", "Fenil", "Feroz", "Firoz", "Fiyaz",
    # G
    "George", "Gireesh", "Gokul", "Gopal", "Gopakumar", "Gopikrishna",
    "Govind", "Govindraj",
    # H
    "Habeeb", "Haneef", "Hani", "Harikrishna", "Harikumar",
    "Harisankar", "Harish", "Harishkumar", "Haroon", "Harshad",
    "Hashim", "Hisham", "Hrithik",
    # I-J
    "Ibin", "Ijas", "Ikbal", "Irfan", "Ishaan", "Ismail", "Jain",
    "Jaison", "Jaiswal", "Jithin", "Jithinkumar", "Joel", "Jomin",
    "Jobin", "Joel", "John", "Johnkutty", "Jose", "Justin",
    # K
    "Kiran", "Kishore", "Kris", "Krishna", "Krishnadev", "Krishnadas",
    "Krishnakumar", "Krishnaraj",
    # L
    "Lijo", "Lijosh", "Lijin", "Lijon", "Likhit", "Linju", "Livin",
    "Liyaqath", "Lokesh",
    # M
    "Madhav", "Madhavan", "Mahesh", "Maneesh", "Manikandan", "Manoj",
    "Manojkumar", "Manu", "Manukrishna", "Midhun", "Midhilaj",
    "Mihail", "Milan", "Minhaj", "Mithun", "Mohammed", "Mohan",
    "Muhammed", "Mubarak", "Mujeeb", "Mubin",
    # N
    "Nandhu", "Nandakumar", "Nandakishore", "Naveen", "Naveenkumar",
    "Nihal", "Nikhil", "Nikhilesh", "Nilesh", "Nishanth", "Nishil",
    "Nithesh", "Nithin", "Noel", "Noufal",
    # P-R
    "Pavan", "Pranav", "Pranavkrishna", "Prasanth", "Prasoon",
    "Praveen", "Praveenkumar", "Prijo", "Rajeev", "Rajesh",
    "Rajeshkumar", "Raju", "Rakesh", "Rakeshkumar", "Ratheesh",
    "Rithesh", "Riyaz", "Robin", "Rohit", "Roshan", "Roshin",
    # S
    "Sachin", "Sahal", "Sahil", "Saheer", "Sai", "Sajin", "Sajan",
    "Sakhil", "Samir", "Samuel", "Sandeep", "Sandeepkumar", "Sandip",
    "Santhosh", "Santhoshkumar", "Sarath", "Sarathchandran", "Sarin",
    "Savio", "Selvin", "Shafin", "Shahid", "Shahin", "Shajahan",
    "Shaneeb", "Shanid", "Sharaf", "Sharon", "Shawn", "Shijo",
    "Shijin", "Shijith", "Shijukumar", "Shyam", "Shyamkumar",
    "Sijin", "Silin", "Sivin", "Sooraj", "Soorajkumar", "Sreejith",
    "Sreekanth", "Sreeram", "Sreerag", "Subash", "Sudheesh",
    "Sudheer", "Suraj", "Surajkumar", "Sushanth",
    # T-V
    "Tijo", "Timon", "Tinu", "Tomson", "Tony", "Unni", "Varun",
    "Varunkumar", "Vibin", "Vignesh", "Vijay", "Vijesh", "Vikas",
    "Vineeth", "Vishnu", "Vishnudev", "Vishnuprasad", "Vivek",
    "Vivekraj", "Vyshak",
]

KERALA_FEMALE_FIRST = [
    # A
    "Abhijitha", "Abhilasha", "Abhirami", "Abida", "Adithya", "Afna",
    "Afreen", "Afsana", "Agitha", "Ahalya", "Aishwarya", "Aksa",
    "Aleena", "Aleesha", "Alfiya", "Alina", "Alisha", "Aliya",
    "Amala", "Ameena", "Amitha", "Ammu", "Amritha", "Ana", "Anagha",
    "Ancy", "Aneeta", "Aneeshya", "Anisha", "Anjali", "Anjana",
    "Anjitha", "Annu", "Anu", "Anuja", "Anupama", "Anusha",
    "Anusree", "Archana", "Ardra", "Arunima", "Arya", "Aryalakshmi",
    "Ashitha", "Ashmi", "Ashmitha", "Asna", "Athira", "Ayesha",
    "Ayisha",
    # B
    "Babitha", "Beena", "Bhagyalakshmi", "Bhavana", "Bindhu",
    "Blessy", "Bleena",
    # C-D
    "Chithra", "Chithralekha", "Deepa", "Deepika", "Deepthi",
    "Devika", "Divya", "Divyalakshmi", "Drishya",
    # E-F
    "Elsa", "Elsamma", "Fathima", "Fathimath", "Femy",
    # G
    "Gayathri", "Gayathrilakshmi", "Geethu", "Geethanjali",
    "Gopika", "Gowri", "Greeshma",
    # H
    "Hana", "Haseena", "Hema", "Hemalatha",
    # I-J
    "Indu", "Indulekha", "Irin", "Irshana", "Janaki", "Jasna",
    "Jasmine", "Jaya", "Jayalakshmi", "Jayasree", "Jisha", "Jyothi",
    "Jyothilakshmi",
    # K
    "Kala", "Kalaivani", "Kamala", "Kavitha", "Keerthi",
    "Keerthilakshmi", "Krishnapriya",
    # L
    "Lakshmi", "Lakshmidevi", "Latha", "Lekha", "Liji", "Lijitha",
    "Linda", "Lisha", "Liya", "Liyamol",
    # M
    "Madhuri", "Malu", "Manjusha", "Manitha", "Meera", "Meeralakshmi",
    "Megha", "Meghana", "Merin", "Mily", "Minu", "Misha", "Mithila",
    "Monika",
    # N
    "Nandana", "Nanditha", "Nandhini", "Nasrin", "Navya", "Neha",
    "Neethu", "Nidhi", "Nimisha", "Nisha", "Nishitha", "Nithya",
    "Niya", "Niyamol",
    # P
    "Padmaja", "Padmalakshmi", "Parvathi", "Pooja", "Poornima",
    "Prathima", "Preethi", "Priya", "Priyanka", "Priyalakshmi",
    # R
    "Raji", "Rakhi", "Ranjitha", "Rasmi", "Rathi", "Renu", "Reshma",
    "Revathi", "Riya", "Riyamol", "Roselin", "Rosemary", "Rosemol",
    "Roshni",
    # S
    "Sajitha", "Sandhya", "Sangeetha", "Sanjana", "Saranya",
    "Sarika", "Sarithadevi", "Seema", "Shahana", "Shamna",
    "Shamitha", "Sharanya", "Sharon", "Sheeba", "Sheela", "Shilpa",
    "Shiny", "Shreya", "Shruthi", "Shyamala", "Sindhu", "Smitha",
    "Sneha", "Soorya", "Soumya", "Sreedevi", "Sreeja", "Sreelakshmi",
    "Sreelatha", "Sreevidya", "Subha", "Sudha", "Suja", "Sujitha",
    "Sumitha", "Sunitha", "Swapna", "Swathi",
    # T-Y
    "Tessy", "Theertha", "Thankamani", "Uma", "Usha", "Varsha",
    "Vasudha", "Vidya", "Vijayalakshmi", "Vinitha", "Vishnupriya",
    "Yamuna",
]

KERALA_MALE_PARENT = [
    # Father-specific names (more formal/older generation)
    "Abdurahiman", "Aboobacker", "Aboobakkar", "Abraham", "Achutha",
    "Antony", "Appunni", "Ashokan", "Augustin",
    "Baburaj", "Balakrishnan", "Balachandran", "Babumon",
    "Chandrasekharan", "Chandraprakash", "Chandran",
    "Damodaran", "Devadas", "Dinesh", "Divakaran",
    "Gangadharan", "George", "Gireeshan", "Gopalakrishnan",
    "Haridasan", "Haridas", "Hariharan",
    "Ibrahim", "Ittichen",
    "Jacob", "Jayan", "Jayarajan", "Johny", "Jose", "Joseph", "Josy",
    "Kesavan", "Krishnakumar", "Krishnapillai", "Kumaran", "Kuriakose",
    "Lal", "Lijo",
    "Madhavan", "Mahadevan", "Manoj", "Mathew", "Mohammed",
    "Muraleedharan", "Murali", "Muralidas",
    "Narayanan", "Neelakantan",
    "Padmanabhan", "Parameshwaran", "Philip", "Prakashan", "Pradeep",
    "Raghavan", "Raghunathan", "Rajendran", "Rajkumar", "Ramachandran",
    "Ramakrishnan", "Rajan", "Rajeev", "Rajesh", "Ramesh",
    "Saji", "Sajikumar", "Santhosh", "Satheesh", "Sathyaprakash",
    "Sasidharan", "Sethumadhavan", "Shaji", "Shajahan", "Shereef",
    "Sidharthan", "Sivadasam", "Sivarajan", "Sivaprasad", "Subhash",
    "Sudhakaran", "Suresh", "Sreekumar", "Sreedharan",
    "Thankachan", "Thomas", "Thomaskutty",
    "Unnikrishnan", "Unniraj",
    "Varghese", "Vijayan", "Vijayakumar", "Vinod", "Viswanathan",
]

KERALA_FEMALE_PARENT = [
    # Mother-specific names (older generation)
    "Ammini", "Ambika", "Ammu", "Anitha", "Annamma", "Asha",
    "Beena", "Bindhu", "Bindu",
    "Chithra", "Chithralekha",
    "Deepa", "Devaki", "Dhanya",
    "Girija", "Geetha", "Geetharani",
    "Indira", "Indulekha",
    "Jaya", "Jayasree", "Jayalakshmi", "Jyothi",
    "Kala", "Kalyani", "Kamala", "Kamalam", "Kavitha", "Karthyayani",
    "Lakshmi", "Lathika", "Leela", "Leelamma",
    "Madhavi", "Malathi", "Mallika", "Mary", "Meena", "Meenakshi",
    "Meera", "Mini", "Molly",
    "Nirmala", "Nisha",
    "Omana",
    "Padma", "Padmavathi", "Parvathi", "Pathmavathi", "Ponnamma",
    "Radha", "Rajalakshmi", "Rajani", "Rajitha", "Rani", "Revathi",
    "Rohini", "Rosamma",
    "Sarada", "Saritha", "Sarojam", "Sarojini", "Saroja", "Savithri",
    "Seena", "Sheeba", "Sheela", "Shylaja", "Sobha", "Sobhana",
    "Sreelatha", "Sreedevi", "Sreedha", "Sudha", "Sulochana",
    "Sumathi", "Sumithra", "Sunitha", "Suseela",
    "Thankamma", "Thresia",
    "Usha",
    "Vasantha", "Vasanthakumari", "Vidya", "Vijayalakshmi",
]

KERALA_SURNAMES = [
    # Hindu surnames
    "Nair", "Menon", "Pillai", "Varma", "Kurup", "Panikkar",
    "Namboothiri", "Thampi", "Kaimal", "Unnithan", "Pothuval",
    "Ezhuthachan", "Nambiar", "Warrier",
    # Christian surnames
    "Thomas", "Mathew", "George", "Abraham", "Jacob", "Kurian",
    "Joseph", "Paul", "Philip", "John", "Samuel", "Simon",
    "Chacko", "Varghese", "Ittoop", "Oommen", "Raju",
    # Muslim surnames
    "Ali", "Hassan", "Hussain", "Ibrahim", "Rashid", "Salam",
    "Rahman", "Hameed", "Shereef", "Basheer", "Kabeer",
    # Common surnames
    "Babu", "Rajan", "Suresh", "Ramesh", "Kumar", "Krishnan",
    "Mohan", "Vijayan", "Gopalan", "Chandran", "Das",
    "Shaji", "Saji", "Biju", "Liju", "Sinu", "Raj",
]

# ── Kerala places (district, city) ───────────────────────────────────────────
KERALA_PLACES = [
    ("Thiruvananthapuram", "Thiruvananthapuram"),
    ("Thiruvananthapuram", "Neyyattinkara"),
    ("Thiruvananthapuram", "Attingal"),
    ("Thiruvananthapuram", "Varkala"),
    ("Kollam",             "Kollam"),
    ("Kollam",             "Punalur"),
    ("Kollam",             "Karunagappally"),
    ("Pathanamthitta",     "Pathanamthitta"),
    ("Pathanamthitta",     "Thiruvalla"),
    ("Pathanamthitta",     "Adoor"),
    ("Alappuzha",          "Alappuzha"),
    ("Alappuzha",          "Cherthala"),
    ("Alappuzha",          "Kayamkulam"),
    ("Kottayam",           "Kottayam"),
    ("Kottayam",           "Changanacherry"),
    ("Kottayam",           "Ettumanoor"),
    ("Kottayam",           "Pala"),
    ("Idukki",             "Thodupuzha"),
    ("Idukki",             "Munnar"),
    ("Idukki",             "Adimali"),
    ("Ernakulam",          "Kochi"),
    ("Ernakulam",          "Aluva"),
    ("Ernakulam",          "Perumbavoor"),
    ("Ernakulam",          "Angamaly"),
    ("Ernakulam",          "Muvattupuzha"),
    ("Thrissur",           "Thrissur"),
    ("Thrissur",           "Chalakudy"),
    ("Thrissur",           "Irinjalakuda"),
    ("Palakkad",           "Palakkad"),
    ("Palakkad",           "Ottappalam"),
    ("Palakkad",           "Shoranur"),
    ("Malappuram",         "Malappuram"),
    ("Malappuram",         "Manjeri"),
    ("Malappuram",         "Perinthalmanna"),
    ("Malappuram",         "Tirur"),
    ("Malappuram",         "Ponnani"),
    ("Kozhikode",          "Kozhikode"),
    ("Kozhikode",          "Feroke"),
    ("Kozhikode",          "Vadakara"),
    ("Wayanad",            "Kalpetta"),
    ("Wayanad",            "Mananthavady"),
    ("Kannur",             "Kannur"),
    ("Kannur",             "Thalassery"),
    ("Kasaragod",          "Kasaragod"),
]

KERALA_LOCALITIES = [
    # Thiruvananthapuram
    "Peroorkada", "Vattiyoorkavu", "Kazhakkoottam", "Pattom",
    "Kesavadasapuram", "Nalanchira", "Thampanoor", "Kowdiar",
    "Pappanamcode", "Nemom", "Sreekaryam", "Ulloor", "Kaithamukku",
    "Palayam", "Vazhuthacaud", "Poojappura", "Thirumala",
    # Ernakulam / Kochi
    "Kadavanthara", "Edappally", "Vytilla", "Kakkanad", "Thrikkakara",
    "Aluva", "Perumbavoor", "Angamaly", "Kaloor", "Vyttila",
    "Palarivattom", "Ernakulam North", "Panampilly Nagar", "Thevara",
    "Tripunithura", "Maradu", "Eloor", "Manjummel",
    # Thrissur
    "Chalakudy", "Irinjalakuda", "Ollur", "Kodakara",
    "Cherpu", "Kunnamkulam",
    # Kozhikode
    "Palayam", "Nadakkave", "Feroke", "Beypore", "Calicut University",
    "West Hill", "Chevayur", "Thiruvambady",
    # Malappuram
    "Tirur", "Perinthalmanna", "Manjeri", "Ponnani", "Nilambur",
    "Tanur", "Valanchery",
    # Kollam
    "Mundakkal", "Chinnakada", "Kottarakkara", "Anchal",
    "Punalur", "Karunagappally",
    # Alappuzha
    "Cherthala", "Ambalapuzha", "Haripad", "Kayamkulam",
    # Kottayam
    "Changanacherry", "Ettumanoor", "Pala", "Thodupuzha",
    "Vaikom", "Kanjirappally",
    # Palakkad
    "Ottappalam", "Shoranur", "Mannarkkad", "Chittur",
    # Kannur
    "Thalassery", "Mattannur", "Payyanur", "Iritty",
    # Kasaragod
    "Kasaragod", "Kanhangad", "Nileshwar",
]

KERALA_STREET_TYPES = [
    "Road", "Lane", "Nagar", "Colony", "Junction", "Puram",
    "Nada", "Parambu", "Tharavadu", "Veedu Nagar",
    "Street", "Avenue", "Cross Road", "Main Road", "Bye Lane",
]

OCCUPATIONS = [
    "Government Employee", "KSRTC Driver", "Kerala Police Officer",
    "Teacher", "High School Teacher", "College Lecturer", "Headmaster",
    "Farmer", "Rubber Tapper", "Coconut Farmer", "Paddy Farmer",
    "Business Owner", "Textile Shop Owner", "Grocery Shop Owner",
    "Driver", "Autorickshaw Driver", "Taxi Driver", "Bus Driver",
    "Electrician", "Carpenter", "Plumber", "Mason", "Welder",
    "Nurse", "Staff Nurse", "ANM", "ASHA Worker",
    "Doctor", "Ayurvedic Doctor", "Homeopathy Doctor",
    "Engineer", "Civil Engineer", "Electrical Engineer",
    "Accountant", "Chartered Accountant",
    "Lawyer", "Advocate",
    "Army Officer", "Navy Officer", "Air Force Officer",
    "Bank Employee", "SBI Employee", "Kerala Gramin Bank Employee",
    "Shop Owner", "Contractor", "Building Contractor",
    "Daily Wage Worker", "Fisherman", "Coir Worker",
    "Retired Government Employee", "Retired Teacher",
    "Gulf Employee", "NRI Worker",
    "Ayah", "Cook", "Security Guard",
]

SOURCE_OPTIONS = ["Social media", "Newspaper advertisement", "Digital marketing", "Others"]
BLOOD_OPTIONS  = ["A+", "A-", "B+", "B-", "O+", "O-", "AB+", "AB-"]
RELIGIONS      = ["Hindu", "Islam", "Christian", "Hindu", "Islam", "Hindu"]  # weighted

# Exact field IDs from live DOM inspection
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


# ══════════════════════════════════════════════════════════════════════════════
#  KERALA DATA GENERATORS
# ══════════════════════════════════════════════════════════════════════════════

def kerala_male_name() -> str:
    return f"{random.choice(KERALA_MALE_FIRST)} {random.choice(KERALA_SURNAMES)}"

def kerala_female_name() -> str:
    return f"{random.choice(KERALA_FEMALE_FIRST)} {random.choice(KERALA_SURNAMES)}"

def kerala_father_name() -> str:
    return f"{random.choice(KERALA_MALE_PARENT)} {random.choice(KERALA_SURNAMES)}"

def kerala_mother_name() -> str:
    return f"{random.choice(KERALA_FEMALE_PARENT)} {random.choice(KERALA_SURNAMES)}"

def kerala_address(city: str, district: str) -> str:
    house   = f"{random.randint(1,99)}/{random.choice(['A','B','C','D','E','F',''])}"
    house   = house.rstrip("/")
    locality = random.choice(KERALA_LOCALITIES)
    street   = random.choice(KERALA_STREET_TYPES)
    pin      = "6" + "".join(str(random.randint(0, 9)) for _ in range(5))
    return f"{house}, {locality} {street}, {city}, {district} District, Kerala - {pin}"

def gmail_address(name: str) -> str:
    parts = name.lower().split()
    first = parts[0]
    last  = parts[-1] if len(parts) > 1 else ""
    sep   = random.choice(["", ".", "_"])
    num   = random.choice([
        str(random.randint(1990, 2007)),
        str(random.randint(1, 999)),
        "",
    ])
    styles = [
        f"{first}{sep}{last}{num}@gmail.com",
        f"{first}{num}@gmail.com",
        f"{first}{sep}{last[0] if last else ''}{random.randint(10,99)}@gmail.com",
        f"{first}{last}{random.randint(1,9)}@gmail.com",
    ]
    # clean up any double separators
    addr = random.choice(styles).replace("..", ".").replace("__", "_")
    return addr


# ══════════════════════════════════════════════════════════════════════════════
#  STUDENT DATA MODEL
# ══════════════════════════════════════════════════════════════════════════════

class Student:
    def __init__(self):
        g = random.choice(["male", "female"])
        self.name    = kerala_male_name() if g == "male" else kerala_female_name()
        age          = random.randint(17, 22)
        dob          = datetime.now() - timedelta(days=age*365 + random.randint(0, 364))
        self.dob_iso = dob.strftime("%Y-%m-%d")
        self.gender  = "Male" if g == "male" else "Female"
        self.aadhaar = "".join(str(random.randint(0,9)) for _ in range(12))
        self.phone   = "9" + "".join(str(random.randint(0,9)) for _ in range(9))
        self.email   = gmail_address(self.name)
        self.blood   = random.choice(BLOOD_OPTIONS)
        self.religion = random.choice(RELIGIONS)

        district, city = random.choice(KERALA_PLACES)
        self.state    = "Kerala"
        self.city     = city
        self.district = district
        self.perm     = kerala_address(city, district)
        self.corr     = kerala_address(city, district)

        self.father  = kerala_father_name()
        self.f_mob   = "9" + "".join(str(random.randint(0,9)) for _ in range(9))
        self.f_occ   = random.choice(OCCUPATIONS)

        self.mother  = kerala_mother_name()
        self.m_mob   = "8" + "".join(str(random.randint(0,9)) for _ in range(9))
        self.m_occ   = random.choice(OCCUPATIONS)

        self.guardian = self.father
        self.g_mob    = self.f_mob
        self.upi_txn  = "".join(str(random.randint(0,9)) for _ in range(12))

    def summary(self) -> str:
        return (
            f"  Student  : {self.name}  ({self.gender})\n"
            f"  DOB      : {self.dob_iso}  |  Blood: {self.blood}  |  {self.religion}\n"
            f"  Phone    : {self.phone}\n"
            f"  Email    : {self.email}\n"
            f"  Aadhaar  : {self.aadhaar}\n"
            f"  Address  : {self.perm}\n"
            f"  Father   : {self.father}  ({self.f_mob})  —  {self.f_occ}\n"
            f"  Mother   : {self.mother}  ({self.m_mob})  —  {self.m_occ}"
        )


# ══════════════════════════════════════════════════════════════════════════════
#  BROWSER SETUP
# ══════════════════════════════════════════════════════════════════════════════

def make_driver():
    try:
        opts = webdriver.ChromeOptions()
        opts.add_argument("--start-maximized")
        opts.add_argument("--disable-notifications")
        opts.add_argument("--disable-blink-features=AutomationControlled")
        opts.add_experimental_option("excludeSwitches", ["enable-automation"])
        opts.add_experimental_option("useAutomationExtension", False)
        svc    = CS(ChromeDriverManager().install()) if WDM else None
        driver = webdriver.Chrome(service=svc, options=opts) if svc else webdriver.Chrome(options=opts)
        driver.execute_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined})")
        log.info("✅  Chrome started")
        return driver
    except Exception as e:
        log.warning(f"Chrome failed: {e}")
    try:
        opts   = webdriver.FirefoxOptions()
        svc    = FS(GeckoDriverManager().install()) if WDM else None
        driver = webdriver.Firefox(service=svc, options=opts) if svc else webdriver.Firefox(options=opts)
        log.info("✅  Firefox started")
        return driver
    except Exception as e:
        sys.exit(f"❌  No browser found: {e}")


# ══════════════════════════════════════════════════════════════════════════════
#  LOW-LEVEL FILL HELPERS  (all use exact element ID)
# ══════════════════════════════════════════════════════════════════════════════

def _get(driver, eid: str):
    try:
        return driver.find_element(By.ID, eid)
    except NoSuchElementException:
        return None

def _show(driver, el):
    driver.execute_script(
        "arguments[0].style.cssText='display:block!important;"
        "visibility:visible!important;opacity:1!important;';", el)

def fill_text(driver, eid: str, value: str) -> bool:
    el = _get(driver, eid)
    if el is None:
        return False
    try:
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
        try: el.click()
        except: pass
        el.clear()
        el.send_keys(value)
        return True
    except (ElementNotInteractableException, ElementClickInterceptedException):
        driver.execute_script(
            "arguments[0].value='';"
            "arguments[0].value=arguments[1];"
            "arguments[0].dispatchEvent(new Event('input',{bubbles:true}));"
            "arguments[0].dispatchEvent(new Event('change',{bubbles:true}));",
            el, value)
        return True
    except Exception as e:
        log.warning(f"  ✗ #{eid}: {e}")
        return False

def fill_date(driver, eid: str, iso: str) -> bool:
    el = _get(driver, eid)
    if el is None: return False
    driver.execute_script(
        "arguments[0].value=arguments[1];"
        "arguments[0].dispatchEvent(new Event('input',{bubbles:true}));"
        "arguments[0].dispatchEvent(new Event('change',{bubbles:true}));",
        el, iso)
    return True

def fill_select(driver, eid: str, want: str) -> bool:
    el = _get(driver, eid)
    if el is None: return False
    try:
        sel  = Select(el)
        opts = sel.options
        for o in opts:
            if o.text.strip().lower() == want.lower():
                sel.select_by_visible_text(o.text); return True
        for o in opts:
            if want and want.lower() in o.text.lower():
                sel.select_by_visible_text(o.text); return True
        real = [o for o in opts
                if o.get_attribute("value") not in ("", None)
                and o.text.strip() not in (
                    "---------","----------","Select Add-on Course","Select Source")]
        if real:
            sel.select_by_visible_text(random.choice(real).text); return True
    except Exception as e:
        log.debug(f"  ✗ #{eid} select: {e}")
    return False

def fill_textarea(driver, eid: str, value: str) -> bool:
    el = _get(driver, eid)
    if el is None: return False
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

def fill_file(driver, eid: str, path: str) -> bool:
    el = _get(driver, eid)
    if el is None: return False
    try:
        _show(driver, el)
        el.send_keys(path)
        return True
    except Exception as e:
        log.debug(f"  ✗ #{eid} file: {e}")
        return False


# ══════════════════════════════════════════════════════════════════════════════
#  AUTO-CLICK NAVIGATION BUTTONS
# ══════════════════════════════════════════════════════════════════════════════

def click_nav_button(driver, label: str, timeout: int = 10) -> bool:
    """
    Find and click a <button> whose visible text contains `label`.
    Tries normal click first, JS click as fallback.
    """
    deadline = time.time() + timeout
    while time.time() < deadline:
        for btn in driver.find_elements(By.TAG_NAME, "button"):
            try:
                if label.lower() in btn.text.lower() and btn.is_displayed():
                    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", btn)
                    time.sleep(0.3)
                    try:
                        btn.click()
                    except:
                        driver.execute_script("arguments[0].click();", btn)
                    log.info(f"  ▶  Clicked '{btn.text.strip()}'")
                    return True
            except StaleElementReferenceException:
                pass
        time.sleep(0.5)
    log.warning(f"  ⚠  Button '{label}' not found within {timeout}s")
    return False


def wait_until_visible(driver, field_id: str, timeout: int = 15) -> bool:
    """Wait until a field with `field_id` is displayed (step transition confirmed)."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            el = _get(driver, field_id)
            if el and el.is_displayed():
                return True
        except StaleElementReferenceException:
            pass
        time.sleep(0.4)
    return False


# ══════════════════════════════════════════════════════════════════════════════
#  STEP FILLERS
# ══════════════════════════════════════════════════════════════════════════════

def fill_step1(driver, s: Student):
    log.info("  📝 Filling Step 1 — Identity")
    time.sleep(0.6)
    fill_select  (driver, ID_COURSE,   "Computer Science")          ; time.sleep(0.25)
    fill_select  (driver, ID_ADDON,    "")                          ; time.sleep(0.25)
    fill_select  (driver, ID_SOURCE,   random.choice(SOURCE_OPTIONS)); time.sleep(0.25)
    fill_text    (driver, ID_NAME,     s.name)                      ; time.sleep(0.25)
    fill_date    (driver, ID_DOB,      s.dob_iso)                   ; time.sleep(0.25)
    fill_select  (driver, ID_GENDER,   s.gender)                    ; time.sleep(0.25)
    fill_text    (driver, ID_AADHAR,   s.aadhaar)                   ; time.sleep(0.25)
    fill_text    (driver, ID_PHONE,    s.phone)                     ; time.sleep(0.25)
    fill_text    (driver, ID_EMAIL,    s.email)                     ; time.sleep(0.25)
    fill_select  (driver, ID_BLOOD,    s.blood)                     ; time.sleep(0.25)
    fill_text    (driver, ID_CATEGORY, s.religion)                  ; time.sleep(0.25)
    log.info("  ✅ Step 1 filled — clicking 'Geometric Location'")

def fill_step2(driver, s: Student):
    log.info("  📝 Filling Step 2 — Geographic")
    time.sleep(0.6)
    fill_textarea(driver, ID_PERM_ADDR, s.perm)  ; time.sleep(0.25)
    fill_textarea(driver, ID_CORR_ADDR, s.corr)  ; time.sleep(0.25)
    fill_text    (driver, ID_STATE,     s.state)  ; time.sleep(0.25)
    fill_text    (driver, ID_CITY,      s.city)   ; time.sleep(0.25)
    log.info("  ✅ Step 2 filled — clicking 'Kinship Bonds'")

def fill_step3(driver, s: Student):
    log.info("  📝 Filling Step 3 — Kinship")
    time.sleep(0.6)
    fill_text(driver, ID_FATHER_NAME, s.father)  ; time.sleep(0.25)
    fill_text(driver, ID_FATHER_MOB,  s.f_mob)   ; time.sleep(0.25)
    fill_text(driver, ID_FATHER_OCC,  s.f_occ)   ; time.sleep(0.25)
    fill_text(driver, ID_MOTHER_NAME, s.mother)  ; time.sleep(0.25)
    fill_text(driver, ID_MOTHER_MOB,  s.m_mob)   ; time.sleep(0.25)
    fill_text(driver, ID_MOTHER_OCC,  s.m_occ)   ; time.sleep(0.25)
    fill_text(driver, ID_GUARD_NAME,  s.guardian); time.sleep(0.25)
    fill_text(driver, ID_GUARD_MOB,   s.g_mob)   ; time.sleep(0.25)
    log.info("  ✅ Step 3 filled — clicking 'Academic Portfolio'")

def fill_step4_files(driver, s: Student, image_path: str):
    """Upload the 4 document files. STOPS before the payment section."""
    log.info("  📝 Filling Step 4 — Portfolio (files only)")
    time.sleep(0.6)
    fill_file(driver, ID_DOC_10,     image_path); time.sleep(0.4)
    fill_file(driver, ID_DOC_11,     image_path); time.sleep(0.4)
    fill_file(driver, ID_DOC_12,     image_path); time.sleep(0.4)
    fill_file(driver, ID_DOC_AADHAR, image_path); time.sleep(0.4)
    log.info("  ✅ Step 4 files uploaded")


# ══════════════════════════════════════════════════════════════════════════════
#  DISPLAY HELPER
# ══════════════════════════════════════════════════════════════════════════════

def _banner(msg: str):
    w = max(len(msg) + 4, 54)
    print("\n┌" + "─"*w + "┐")
    print(f"│  {msg:<{w-2}}  │")
    print("└" + "─"*w + "┘\n")


# ══════════════════════════════════════════════════════════════════════════════
#  MAIN BOT
# ══════════════════════════════════════════════════════════════════════════════

class AdmissionBot:

    def __init__(self, url: str, image_path: str, total: int):
        self.url        = url
        self.image_path = os.path.abspath(image_path)
        self.total      = total
        self.driver     = make_driver()
        self.wait       = WebDriverWait(self.driver, 30)
        self.ok         = 0
        self.fail       = 0

    def _load_fresh(self):
        self.driver.get(self.url)
        try:
            self.wait.until(EC.presence_of_element_located((By.ID, ID_COURSE)))
        except TimeoutException:
            log.warning("  id_course not found after load")
        time.sleep(2.0)

    def run_one(self, n: int) -> str:
        s = Student()
        print("\n" + "═"*62)
        print(f"  🎓  Entry  {n} / {self.total}")
        print("═"*62)
        print(s.summary())
        print("═"*62)

        self._load_fresh()

        # ── Step 1: fill → auto-click "Geometric Location" ────────────────
        fill_step1(self.driver, s)
        if not click_nav_button(self.driver, "Geometric Location"):
            log.error("  ❌ Could not click 'Geometric Location'")
            return "skip"
        # Confirm Step 2 loaded
        if not wait_until_visible(self.driver, ID_PERM_ADDR):
            log.error("  ❌ Step 2 fields not visible after clicking nav")
            return "skip"

        # ── Step 2: fill → auto-click "Kinship Bonds" ─────────────────────
        fill_step2(self.driver, s)
        if not click_nav_button(self.driver, "Kinship Bonds"):
            log.error("  ❌ Could not click 'Kinship Bonds'")
            return "skip"
        if not wait_until_visible(self.driver, ID_FATHER_NAME):
            log.error("  ❌ Step 3 fields not visible")
            return "skip"

        # ── Step 3: fill → auto-click "Academic Portfolio" ────────────────
        fill_step3(self.driver, s)
        if not click_nav_button(self.driver, "Academic Portfolio"):
            log.error("  ❌ Could not click 'Academic Portfolio'")
            return "skip"
        if not wait_until_visible(self.driver, ID_DOC_10):
            log.error("  ❌ Step 4 fields not visible")
            return "skip"

        # ── Step 4: upload files only ─────────────────────────────────────
        fill_step4_files(self.driver, s, self.image_path)

        # ── STOP — payment is manual ──────────────────────────────────────
        print("\n" + "═"*62)
        print("  📁  All files uploaded!")
        print("")
        print("  💳  PAYMENT — Please complete manually now:")
        print("      1. Scan the QR code or use UPI ID shown on screen")
        print("      2. Enter the 12-digit UPI Transaction ID")
        print("      3. Upload your payment screenshot")
        print("      4. Click  'Submit for Verification'")
        print("═"*62)
        print("")
        input("  ✅  Press ENTER after you submit the payment  > ")

        return "done"

    def run(self):
        print("\n" + "═"*62)
        print(f"  🎓  Al Azhar Auto-Fill Bot  —  {self.total} entries")
        print("═"*62)
        print("\n  Mode: FULLY AUTOMATIC")
        print("  • Bot fills Steps 1-3 and clicks all nav buttons")
        print("  • Bot uploads files in Step 4")
        print("  • YOU fill payment section manually")
        print("  • Press ENTER → 'Continue to next entry?' prompt\n")

        i = 1
        try:
            while i <= self.total:
                try:
                    result = self.run_one(i)
                except KeyboardInterrupt:
                    print("\n\n  ⛔  Stopped by user")
                    break
                except Exception as e:
                    self.fail += 1
                    log.error(f"  ❌ Error on entry {i}: {e}", exc_info=True)
                    result = "skip"

                if result == "done":
                    self.ok += 1
                    print(f"\n  ✅  Entry {i}/{self.total} done.")
                elif result == "skip":
                    self.fail += 1
                    print(f"\n  ⚠️   Entry {i} skipped.")

                i += 1

                if i <= self.total:
                    print("\n" + "─"*62)
                    ans = input(
                        f"  Continue to entry {i}/{self.total}? [Y/n]  > "
                    ).strip().lower()
                    if ans in ("n", "no", "q", "quit"):
                        print(f"\n  Stopped after entry {i-1}.")
                        break
                    print()

        finally:
            print("\n" + "═"*62)
            print("  📊  SESSION SUMMARY")
            print(f"  ✅  Completed : {self.ok}")
            print(f"  ❌  Failed    : {self.fail}")
            print(f"  📄  Log       : admission_bot.log")
            print("═"*62 + "\n")
            try: self.driver.quit()
            except: pass


# ══════════════════════════════════════════════════════════════════════════════
#  CLI
# ══════════════════════════════════════════════════════════════════════════════

def main():
    print("\n" + "═"*62)
    print("  Al Azhar Admission Portal — Auto-Fill Bot (Kerala v2)")
    print("═"*62)

    default_url = (
        "https://campusentrykerala.in/apply/alazhar/"
        "e4896906-fca9-487f-9791-e5f722bd8775/#apply"
    )
    print(f"\n  Default URL:\n  {default_url}")
    url_in = input("\n  Press ENTER to use default URL, or paste a new one:\n  > ").strip()
    url    = url_in if url_in.startswith("http") else default_url
    print(f"  ✓  URL: {url}")

    while True:
        try:
            n = int(input("\n  How many entries to fill? (e.g. 40)  > ").strip())
            if n >= 1: break
        except ValueError: pass
        print("  ⚠️  Enter a positive number")

    print("\n  File needed for document uploads (10th / 11th / 12th / Aadhaar).")
    while True:
        img = input("  Full path to your image/PDF  > ").strip().strip("'\"")
        if os.path.isfile(img): break
        print(f"  ⚠️  Not found: {img!r}")

    print(f"\n{'─'*62}")
    print(f"  URL     : {url}")
    print(f"  Entries : {n}")
    print(f"  File    : {img}")
    print(f"{'─'*62}")
    print("\n  ⚠️  Payment will NOT be auto-filled. You do it manually.\n")

    if input("  Start? [Y/n]  > ").strip().lower() not in ("", "y", "yes"):
        print("Aborted.")
        return

    AdmissionBot(url, img, n).run()


if __name__ == "__main__":
    main()