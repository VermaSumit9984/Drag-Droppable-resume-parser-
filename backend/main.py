
from fastapi import FastAPI, File, UploadFile, Form
import pdfplumber
import spacy
import re
import requests
from bs4 import BeautifulSoup

app = FastAPI()

# Load transformer-based NLP model
nlp = spacy.load("en_core_web_trf")  

# Large list of tech & non-tech skills
SKILLS_DB = {
    "Python", "Machine Learning", "Deep Learning", "FastAPI", "Java", "C++",
    "React", "Django", "SQL", "JavaScript", "HTML", "CSS", "Flask", "TensorFlow",
    "Keras", "Pandas", "NumPy", "Hadoop", "AWS", "Azure", "DevOps", "Linux", "Docker"
}

# Function to extract email
def extract_email(text):
    match = re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", text)
    return match.group(0) if match else "Not Found"

# Function to extract phone
def extract_phone(text):
    match = re.search(r"\+?\d{10,13}", text)
    return match.group(0) if match else "Not Found"

# Improved function to extract name
def extract_name(text):
    doc = nlp(text)

    # Using Named Entity Recognition (NER)
    for ent in doc.ents:
        if ent.label_ == "PERSON":
            return ent.text  

    # If NER fails, use regex-based extraction (capitalized words at the beginning)
    match = re.search(r"(?m)^[A-Z][a-z]+\s[A-Z][a-z]+", text)
    return match.group(0) if match else "Not Found"

# Function to extract skills
def extract_skills(text):
    doc = nlp(text)
    found_skills = set()

    for token in doc:
        if token.lemma_.lower() in SKILLS_DB:  # Use lemmatization
            found_skills.add(token.lemma_)

    for chunk in doc.noun_chunks:
        if any(skill.lower() in chunk.text.lower() for skill in SKILLS_DB):
            found_skills.add(chunk.text)

    return list(found_skills) if found_skills else ["Not Found"]

# Function to determine profile type
def extract_profile(text):
    tech_keywords = ["developer", "engineer", "programmer", "AI", "data scientist"]
    non_tech_keywords = ["manager", "HR", "marketing", "sales"]
    
    if any(word in text.lower() for word in tech_keywords):
        return "Tech"
    elif any(word in text.lower() for word in non_tech_keywords):
        return "Non-Tech"
    return "Unknown"



# Function to extract experience (years and months separately)
def extract_experience(text):
    year_match = re.search(r"(\d+)\s*(years|yrs|year|yr)", text, re.IGNORECASE)
    month_match = re.search(r"(\d+)\s*(months|month)", text, re.IGNORECASE)

    years = int(year_match.group(1)) if year_match else 0
    months = int(month_match.group(1)) if month_match else 0

    if years == 0 and months == 0:
        return "Not Found"

    return f"{years} years, {months} months"

# Function to parse resume text
def parse_resume(text):
    return {
        "name": extract_name(text),
        "profile": extract_profile(text),
        "email": extract_email(text),
        "phone": extract_phone(text),
        "skills": extract_skills(text),
        "experience": extract_experience(text),
    }


# API to parse PDF
@app.post("/parse-pdf")
async def parse_pdf(file: UploadFile = File(...)):
    with pdfplumber.open(file.file) as pdf:
        text = " ".join([page.extract_text() or "" for page in pdf.pages if page.extract_text()])
    
    return parse_resume(text)

# API to parse text from URL
@app.post("/parse-url")
async def parse_url(url: str = Form(...)):
    try:
        response = requests.get(url)#use of Beautifulsoup
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        text = soup.get_text(separator=" ")

        return parse_resume(text)
    except Exception as e:
        return {"error": str(e)}
