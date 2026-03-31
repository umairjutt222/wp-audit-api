from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import requests
from bs4 import BeautifulSoup
import time

app = FastAPI()

# CORS (VERY IMPORTANT)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {"status": "API Running"}

@app.get("/audit")
def audit(url: str):
    try:
        start = time.time()
        response = requests.get(url, timeout=10)
        load_time = round(time.time() - start, 2)

        soup = BeautifulSoup(response.text, "html.parser")

        title = soup.title.string if soup.title else "Missing"
        meta_desc = soup.find("meta", attrs={"name": "description"})
        meta_desc = meta_desc["content"] if meta_desc else "Missing"

        h1_tags = len(soup.find_all("h1"))

        score = 100
        suggestions = []

        if meta_desc == "Missing":
            score -= 20
            suggestions.append("Add meta description")

        if h1_tags == 0:
            score -= 15
            suggestions.append("Add H1 tag")

        if load_time > 3:
            score -= 20
            suggestions.append("Improve website speed")

        return {
            "status": response.status_code,
            "load_time": load_time,
            "title": title,
            "meta_description": meta_desc,
            "h1_count": h1_tags,
            "seo_score": score,
            "suggestions": suggestions
        }

    except Exception as e:
        return {"error": str(e)}
