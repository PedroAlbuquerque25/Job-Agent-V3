# 🚀 Job Agent V3

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Active-success)

AI-powered job search automation system that combines LinkedIn scraping, CV analysis, and local LLMs to optimize job applications at scale.

---

## 🎯 Project Goal

Build an AI-assisted workflow that helps job seekers:

- Identify high-fit opportunities faster
- Automate repetitive application tasks
- Prioritize applications using compatibility scoring
- Make career decisions using data

---

## 🔄 Workflow

```text
LinkedIn Jobs
      ↓
Selenium Scraping
      ↓
CV Matching & Scoring
      ↓
AI Optimization (Ollama)
      ↓
Ready-to-Apply Reports
```

---

## ✨ Core Features

- Scrapes **real LinkedIn jobs** using Selenium
- Analyzes compatibility against a PDF CV
- Generates job fit scores (0–100%)
- Creates AI-powered:
  - Professional summaries
  - Skills alignment
  - Tailored cover letters
- Stores results locally using SQLite
- Exports ready-to-use application reports

---

## ⚡ Tech Stack

| Category | Tools |
|---|---|
| Automation | Selenium, WebDriver Manager |
| AI / LLM | Ollama, LLaMA 3.1 |
| Data Processing | Pandas, SQLite, PyPDF2 |
| Language | Python 3.10+ |

---

## 🛠️ Prerequisites

- Google Chrome installed
- Ollama installed and running
- Local LLM downloaded

```bash
ollama pull llama3.1
```

---

## 🚀 Quick Start

### 1. Clone Repository

```bash
git clone https://github.com/PedroAlbuquerque25/Job-Agent-V3.git

cd Job-Agent-V3
```

---

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

---

### 3. Add Your CV

Place your CV in the project root directory:

```text
PEDRO_ALBUQUERQUE.pdf
```

Or update the file path in the configuration.

---

### 4. Start Ollama

```bash
ollama serve
```

---

### 5. Run the Agent

```bash
python main_selenium_v2.py
```

---

## 📊 Example Results

Recent execution output:

- **20 LinkedIn jobs scraped**
- **5 high-fit roles identified**
- **70% match** → Data Analyst @ Crossing Hurdles
- **62% match** → Azure Data Analyst @ CGI
- **~45 minutes saved** per application

Example pipeline:

```text
20 jobs found
↓
5 qualified matches
↓
5 AI-optimized reports
↓
Applications ready for submission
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

## 🔧 Common Issues

### ChromeDriver Not Found

```bash
brew install chromedriver
```

---

### Ollama Not Running

```bash
ollama serve
```

Run in a separate terminal window.

---

### No Jobs Found

Try demo mode:

```bash
python main_fixed.py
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

---

## 📝 License

MIT License — free to use and modify.

---

## ⭐ Support

If you found this project useful, consider starring the repository.