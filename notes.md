# STEP 1 — Environment Setup

> Everything below runs in the VS Code terminal.

---

## 1.1 Pin the Python version for this project

| Command | Purpose |
|---|---|
| `python3 --version` | Check the current Python version |
| `pyenv local 3.11.9` | Pin this project to Python 3.11.9 |
| `python3 --version` | Verify the version changed |

---

## 1.2 Create the projects folder

```bash
mkdir -p ~/projects
cd ~/projects
```

- `mkdir -p ~/projects` → makes a parent folder for all our projects
- `cd ~/projects` → moves into it, so anything we do stays in this folder

---

## 1.3 Create the repo on GitHub, then clone it

**Step:** create a repository named `ai-service-reliability-monitoring` on GitHub first, then clone it.

❌ **Mistake (wrong name: "monitor" instead of "monitoring"):**
```bash
git clone https://github.com/5Malav/ai-service-reliability-monitor.git
```
✅ **Correct:**
```bash
git clone https://github.com/5Malav/ai-service-reliability-monitoring.git
```

**Move into the repo folder:**
```bash
cd ai-service-reliability-monitoring
ls -a
```
Output: `.   ..   .git`

**Check the connection to GitHub:**
```bash
git remote -v
```
Output:
```
origin  https://github.com/5Malav/ai-service-reliability-monitoring.git (fetch)
origin  https://github.com/5Malav/ai-service-reliability-monitoring.git (push)
```

---

## 1.4 Create the virtual environment

```bash
python3 -m venv venv              # create the environment
source venv/bin/activate          # activate it
python -m pip install --upgrade pip   # upgrade pip
git status                        # check what Git sees
```

**Alternative (NOT used — we decided to keep the name `venv`):**
```bash
deactivate
rm -rf venv
python3.11 -m venv .venv
source .venv/bin/activate
which python
python -m pip install --upgrade pip
```

---

## 1.5 Add .gitignore and README.md

> ⚠️ This should have been done while creating the repo on GitHub (tick "Add README" + ".gitignore template: Python").

**Contents of `.gitignore`:**
```gitignore
# virtual environments
.venv/
venv/

# python cache
__pycache__/
*.pyc
.pytest_cache/

# secrets
.env

# editor / mac
.vscode/
.DS_Store

# logs
*.log
```

---

## 1.6 First commit to GitHub

```bash
git add .gitignore README.md
git commit -m "Initial setup: gitignore and README"
git push -u origin main
```

- `-u` links our local `main` to GitHub's `main`, so from now on plain `git push` is enough.

---

## 1.7 Create requirements.txt and install libraries

**Contents of `requirements.txt`:**

| Line | What it's for |
|---|---|
| `fastapi>=0.115` | Our web framework: endpoints, request handling, and auto docs at `/docs` |
| `uvicorn[standard]>=0.30` | The server that listens on port 8000 and hands requests to FastAPI. `[standard]` adds faster extras |
| `pydantic>=2.7` | Checks incoming data (e.g. the question isn't empty) |
| `prometheus-client>=0.20` | Creates our counters and histograms, and serves them at `/metrics` |
| `pytest>=8.0` | Runs our tests |
| `httpx>=0.27` | HTTP client that FastAPI's TestClient uses under the hood |

**Install:**
```bash
pip install -r requirements.txt
```

**Check:**
```bash
pip list
```
→ makes sure all the necessary libraries are installed.

**Test that everything imports:**
```bash
python -c "import fastapi, uvicorn, pydantic, prometheus_client, pytest, httpx; print('all imports OK')"
```
Output should be: `all imports OK`

---

## 1.8 Starting folders + push

```bash
mkdir app tests
touch app/__init__.py tests/__init__.py
```

| Thing | Meaning |
|---|---|
| `mkdir` | Makes two folders at once |
| `touch` | Creates an empty file (or updates the timestamp if it already exists) |
| `__init__.py` | Tells Python "this folder is a **package**", so later we can write `from app.main import app`. It's empty for now |

**Save and send:**
```bash
git add .
git status
git commit -m "Step 1: project structure and dependencies"
git push
```

STEP 2 — Basic FastAPI app (preview)

## 2.1 Our first endpoint (app/main.py)

### Story: the post office 🏤
- **Post office building** = our `app`
- **Sign on the counter** ("GET requests for `/` come here") = `@app.get("/")`
- **Clerk at the counter** = our function `root()`
- **Reply letter** = what the function returns (FastAPI turns it into JSON)

### Our code
```python
from fastapi import FastAPI

app = FastAPI(title="AI Service Reliability Monitoring", version="0.1.0")


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "AI Service Reliability Monitoring is running"}
```

### What each line means (simple)

| Line | Simple meaning | If we remove it |
|---|---|---|
| `from fastapi import FastAPI` | Bring the FastAPI tool into our file | Python says "I don't know what FastAPI is" |
| `app = FastAPI(...)` | Build our post office. The title and version show on the `/docs` page | Nothing to run |
| two blank lines | Just clean spacing (Python style rule) | Still works, looks messy |
| `@app.get("/")` | Put a sign on the counter: "GET requests for `/` come here" | Nobody is sent to our function, so we get a 404 (not found) |
| `def root() -> dict[str, str]:` | Our clerk. `-> dict[str, str]` is a note saying "I give back a dictionary of text" | Still works, just less clear |
| `return {...}` | The reply. FastAPI turns it into JSON for us | The reply is empty (`null`) |

### def vs async def (simple)
- `def` = a clerk who never has to wait. Good for quick work like this.
- `async def` = a clerk who often waits (e.g. for an AI model to answer). While waiting, they can serve other people.
- We use `def` now and will use `async def` later when we call the AI.

### Check it works
```bash
python -c "from app.main import app; print(app.title)"
```
Expected output:
```
AI Service Reliability Monitoring

## 2.2 Run the server and test it

### Story: the doorman 🚪
- Our post office (`app`) is built, but the doors are locked.
- **Uvicorn** = the doorman. He opens the door and walks every visitor to the right counter.
- **Port 8000** = the door number our doorman stands at.
- **127.0.0.1 (localhost)** = "this computer", our own street.

### Start the server
```bash
uvicorn app.main:app --reload --port 8000
```

| Part | Simple meaning |
|---|---|
| `uvicorn` | Start the doorman (the server) |
| `app.main:app` | Folder `app` → file `main.py` → variable `app`. Pattern: `folder.file:variable` |
| `--reload` | Restart by itself every time we save a file. Only for practice, never for real users (it's slow and watches files all the time) |
| `--port 8000` | Which door to listen on |

### Test 1 — Browser
- Open `http://127.0.0.1:8000`
- We should see: `{"message":"AI Service Reliability Monitoring is running"}`

### Test 2 — Auto docs page
- Open `http://127.0.0.1:8000/docs`
- Click **GET /** → **Try it out** → **Execute**
- FastAPI builds this page for us from our code, with no extra work.

### Test 3 — Terminal (curl)
Open a **second** terminal (the first one is busy running the server).
```bash
curl -i http://127.0.0.1:8000/
curl -i http://127.0.0.1:8000/hello
```

| Part | Simple meaning |
|---|---|
| `curl` | A browser for the terminal: send a request, print the reply |
| `-i` | Also show the headers (the "envelope": status, type of content) |

**Expected:**
- `/` → `HTTP/1.1 200 OK` + our message
- `/hello` → `HTTP/1.1 404 Not Found` + `{"detail":"Not Found"}`, because we never put up a sign for `/hello`

### What the server terminal shows
```
INFO:     127.0.0.1:xxxxx - "GET / HTTP/1.1" 200 OK
INFO:     127.0.0.1:xxxxx - "GET /hello HTTP/1.1" 404 Not Found
```
- One line per visitor: who came, what they asked for, and the result.
- This is our first taste of **logging**. Later we'll make our own better (JSON) logs.

### Stop the server
- Click the first terminal → **Ctrl + C**

### Status codes to remember
| Code | Meaning |
|---|---|
| 200 | OK, everything worked |
| 404 | Not Found, no such path |

### If something breaks
| Problem | Fix |
|---|---|
| `Address already in use` | A server is already running on 8000. Stop it (Ctrl+C) or use `--port 8001` |
| `Could not import module "app.main"` | Wrong folder. Run `pwd` and go to the project root |
| Browser can't connect | The server isn't running. Check the first terminal for errors |


## 2.3 The request → response journey

### Story: sending a courier parcel 📦
We send a parcel (request) to an office (our server). The parcel has:
- a **label** saying what we want → the **method** (GET = "give me something", POST = "here is something for you")
- an **address** → the **path** (`/`, `/hello`, later `/ask`)
- **extra stickers** (fragile, sender's name…) → the **headers**
- **what's inside the box** → the **body** (empty for GET; our question for POST later)

The office sends a reply parcel (response) with:
- a **stamp**: 200 OK / 404 Not Found → the **status code**
- **stickers** → the **headers** (e.g. `content-type: application/json`)
- **what's inside** → the **body** (our JSON message)

### The 7-step journey of `curl http://127.0.0.1:8000/`
1. **curl builds the request:** method `GET`, path `/`, headers.
2. **It travels** to `127.0.0.1` (this computer), door `8000`.
3. **Uvicorn (the doorman) receives it** and turns the raw bytes into a Python request object.
4. **FastAPI checks the signs:** "Is there a counter for GET + `/`?"
   - Yes → call `root()`
   - No → reply `404 Not Found` (that's what happened with `/hello`)
5. **Our function runs** and returns a Python dict.
6. **FastAPI wraps the reply:** dict → JSON, adds status `200` and headers.
7. **Uvicorn sends it back** and writes one log line: `"GET / HTTP/1.1" 200 OK`.

### Why this matters for our project
Later we'll add a **middleware**, a checkpoint that sits between step 3 and step 7 and sees **every** request going in and every response coming out. That's where we'll:
- give each request its **ID**
- **time** how long it took
- record the **status code** for our metrics and logs

### Quick reference
| Request has | Response has |
|---|---|
| method (GET, POST) | status code (200, 404…) |
| path (`/`, `/ask`) | headers |
| headers | body (JSON) |
| body (only for POST etc.) | |

### Commit Step 2 (safe way)
```bash
git status
git add app/main.py
git status
git commit -m "Step 2: basic FastAPI app with root endpoint"
git push
```

| Command | Simple meaning |
|---|---|
| `git status` (1st time) | Look before we add: what changed? |
| `git add app/main.py` | Put **only** this file in the "ready to save" box |
| `git status` (2nd time) | Double-check: is only the right file in the box? |
| `git commit -m "..."` | Save a snapshot on our Mac, with a message |
| `git push` | Send the snapshot to GitHub |

**Lesson:** add files **by name** instead of `git add .`, and run the commands **one at a time**, so nothing sneaks in (like notes.md did in Step 1).

## 3.1 Our request model (app/schemas/request.py)

### Story: the airport check-in counter ✈️
Before we reach the plane (our AI code), a check-in agent checks our passport:
- Is there a passport at all? (the question exists)
- Is the name actually filled in, not blank? (not empty / not just spaces)
- Is it a real passport, not a library card? (it's text, not a number)

If anything is wrong, we're stopped **at the counter**, and the plane never sees us.
**Pydantic = the check-in agent.** Our code only ever receives clean, checked data.

### Create the folder and file
```bash
mkdir app/schemas
touch app/schemas/__init__.py app/schemas/request.py
```
(`__init__.py` makes `schemas` a package, so we can import from it.)

### Our code — app/schemas/request.py
```python
from pydantic import BaseModel, ConfigDict, Field


class AskRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    question: str = Field(min_length=1, max_length=500)
```

### Every word explained (airport story)

#### Line 1 — `from pydantic import BaseModel, ConfigDict, Field`
| Word | Simple meaning | Airport example |
|---|---|---|
| `from` | "go to this place…" | "Go to the airport supply room…" |
| `pydantic` | the library (toolbox) we installed | the supply room that has all the check-in equipment |
| `import` | "…and bring these things back" | "…and bring back these 3 items" |
| `BaseModel` | a ready-made form that can check itself | the **official check-in desk** with all the checking power built in |
| `ConfigDict` | general settings for the form | the **desk rules** posted on the wall (e.g. "ignore extra spaces") |
| `Field` | rules for one specific box on the form | the rule for **one box** on the form (e.g. "1–500 letters") |

#### Line 2 — `class AskRequest(BaseModel):`
| Word | Simple meaning | Airport example |
|---|---|---|
| `class` | "I'm creating a new blueprint" | "We're designing a new form" |
| `AskRequest` | the name we gave our form | the form's title: **"Passenger Question Form"** |
| `(BaseModel)` | our form gets all of BaseModel's checking power | our form is **plugged into the official check-in desk**, so it can check itself |
| `:` | "the details of this form start below" | "Form contents ↓" |

#### Line 3 — `model_config = ConfigDict(str_strip_whitespace=True)`
| Word | Simple meaning | Airport example |
|---|---|---|
| `model_config` | the special name Pydantic looks for to find the settings | the **notice board** at the desk; the agent always reads it first |
| `=` | "set this to…" | "the notice board says…" |
| `ConfigDict(...)` | a bundle of settings | the sheet pinned on the board |
| `str_strip_whitespace=True` | trim extra spaces at the start and end of any text | rule: **"Rub out blank spaces before and after what the passenger wrote."** So `"   Malav   "` → `"Malav"`, and `"   "` → empty |

#### Line 4 — `question: str = Field(min_length=1, max_length=500)`
| Word | Simple meaning | Airport example |
|---|---|---|
| `question` | the name of the box on our form | the box labelled **"Your question"** |
| `:` | "this box must contain…" | "only allowed in this box:" |
| `str` | text (a "string" of letters) | **written words only**, no numbers, no photos |
| `=` | "and it follows these rules…" | "box rules:" |
| `Field(...)` | the rules for this one box | the small print under the box |
| `min_length=1` | at least 1 character | "**You can't leave it blank**" |
| `max_length=500` | at most 500 characters | "**Max 500 letters**, no novels". It protects our AI from giant texts that are slow and cost money |

#### The 2 blank lines and the indentation
- **Two blank lines before `class`** = a Python style rule (just neatness).
- **The 4 spaces before `model_config` and `question`** = "these belong **inside** the form". Without them, Python doesn't know they're part of `AskRequest`.

### What happens when a passenger arrives
1. Someone hands in the form: `{"question": "   Generate a sales report   "}`
2. The desk reads the notice board → trims spaces → `"Generate a sales report"`
3. It checks the box: is it text? ✅ At least 1 letter? ✅ Under 500? ✅
4. ✅ Boarding pass given → our code receives clean data.

If any check fails → ❌ stopped at the desk → our code never even sees it.

### Test it in the Python shell
```bash
python
```
Then type each line and press Enter:
```python
from app.schemas.request import AskRequest
AskRequest(question="Generate a sales report")
AskRequest(question="   Generate a sales report   ")
AskRequest(question="")
AskRequest(question="   ")
AskRequest(question=123)
AskRequest()
exit()
```

### Expected results
| Test | Result |
|---|---|
| normal question | ✅ `AskRequest(question='Generate a sales report')` |
| question with extra spaces | ✅ spaces trimmed: `question='Generate a sales report'` |
| `""` | ❌ `String should have at least 1 character` |
| `"   "` | ❌ same error (spaces trimmed first, then it's empty) |
| `123` | ❌ `Input should be a valid string` |
| nothing | ❌ `Field required` |

❌ errors are **good** here: that's the check-in agent doing its job.

### If something breaks
| Problem | Fix |
|---|---|
| `No module named 'app.schemas'` | Not in the project root, or `app/schemas/__init__.py` is missing |
| `>>>` doesn't appear after `python` | The venv isn't active → `source venv/bin/activate` |
| Squiggle under `pydantic` | Check that the bottom bar still says `venv` |