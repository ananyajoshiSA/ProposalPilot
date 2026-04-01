# ProposalPilot — Upwork Proposal Automation

ProposalPilot looks at screenshots of Upwork job postings, scores how well they match your freelancer profile, and writes a ready-to-send proposal for each one. The final result is a webpage that opens in your browser showing everything.

---

## What it does — in plain English

1. You take a screenshot of a job on Upwork and drop it into a folder on your computer
2. The tool reads your freelancer profile (your skills, past work, and rates)
3. It figures out how good a fit the job is for you — gives it a score out of 100%
4. It writes a personalised proposal for that job
5. It creates a simple webpage on your computer showing the screenshot, the score, and the proposal — all in one place

---

## Complete beginner guide — from scratch, step by step

If you've never used a tool like this before, follow every step below exactly. Nothing is assumed.

---

### Part 1: Download the project

**Step 1 — Get the project files onto your computer**

If you received this as a ZIP file:
1. Find the ZIP file in your Downloads folder
2. Double-click it to extract/unzip it
3. You'll get a folder called `UpworkProposalAutomation`
4. Drag that folder to your **Desktop** (this makes the rest of the steps easier)

If you're getting it from GitHub:
1. Go to the GitHub page for this project
2. Click the green **Code** button
3. Click **Download ZIP**
4. Unzip it and move the folder to your Desktop

---

### Part 2: Install Python (skip if you already have it)

Python is the programming language this tool runs on. You need it installed.

**Check if you already have Python:**

**On Mac:**
1. Press `Command + Space` to open Spotlight search
2. Type `Terminal` and press Enter — a window opens
3. Type `python3 --version` and press Enter
4. If you see `Python 3.11.x` or higher, you're good — skip to Part 3
5. If you see an error, continue below

**On Windows:**
1. Press the `Windows` key on your keyboard
2. Type `cmd` and press Enter — a black window opens
3. Type `python --version` and press Enter
4. If you see `Python 3.11.x` or higher, you're good — skip to Part 3
5. If you see an error, continue below

**Installing Python:**
1. Open your browser and go to: https://www.python.org/downloads/
2. Click the big yellow **Download Python** button
3. Open the downloaded file and follow the installer
4. **IMPORTANT (Windows only):** During installation, check the box that says **"Add Python to PATH"** — this is critical
5. After installation finishes, close and reopen your terminal, then try `python --version` again

---

### Part 3: Open the terminal and go to the project folder

You need to type commands into a terminal (Mac) or Command Prompt (Windows). Here's how:

**On Mac:**
1. Press `Command + Space`
2. Type `Terminal` and press Enter
3. A window opens with a blinking cursor — this is your terminal
4. Type this exactly and press Enter:
   ```
   cd ~/Desktop/UpworkProposalAutomation
   ```
5. You're now "inside" the project folder in your terminal

**On Windows:**
1. Press the `Windows` key
2. Type `cmd` and press Enter
3. A black window opens — this is your Command Prompt
4. Type this exactly and press Enter:
   ```
   cd %USERPROFILE%\Desktop\UpworkProposalAutomation
   ```
5. You're now "inside" the project folder

**You need to do this every time you open a new terminal window.** All commands from here on assume you've already done this.

---

### Part 4: Install the required packages

Still in your terminal (inside the project folder), type these commands one at a time. Press Enter after each one and wait for it to finish before typing the next:

```
pip install -r requirements.txt
```

Then install the AI provider package. **Pick one — Google is free:**

```
pip install google-generativeai
```

(If you prefer Anthropic: `pip install anthropic`)
(If you prefer OpenAI: `pip install openai`)

You'll see lots of text scrolling — that's normal. Wait until you see your cursor blinking again before moving on.

---

### Part 5: Create your freelancer profile

This is a file that tells the tool about YOU — your skills, rates, and past work. The tool uses this to score jobs and write your proposals.

1. Open the project folder on your Desktop (just double-click it like a normal folder)
2. Open the subfolder called `input_dossier`
3. You'll see a file called `TEMPLATE_dossier.json`
4. **Right-click** on it → click **Copy**
5. **Right-click** in the empty space → click **Paste** — you now have a copy
6. **Right-click** the copy → click **Rename**
7. Change the name to something like `yourname.json` (example: `jane.json`)
8. **Right-click** on your new file → **Open With** → choose a text editor:
   - **Mac:** TextEdit, VS Code, or any code editor
   - **Windows:** Notepad, VS Code, or any code editor
9. You'll see a file full of empty fields like `"name": ""`, `"skills": []`, etc.
10. Fill in your details. Here's what the key fields mean:
    - `"name"` → Your full name
    - `"title"` → Your professional title (e.g., "Content Writer", "React Developer")
    - `"skills"` → List your skills with experience level and years
    - `"hourly_rate"` → Your rate range in USD
    - `"work_history"` → Past jobs with descriptions and results
    - `"proposal_preferences"` → How you want proposals written (tone, max words, signature name)
11. Save the file (Ctrl+S or Cmd+S)
12. Close the editor

---

### Part 6: Get your free API key from Google

This key lets the tool use Google's AI to read screenshots and write proposals. It's free.

1. Open your browser and go to: https://aistudio.google.com/app/apikey
2. Sign in with your Google account (any Gmail works)
3. Click **Create API key**
4. A key appears — it looks something like: `AIzaSyAbc123def456...`
5. Click the **copy icon** next to the key to copy it to your clipboard
6. Keep this page open — you'll paste the key in the next step

---

### Part 7: Add your API key to the project

1. Go back to the project folder on your Desktop
2. You need to find a file called `.env.example`
   - **On Mac:** files starting with a dot are hidden. Press `Command + Shift + .` (period) in Finder to show hidden files
   - **On Windows:** in File Explorer, click **View** in the top menu → check **Hidden items**
3. Find `.env.example` and **make a copy** of it (right-click → Copy → Paste)
4. **Rename the copy** from `.env.example - Copy` to just `.env`
   - On Mac: right-click → Rename → type `.env` → press Enter. If it asks "Are you sure?", click "Use ."
   - On Windows: right-click → Rename → type `.env` → press Enter. If it warns about changing the extension, click Yes
5. **Open** the `.env` file in a text editor (right-click → Open With → Notepad or TextEdit)
6. Find the line that says:
   ```
   # GOOGLE_API_KEY=AIzaSy-your-key-here
   ```
7. **Remove the `#` at the start** (the # means the line is ignored)
8. **Replace** `AIzaSy-your-key-here` with the key you copied from Google
9. Also find `LLM_PROVIDER=anthropic` and **change it to**:
   ```
   LLM_PROVIDER=google
   ```
10. The two important lines should now look like:
    ```
    GOOGLE_API_KEY=AIzaSyAbc123YourActualKeyHere
    LLM_PROVIDER=google
    ```
11. Save the file and close it

**Never share this file with anyone — it contains your personal API key.**

---

### Part 8: Take a screenshot of an Upwork job

1. Go to Upwork and find a job you're interested in
2. Open the full job posting page
3. Take a screenshot:
   - **Mac:** Press `Command + Shift + 4`, then drag to select the job post area. The screenshot saves to your Desktop.
   - **Windows:** Press `Windows + Shift + S`, drag to select, then save the image.
4. Find the screenshot file (it'll be a `.png` on your Desktop)
5. **Move or copy** the screenshot into the `upwork_ss` folder inside the project

You can add multiple screenshots at once — the tool will process all of them.

---

### Part 9: Run the tool

1. Open your terminal (if it's not already open)
2. Navigate to the project folder:
   ```
   cd ~/Desktop/UpworkProposalAutomation
   ```
   (On Windows: `cd %USERPROFILE%\Desktop\UpworkProposalAutomation`)
3. Run this command:
   ```
   python scripts/process_jobs.py --provider google
   ```
4. You'll see progress in the terminal:
   ```
   ProposalPilot — API mode (google)
   Dossier loaded: yourname.json (Your Name)
   Testing Google API key...
   API key working. Model: gemini-2.0-flash
   Found 1 screenshot(s) to process.
   Processing: your_screenshot.png
     Step 1/4: Extracting job details...
     Step 2/4: Scoring compatibility...
     Step 3/4: Researching client...
     Step 4/4: Writing proposal...
   BATCH COMPLETE
   ```
5. Wait until it says "BATCH COMPLETE" — this usually takes 1–2 minutes per screenshot

---

### Part 10: View your results

1. Open the project folder on your Desktop
2. Go into the `output_results` subfolder
3. Double-click `index.html`
4. It opens in your browser (Chrome, Safari, Firefox — any browser works)
5. You'll see:
   - The job title
   - Your original screenshot
   - A compatibility score (percentage)
   - A full proposal — ready to copy and paste into Upwork

To copy the proposal: select the text with your mouse, then press `Ctrl+C` (Windows) or `Cmd+C` (Mac).

---

## Running it again for new jobs

Every time you want to process new Upwork jobs:

**Step 1 — Clear old results.** Open terminal in the project folder and run:

On Mac/Linux:
```
rm -rf output_results/*/
rm -f output_results/index.html
```

On Windows:
```
for /d %i in (output_results\*) do rd /s /q "%i"
del output_results\index.html
```

**Step 2 — Add new screenshots** to the `upwork_ss` folder.

**Step 3 — Run the command again:**
```
python scripts/process_jobs.py --provider google
```

**Step 4 — Open `output_results/index.html`** in your browser.

---

## Alternative: Using Claude Cowork (no API key needed)

If you have Claude Desktop installed, you can use it instead of an API key.

1. Drop screenshots into `upwork_ss/`
2. Open **Claude Desktop** → **Cowork** tab
3. Set the working directory to this project folder
4. Open `COWORK_QUICK.md`, select all (Cmd+A / Ctrl+A), copy (Cmd+C / Ctrl+C)
5. Paste into Cowork and let it run
6. When done, open terminal in the project folder and run:
   - Mac/Linux: `bash run.sh`
   - Windows: `run.bat`
7. Open `output_results/index.html` in your browser

---

## Folder guide — what is what

```
UpworkProposalAutomation/
│
├── upwork_ss/                ← PUT YOUR JOB SCREENSHOTS HERE
│
├── input_dossier/            ← YOUR FREELANCER PROFILE LIVES HERE
│   ├── TEMPLATE_dossier.json    ← Blank template — copy and fill in
│   └── yourname.json            ← Your filled-in profile (you create this)
│
├── output_results/           ← RESULTS APPEAR HERE AFTER PROCESSING
│   └── index.html               ← OPEN THIS IN YOUR BROWSER TO SEE RESULTS
│
├── scripts/
│   ├── process_jobs.py       ← Runs the full pipeline via API
│   └── generate_report.py    ← Builds the HTML results page
│
├── .env.example              ← Template for your API key — copy to .env
├── .env                      ← Your actual API key file (you create this)
├── requirements.txt          ← Python packages to install
├── COWORK_QUICK.md           ← For Claude Cowork users
└── run.sh / run.bat          ← Generates results page after Cowork
```

---

## Scoring — how it works

Each job is scored on 5 factors. The total is 0–100%:

| Factor | Weight | What it checks |
|---|---|---|
| Skill Match | 35% | Do your skills match what the job needs? |
| Experience Level | 25% | Does your experience depth fit the role? |
| Budget Fit | 15% | Does the job's budget match your rates? |
| Niche Relevance | 15% | Have you done similar work before? |
| Location / Timezone | 10% | Are you in a compatible timezone? |

A proposal is written for **every** job regardless of score — you decide whether to send it.

---

## Which method should I use?

| | Google Gemini (free) | Anthropic / OpenAI (paid) | Claude Cowork (free) |
|---|---|---|---|
| Cost | Free | Paid per use | Free |
| Needs API key | Yes (free, no card) | Yes (paid) | No |
| Needs Claude Desktop | No | No | Yes |
| Runs with one command | Yes | Yes | No (manual paste) |
| Best for | **Beginners** | Power users | Claude Desktop users |

---

## Troubleshooting

**"command not found" or "python is not recognized"**
You either don't have Python installed, or you didn't navigate to the project folder. Open a fresh terminal and type `cd ~/Desktop/UpworkProposalAutomation` (Mac) or `cd %USERPROFILE%\Desktop\UpworkProposalAutomation` (Windows), then try again.

**"No dossier JSON found"**
You haven't created your profile yet. Go to `input_dossier/`, copy `TEMPLATE_dossier.json`, rename the copy, fill it in, and save it.

**"No new screenshots to process"**
The `upwork_ss/` folder is empty, or those screenshots were already processed. Clear old results (see "Running it again") and re-run.

**Screenshot not showing on the results page**
The screenshot file must still be in `upwork_ss/` when you open the results. Don't move or delete it.

**"GOOGLE_API_KEY not set"**
You either don't have a `.env` file, or the key line still has a `#` in front of it. See Part 7 above.

**"429 quota exceeded"**
You've hit Google's free daily limit. Wait 24 hours (resets at midnight Pacific Time), or create a key from a different Google account.

**Can't find `.env` or `.env.example`**
These are hidden files. On Mac: press `Command + Shift + .` in Finder. On Windows: in File Explorer, click View → check Hidden items.

**"pip: command not found"**
Try `pip3` instead of `pip`. If that also fails, Python isn't installed correctly — reinstall from python.org and make sure to check "Add to PATH" during installation.
