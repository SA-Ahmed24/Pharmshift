<div align="center">

# 💊 PharmShift

### *Practice smarter, succeed faster.*

**An OSCE-prep platform for pharmacy students: the web foundation for an AI speech-to-speech patient simulator.**

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0-000000?logo=flask&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-D71F00?logo=sqlalchemy&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white)
![Bootstrap](https://img.shields.io/badge/Bootstrap-7952B3?logo=bootstrap&logoColor=white)
![SendGrid](https://img.shields.io/badge/SendGrid-Email-1A82E2?logo=twilio&logoColor=white)

<img src="docs/images/home.png" alt="PharmShift home page" width="820">

</div>

---

## The idea

Pharmacy students have to pass **OSCEs** (Objective Structured Clinical Examinations): timed, role-played encounters with standardized "patients". Practicing them usually needs a partner, an examiner, and a lot of scheduling.

**PharmShift** started as a startup concept to make that practice available on demand: a platform where students can study, track progress, and eventually rehearse OSCE stations against an **AI patient that listens and talks back** (speech-to-speech).

This repository contains the **platform MVP** that the simulator plugs into: accounts, secure auth flows, a student dashboard, and a community review system.

<a href="docs/PharmShift-Pitch-Deck.pdf"><img src="docs/images/pitch-deck-cover.png" alt="PharmShift pitch deck" width="420" align="right"></a>

📑 **Pitch deck:** the problem, market and product vision are laid out in the [23-slide PharmShift pitch deck](docs/PharmShift-Pitch-Deck.pdf).
<br clear="right"/>

## What's built

| Area | Details |
|---|---|
| 🔐 **Authentication** | Sign-up / login / logout with Flask-Login; salted password hashing via Werkzeug |
| ✉️ **Email flows** | Email-verification tokens and time-limited **password-reset tokens** (1 h expiry) sent via SendGrid SMTP (Flask-Mail) |
| 📊 **Student dashboard** | Personalized landing area for signed-in users |
| ⭐ **Review system** | Star-rated reviews, a dedicated reviews page, and "featured" reviews surfaced on the home page |
| 🧭 **Product shell** | Responsive dark-theme UI (Bootstrap + Feather icons) with nav for OSCE Simulation, Resources, About and Contact |
| 🗄️ **Data layer** | SQLAlchemy 2.0 models (`User`, `Review`) on PostgreSQL (or SQLite for local dev) |

## Screenshots

<table>
  <tr>
    <td><img src="docs/images/reviews.png" alt="Reviews page"><p align="center"><b>Community reviews</b></p></td>
    <td><img src="docs/images/signup.png" alt="Sign up"><p align="center"><b>Sign up</b></p></td>
  </tr>
</table>

## Architecture

```mermaid
flowchart LR
    B[Browser<br/>Jinja2 + Bootstrap] -->|HTTP| F[Flask app<br/>app.py routes]
    F --> L[Flask-Login<br/>sessions]
    F --> M[(PostgreSQL / SQLite<br/>SQLAlchemy models)]
    F --> E[email_service.py<br/>Flask-Mail]
    E -->|SMTP| S[SendGrid]
    F -. planned .-> AI[AI OSCE simulator<br/>speech-to-text → LLM patient → text-to-speech]
```

## Run it locally

```bash
git clone https://github.com/SA-Ahmed24/Pharmshift.git
cd Pharmshift
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt          # or: uv sync

export DATABASE_URL="sqlite:///pharmshift.db"
export FLASK_SECRET_KEY="change-me"
export SENDGRID_API_KEY="..."            # optional: only for verification/reset emails

python add_sample_reviews.py             # optional: seed demo users + reviews
python main.py                           # → http://localhost:5001
```

<details>
<summary><b>Routes</b></summary>

| Route | Purpose |
|---|---|
| `/` | Home page with featured reviews |
| `/signup` · `/login` · `/logout` | Account management |
| `/verify/<token>` | Email verification |
| `/request-reset-password` · `/reset-password/<token>` | Password reset flow |
| `/dashboard` | Signed-in student dashboard |
| `/reviews` · `/reviews/add` | List and write reviews |

</details>

<details>
<summary><b>Project structure</b></summary>

```
Pharmshift/
├── app.py               # App factory + routes
├── models.py            # User & Review models (tokens, password hashing)
├── email_service.py     # Verification / welcome / reset emails
├── config.py            # Config from environment variables
├── add_sample_reviews.py, recreate_db.py   # Dev utilities
├── templates/           # Jinja2 pages
├── static/              # CSS, JS, logo
└── docs/images/         # README screenshots
```

</details>

## Roadmap

- **AI OSCE Simulation:** speech-to-speech patient role-play with rubric-based feedback
- Resource library of drug monographs & counselling checklists
- Progress tracking per OSCE station

## Author

**Syed Abdullah Ahmed** · [GitHub @SA-Ahmed24](https://github.com/SA-Ahmed24)
