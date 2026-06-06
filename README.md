# 🚀 PhonemePilot

> **Pilot your spaceship through falling words — by typing their IPA transcriptions before they crash.**

---

## 📖 Description

PhonemePilot is a browser-based mini-game that turns phonetics practice into a fast-paced arcade experience. Players control a spaceship navigating waves of falling English words, typing their correct IPA (International Phonetic Alphabet) transcriptions to blast them out of the sky. With progressive difficulty, combo chains, and a competitive leaderboard, it makes learning pronunciation genuinely addictive.

---

## ✨ Features

- 🛸 **Arcade-style gameplay** — pilot your spaceship through waves of falling words in real time
- 🔤 **IPA transcription challenges** — type phonetic transcriptions to destroy incoming words
- 📈 **Progressive difficulty** — five difficulty tiers, from simple CVC words to tongue-twisting clusters
- 🔥 **Combo chains** — rack up consecutive correct answers for score multipliers
- 🏆 **Leaderboard** — compete for the top spot and track your high scores
- 💡 **Built-in hints** — phoneme-by-phoneme breakdowns help beginners learn as they play
- 🌐 **Browser-based** — no installation required for players; runs instantly in any modern browser
- ⚡ **Lightweight backend** — minimal Flask server spins up in seconds

---

## 🛠️ Installation & Running

### Prerequisites

- Python 3.8 or higher
- `pip`

### Steps

```bash
# 1. Clone the repository
git clone https://github.com/sami-23/PhonemePilot.git
cd PhonemePilot

# 2. (Recommended) Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Start the server
python server.py
```

Then open your browser and navigate to:

```
http://localhost:5000
```

You should see the game load immediately. No database setup or environment variables required.

---

## 🧰 Tech Stack

| Layer | Technology | Purpose |
|---|---|---|
| **Backend** | [Flask](https://flask.palletsprojects.com/) `>=3.0` | Web server, routing, API endpoints |
| **Slugging / IDs** | [python-slugify](https://github.com/un33k/python-slugify) | Clean, consistent word identifiers |
| **Frontend** | HTML5 / CSS3 / Vanilla JS | Game rendering and user interaction |
| **Language** | Python 3.8+ | Core application logic |
| **Data** | In-memory word bank (JSON) | Lightweight, zero-config word storage |

---

## 📸 Screenshot

![Screenshot](screenshot.png)

---

## 🙌 Credits

Built by **Sami Malik** using **Claude** (Anthropic) + **GPT-4o** (OpenAI) via [Project Factory](https://github.com/sami-23)