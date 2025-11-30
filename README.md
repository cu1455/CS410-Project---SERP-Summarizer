# SERP-Summarizer: Intelligent Meta-Search & Analysis Tool

## Project Overview
**SERP-Summarizer** is my CS410 course project designed to streamline the information-seeking process. Unlike traditional search engines that return a list of blue links, this tool fetches the top results, scrapes the full page content, and uses **Natural Language Processing (NLP)** to generate abstractive summaries and extract key entities (Organizations, Locations, People).

This tool bridges the gap between **Information Retrieval (IR)** and **Text Mining (TM)** by providing a comparative analysis dashboard for the query.

## Key Features
* **Meta-Search Engine:** Fetches live results using the DuckDuckGo API (Privacy focused, no API key required).
* **Intelligent Scraping:** Heuristics-based HTML parsing to extract main article content while removing ads, scripts, and navigation noise.
* **Abstractive Summarization:** Uses the **BART (Bidirectional and Auto-Regressive Transformers)** model to generate natural summaries, not just sentence extraction.
* **Named Entity Recognition (NER):** Uses **spaCy** to identify and classify real-world entities (Companies, Countries, Persons) mentioned in the text.
* **User Configuration:** User control over summary length (Short/Medium/Long) and search depth.

## Tech Stack
* **Frontend:** HTML5, CSS
* **Backend:** Python (Flask)
* **Information Retrieval:** `duckduckgo-search`, `requests`
* **Text Processing:** `BeautifulSoup4` (DOM Cleaning)
* **NLP Models:**
    * *Summarization:* `sshleifer/distilbart-cnn-12-6` (Hugging Face Transformers)
    * *NER:* `en_core_web_sm` (spaCy)

## Installation & Setup

### Prerequisites
* Python 3.8 or higher

### Step 1: Clone/Download
Download this project folder to your local machine.

### Step 2: Install Dependencies
Open your terminal in the project directory and run:
pip install -r requirements.txt

### Step 3: Download NLP Models
Run this command to download the spaCy language model:
python -m spacy download en_core_web_sm
*(Note: The BART summarization model (~300MB) will download automatically on the first run.)*

### Step 4: Run the Application
python app.py

Open your browser and go: http://127.0.0.1:5000/

## How It Works

1.  **Query Processing:** The user's input is sent to the backend via a POST request.
2.  **Retrieval Phase:** The app queries DuckDuckGo to get the top N URLs.
3.  **Extraction Phase:**
    * The app visits each URL asynchronously.
    * `BeautifulSoup` removes non-content tags (`<script>`, `<style>`, `<nav>`).
    * Text density analysis extracts the main body text.
4.  **Analysis Phase:**
    * **Summarization:** The text is truncated to fit the transformer's context window and passed to `DistilBART` to generate a summary based on the user's length setting.
    * **NER:** The text is passed to `spaCy`'s pipeline. It filters for specific labels (`ORG`, `GPE`, `PERSON`) and use `Counter` to find the most frequent entities.
5.  **Presentation Phase:** Results are rendered in card-based layout with badges for the extracted metadata.
