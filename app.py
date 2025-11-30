from flask import Flask, render_template, request
from ddgs import DDGS
import requests
from bs4 import BeautifulSoup
from transformers import pipeline, AutoTokenizer, AutoModelForSeq2SeqLM
import spacy
from collections import Counter
import re

app = Flask(__name__)

# --- CONFIG ---
tokenizer = AutoTokenizer.from_pretrained("sshleifer/distilbart-cnn-12-6")
model = AutoModelForSeq2SeqLM.from_pretrained("sshleifer/distilbart-cnn-12-6", use_safetensors=True)
summarizer = pipeline("summarization", model=model, tokenizer=tokenizer)
nlp = spacy.load("en_core_web_sm")


# --- HELPER FUNCTIONS ---
def get_search_results(query, max_results=5):
    results = []
    try:
        limit = int(max_results)
        with DDGS() as ddgs:
            ddg_gen = ddgs.text(query, max_results=limit)
            for r in ddg_gen:
                results.append({
                    "title": r['title'],
                    "href": r['href'],
                    "body": r['body']
                })
    except Exception as e:
        print(f"Search Error: {e}")
    return results

def scrape_website_text(url):
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
        response = requests.get(url, headers=headers, timeout=4)
        if response.status_code != 200: return None

        soup = BeautifulSoup(response.content, 'html.parser')
        for script in soup(["script", "style", "nav", "footer", "header", "aside", "form"]):
            script.extract()

        text = soup.get_text()
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = '\n'.join(chunk for chunk in chunks if chunk)
        return text
    except:
        return None

def generate_summary(text, length_setting="medium"):
    if not text or len(text) < 200: return "Content too short to summarize."

    if length_setting == "short":
        max_l, min_l = 60, 20
    elif length_setting == "long":
        max_l, min_l = 250, 100
    else:
        max_l, min_l = 130, 30

    try:
        truncated_text = text[:3000]
        summary_list = summarizer(truncated_text, max_length=max_l, min_length=min_l, do_sample=False)
        return summary_list[0]['summary_text']
    except Exception as e:
        return f"Summarization failed: {str(e)}"

def analyze_entities(text):
    doc = nlp(text[:5000])

    entities = {
        "ORG": [],   # Companies, agencies, institutions
        "GPE": [],   # Countries, cities, states
        "PERSON": [] # People
    }

    for ent in doc.ents:
        if ent.label_ in entities:
            entities[ent.label_].append(ent.text)

    # Deduplicate and take top 3 most common for each category
    final_entities = {}
    for label, items in entities.items():
        valid_items = [item for item in items if len(item) > 2]
        common = Counter(valid_items).most_common(3)
        final_entities[label] = [item[0] for item in common]

    # Calculate reading time
    word_count = len(text.split())
    read_time = max(1, round(word_count / 200))

    return final_entities, read_time


# --- ROUTES ---
@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        query = request.form.get('query')

        summary_len = request.form.get('summary_len', 'medium')
        num_results = request.form.get('num_results', 5)

        if not query: return render_template('index.html', error="Please enter a query.")

        # Search
        search_results = get_search_results(query, max_results=num_results)

        final_data = []

        for result in search_results:
            print(f"Processing: {result['title']}...")
            full_text = scrape_website_text(result['href'])

            if full_text:
                # Summarize
                result['summary'] = generate_summary(full_text, length_setting=summary_len)

                # Entity Extraction
                entities, read_time = analyze_entities(full_text)
                result['entities'] = entities
                result['read_time'] = read_time
            else:
                result['summary'] = "Could not scrape content."
                result['entities'] = {"ORG": [], "GPE": [], "PERSON": []}
                result['read_time'] = 0

            final_data.append(result)

        return render_template('index.html', query=query, results=final_data,
                             current_len=summary_len, current_num=num_results)

    return render_template('index.html')

if __name__ == '__main__':
    app.run(debug=True)