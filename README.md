# 🚀 Job Agent V3

AI-powered LinkedIn job automation agent that transforms job hunting into a data-driven workflow using web scraping, CV analysis, and local LLMs.

---

# 🎯 Project Goal

Build a scalable AI-assisted workflow that helps candidates:

- Find better job opportunities faster
- Prioritize high-fit applications
- Reduce repetitive application work
- Make job searching measurable and strategic

---

## 📊 Workflow

```text
LinkedIn Jobs
↓
Selenium Scraping
↓
CV Matching & Scoring
↓
AI Optimization with Ollama
↓
Ready-to-Apply Reports
```

---

## ✨ Core Features

- Scrapes **REAL LinkedIn jobs** using Selenium
- Matches opportunities against your PDF CV
- Calculates compatibility scores (0–100%)
- Generates AI-powered:
  - Professional summaries
  - Skills alignment
  - Tailored cover letters
- Stores results locally using SQLite
- Exports reports for fast applications

---

## ⚡ Tech Stack

| Category | Tools |
|---|---|
| Automation | Selenium, WebDriver Manager |
| AI / LLM | Ollama, LLaMA 3.1 |
| Data | Pandas, SQLite, PyPDF2 |
| Language | Python 3.10+ |

---

## 🛠️ Prerequisites

- Google Chrome installed
- Ollama installed and running
- Local model downloaded

```bash
ollama pull llama3.1
```

---

## 🚀 Quick Start

### Clone Repository

```bash
git clone https://github.com/PedroAlbuquerque25/Job-Agent-V3.git

cd Job-Agent-V3
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Add Your CV

Place your CV in the root directory:

```text
PEDRO_ALBUQUERQUE.pdf
```

Or update the file path in the configuration.

### Run the Agent

```bash
python main_selenium_v2.py
```

---

## 📂 Project Structure

```text
├── core/
│   ├── cv_loader.py
│   ├── cv_matcher.py
│   ├── ollama_cv_optimizer.py
│   ├── scraper_selenium.py
│   └── db.py
│
├── applications/
│
├── main_selenium_v2.py
└── requirements.txt
```

---

## 📈 Roadmap

- [ ] Multi-language CV analysis
- [ ] Glassdoor integration
- [ ] Indeed integration
- [ ] Streamlit dashboard
- [ ] Automated email alerts
- [ ] ML-based ranking system

---

## 👤 Author

**Pedro Albuquerque**  
Data Scientist | Data Analyst

- GitHub: https://github.com/PedroAlbuquerque25
- LinkedIn: https://www.linkedin.com/in/phaa/