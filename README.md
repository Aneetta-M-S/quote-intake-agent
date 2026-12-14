# Quote Intake Agent

An AI tool for a car repair shop. Staff paste in a customer's enquiry and damage photos, and the agent turns it into a job card and drafts a reply.

## What it does

- Reads the customer's message **and photos** using Claude
- Picks out the car, rego, damage and how bad it is
- Sends the job to panel repair, wheel repair (Ace Alloys), or both
- Flags urgent jobs, like a car that can't be driven
- Lists what info is still missing before staff can quote
- Drafts a reply to the customer (staff check it before sending, and it never gives a price)
- Saves every job to a dashboard where staff can update its status

## How it works

Web page → FastAPI server → Claude reads the enquiry → job saved in SQLite → shown on the dashboard

## Key decisions

- **Structured output:** Claude fills in a fixed form (a Pydantic model), so the result can be saved and used by code, not just read
- **Safe with customer input:** customer messages are treated as data, not instructions. I tested a message telling it to promise a free repair, and it didn't
- **Security basics:** uploads are checked before use, SQL queries use placeholders, and page content is escaped
- **People stay in charge:** the agent drafts replies but never sends them or quotes prices

## Run it

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file with your Anthropic API key:

```
ANTHROPIC_API_KEY=your-key-here
```

Start it:

```bash
uvicorn main:app --reload
```

Open http://127.0.0.1:8000 (dashboard at `/dashboard`).

## Built with

Python, FastAPI, Claude API, Pydantic, SQLite, HTML/CSS/JavaScript
