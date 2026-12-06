# Word Study Telegram Onboarding Bot

A Python Telegram bot that automates the onboarding of new members into the Word Study unit.

## Overview

The bot guides new members through a simple onboarding process, from completing their biodata form to joining their assigned subunit and the general Word Study group.

It also delivers a digital welcome letter and automatically removes group-link messages after a specified period.

## Features

- **Welcome message:** Greets new members when they start the bot.
- **Biodata form:** Provides a link to the Google Form.
- **Subunit selection:** Allows members to select their chosen subunit.
- **Group invitations:** Provides links to the general group and selected subunit group.
- **Join confirmation:** Allows members to confirm whether they have joined both groups.
- **Automatic link deletion:** Removes group-link messages after the configured delay.
- **Welcome letter:** Sends the digital welcome letter as an image or PDF.
- **Health-check endpoint:** Provides an HTTP endpoint for service monitoring.

## Onboarding Flow

1. Member starts the bot using `/start`.
2. Bot sends a welcome message and biodata form link.
3. Member confirms form completion.
4. Member selects their subunit.
5. Bot provides the general and subunit group links.
6. Member confirms whether they've joined both groups.
7. Bot sends the welcome letter and final welcome message.

## Technology Stack

- Python
- python-telegram-bot
- python-dotenv
- Telegram Bot API
- Render (hosting)
- UptimeRobot (uptime monitoring)
- GitHub (version control)

## Project Structure

```text
ws_new_intake_onboarding/
│
├── main.py
├── requirements.txt
├── .gitignore
├── Word_Study_Letter_Head_Edit.png
└── README.md
```

## Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/jiioke11/ws_new_intake_onboarding.git
```

### 2. Enter the project directory

```bash
cd ws_new_intake_onboarding
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the project directory.

Configure the following variables:

```env
BOT_TOKEN=your_telegram_bot_token
FORM_URL=your_google_form_url
GENERAL_GROUP_URL=your_general_group_link

SUBUNIT_1_NAME=
SUBUNIT_1_URL=

SUBUNIT_2_NAME=
SUBUNIT_2_URL=

SUBUNIT_3_NAME=
SUBUNIT_3_URL=

SUBUNIT_4_NAME=
SUBUNIT_4_URL=

SUBUNIT_5_NAME=
SUBUNIT_5_URL=

WELCOME_LETTER_FILE=Word_Study_Letter_Head_Edit.png
```

Replace the placeholders with the appropriate values. Never commit your actual `.env` file.

### 6. Run the bot

```bash
python main.py
```

## Deployment

The bot is deployed on **Render** and connected to the GitHub repository.

- Runtime: Python
- Build command: `pip install -r requirements.txt`
- Start command: `python main.py`
- Health-check endpoint: `/health`
- Auto-deployment: Enabled on commits to the `main` branch.

Environment variables are configured directly in Render.

## Monitoring

UptimeRobot monitors the Render health-check endpoint:

```text
https://your-render-service.onrender.com/health
```

The endpoint returns:

```json
{"status": "ok"}
```

## Security

- Bot credentials and private group links are stored in environment variables.
- `.env` is excluded from Git using `.gitignore`.
- Private configuration should never be committed to the repository.

## Future Improvements

Potential future enhancements include:

- Automatic retrieval of a member's selected subunit from Google Sheets.
- Improved onboarding verification.
- Additional onboarding administration features.

---

Author: Marvellous Chijioke