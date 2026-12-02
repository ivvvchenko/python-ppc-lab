# Python Lab for PPC – practice pack

A complete Python course for a PPC specialist who finished the first chapters of
*Automate the Boring Stuff*: 20 modules, 88 tasks (★★★ to ★★★★★), progress tracking, offline.

## Start

1. Unzip this folder somewhere permanent, e.g. `Documents/python-ppc-lab/`.
2. Open **`course.html`** in Chrome, Edge, Firefox or Safari. It works without internet.
   Your progress is saved in that browser – use *My progress → Export* now and then as a backup.
3. Follow **Module 0** to install Python, VS Code and the virtual environment:

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1          # Windows   (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
playwright install chromium          # needed in Module 13 only
```

## Put it online (GitHub Pages) and sync between devices

The repository deploys itself to GitHub Pages with `.github/workflows/pages.yml`
(`course.html` becomes the site's `index.html`; `data/`, `solutions/` and `projects/` are published too).

1. Create a repository on GitHub and push this folder to the `main` branch.
   GitHub Pages on a free account needs a **public** repository; never commit `.env` or keys
   (`.gitignore` already excludes them).
2. In the repository: **Settings → Pages → Build and deployment → Source: GitHub Actions**.
3. Push again (or run the workflow from the **Actions** tab). The site appears at
   `https://<your-user>.github.io/<repo>/`.

**Sync across devices.** Open *My progress → Sync across devices*:

1. Create a GitHub token with only the **gist** scope (the page links to the right form).
2. Paste it and click **Connect**. The page stores your progress in a private (secret) gist in your account.
3. Click **Copy connection code** and paste that code on your phone or other computer.

Progress always stays in each browser as well, so the course keeps working offline; changes sync when you
make them, when you return to the tab and every two minutes. Edits made on two devices are merged
(newest wins per lesson, task and note). *Reset all progress* resets every synced device.

## What's inside

| Folder | Contents |
|---|---|
| `course.html` | The course: lessons, tasks, hints, solutions, study plan, progress tracking |
| `data/` | Sample data for two invented clients, DeskNest (e-commerce) and CloudLedger (B2B SaaS) – see `data/README.md` |
| `solutions/` | Every reference solution as a runnable script, one folder per module |
| `projects/flask_blog/` | The complete blog from Module 16, with 11 tests |
| `projects/ppc_dashboard/` | The Streamlit dashboard from Module 17, with tests |
| `lab/` | Your own code goes here |
| `.env.example` | The environment variables used in later modules (copy to `.env`) |

Run any solution from this folder, for example:

```bash
python solutions/m07/t5_search_term_triage.py
```

Solutions that need internet, an API key or a Google account are marked in the course; most of them
have an `--offline`, `--fake` or `--dry-run` mode so you can run them anyway.

All companies, people and numbers in the data are invented.
