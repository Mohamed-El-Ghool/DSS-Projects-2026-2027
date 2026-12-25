# Qarar 3l-Captin (FTIDSS) – Django Edition

**Football Team Intelligence & Decision Support System**  
Built with **Django 4.2 + SQL Server (`FTIDSS_DB`)** + Bootstrap 5 + Chart.js + Plotly (Interactive 3D OLAP Cube).

---

## Team 1 – Qarar 3l-Captin
1. Abdelrhman Reda Mohamed Gad (عبدالرحمن رضا محمد جاد)
2. Khaled Mohamed Roshdy (خالد محمد رشدي)
3. Abdullah Moamen Hussein (عبدالله مؤمن حسين)
4. Mohamed Ibrahim Mohamed Galal (محمد ابراهيم محمد جلال)
5. Ahmed Morsi Mohamed (احمد مرسي محمد)
6. Makarios Reda Ibrahim (مكاريوس رضا ابراهيم)
7. Mohamed Ahmed Seddik (محمد احمد صديق)
8. Abanoub Safwat Abdelmagid (ابانوب صفوت عبدالمجيد)

---

## DSS Problem Summary
- **Problem:** Selecting the optimal football formation and playing style before each match under uncertainty (unknown opponent adaptation and performance).
- **Alternatives:** 3 tactical playing styles (combined with 9 formations in the Lineup Lab).
- **States of Nature:** Different opponent playing styles / match scenarios.
- **Decision Criteria Results (Payoff Matrix):**
  - **EMV:** `68.90` / **`77.70` (Best)** / `67.85`
  - **Minimax Regret (Max Regret):** `43` / **`16` (Lowest)** / `42`
  - Also implements **Maximin** and **Maximax**.
- **OLAP & SQL:** Demonstrates `SELECT/WHERE`, `JOIN`, aggregate functions (`COUNT`, `SUM`, `AVG`, `MIN`, `MAX`), `GROUP BY/HAVING`, and all 4 OLAP operations (`Roll-up`, `Drill-down`, `Slice`, `Dice`) with an interactive 3D cube.

---

## Deliverables Location
- **Source Code:** `src/` (`manage.py`, `qarar/`, `core/`, `requirements.txt`)
- **Database Scripts:** `database/` (`FTIDSS_Full_Database_With_Data.sql`, `02_Add_Upcoming_Matches.sql`)
- **Dataset Note:** `dataset/README.md` (explains our custom relational database)
- **Documentation & Compliance:** `docs/DSS_Mini_Project_Compliance.md`
- **Presentation, Report & Screenshots:** `report/`

---

## 1) Requirements (Windows)
1. Python 3.11 or 3.12.
2. **Microsoft ODBC Driver 17 or 18 for SQL Server** (free download from Microsoft).
3. SQL Server / SQL Server Express with the database created by `database/FTIDSS_Full_Database_With_Data.sql` (run it in SSMS).  
   Optional: run `database/02_Add_Upcoming_Matches.sql` to add 6 upcoming matches (Jan–Feb 2027).

## 2) Install and Run (PowerShell, inside `src/`)
```powershell
cd src
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Connection settings (defaults: server "localhost", database "FTIDSS_DB", Windows authentication, ODBC Driver 17)
$env:FTIDSS_HOST = "localhost"                              # e.g. ".\SQLEXPRESS" for SQL Server Express
$env:FTIDSS_ODBC_DRIVER = "ODBC Driver 18 for SQL Server"   # only if you installed Driver 18
# SQL login instead of Windows authentication:
# $env:FTIDSS_USER = "sa"; $env:FTIDSS_PASSWORD = "..."

python manage.py migrate          # creates Django's own tables (users, groups, sessions, user profiles, opponent profiles) inside FTIDSS_DB
python manage.py seed_users       # creates the 4 role groups and the demo accounts
python manage.py runserver
```
Open `http://127.0.0.1:8000` — password for all demo accounts: `Pass@123`

| Role | Login |
| :--- | :--- |
| Coach | `coach@ftidss.com` |
| Medical staff | `medical@ftidss.com` |
| Performance analyst | `analyst@ftidss.com` |
| Player | `player1@ftidss.com` ... `player22@ftidss.com` |

> The six football tables are **not** touched by `migrate` (models are `managed = False`); Django only adds its own tables.

## 3) Demo Mode WITHOUT SQL Server (SQLite)
```powershell
cd src
$env:FTIDSS_USE_SQLITE = "1"
python manage.py migrate
python manage.py load_demo_sqlite --upcoming
python manage.py seed_users
python manage.py runserver
```
*(SQLite has no `GROUP BY ROLLUP`, so the Roll-up page uses an equivalent `UNION ALL` query there; on SQL Server the native `ROLLUP` is used.)*

## 4) Tests
```powershell
cd src
$env:FTIDSS_USE_SQLITE = "1"; python manage.py test
```
29 automated tests verify the data, the readiness formula, the payoff numbers (`EMV 68.90 / 77.70 / 67.85`, `max regret 43 / 16 / 42`), roles and permissions (a coach never sees diagnoses), every OLAP operation, the Lineup Lab model (every control changes the percentage, positions, reflow, optimizer, API), opponent profiles, and CRUD.

## 5) Interface
- **Light / dark mode:** Toggle in the top bar (remembers your choice, follows the system theme the first time). Charts, the 3D cube, and tables re-colour instantly.
- **Works offline:** Bootstrap, Chart.js, Plotly, icons, and fonts are bundled in `core/static/vendor/` — no internet needed on demo day.
- **Dashboard** (coach): Next-match hero with win-probability gauge, scoreboard KPIs (record, form, goals, win rate, rating, readiness, availability), 6 charts, leaderboards.
- **Insights** (coach, analyst): Results / Players / Fitness-and-medical tabs — goals, points, home-away, win rate by opponent style, monthly goals, leaderboards, position radar, readiness-vs-rating scatter, wellness trends, pain reports, age and availability by position.
- **Player profile** (`/players/<id>/`): Rating vs team average, radar vs position average, goals and assists, wellness history, match log (medical file only for medical staff).

## 6) Layout
- `src/core/models.py`: Tables mapped to `FTIDSS_DB`.
- `src/core/services/`: The DSS logic (`olap.py`, `decision.py`, `dashboard.py`, `lineup.py`, `wellness.py`, `medical.py`, `sqlrunner.py`).
- `src/core/views.py`, `src/core/urls.py`, `src/core/permissions.py` (role decorators), `src/core/templates/`, `src/core/static/js/olap-cube-3d.js`.

## 7) Key Rules
- Roles are Django groups; Player sees only own data; Coach pages only ever read the availability `STATUS` (no `Diagnosis`/`DoctorNotes`).
- **Medical gate:** `Unavailable` = excluded from rankings and line-ups, `Limited` = flagged (counts at 90% in the Lineup Builder).
- **Readiness** = `clamp(45 + 10*sleep - 4*fatigue - 3*soreness, 0, 100)`.
- **Player score** = `Readiness × 40% + Performance × 35% + Tactical fit × 25%`.
- **Best setup per match:** The Lineup Lab and the Dashboard do not use one setup for every match. For the selected match they test `9 formations × 3 playing styles` (XI optimised each time) against THAT opponent's profile and open with the winner (`action: auto_setup`). The Squad page shows the best XI right now, independent of any opponent; the Decision-analysis page gives the general advice for an unknown opponent.
- **Lineup Lab** (`/lineup/`, Coach): Interactive pitch. Drag a player onto another to swap, drag a bench player onto the pitch to substitute (tap-tap also works on phones). Any formation is allowed (presets + custom such as `4-1-2-3`, 10 outfield players). The win probability is recalculated live by `core/services/lineup.py`:
  - `Win% = smoothed history vs opponent style + 0.6 × matchup index + plan effect (payoff matrix) + venue (home +3 / away -3)`, clamped to `5–95`.
  - Matchup index = our attack vs their defence, midfield duel, our defence vs their attack, weighted by our playing style; a line with more players is stronger.
  - Players out of position keep `72–88%` of their strength (goalkeeper `35%`); `Limited` players count at `90%`; `Unavailable` players can never be picked.
  - Buttons: *Optimize XI* (hill-climbing, keeps natural positions), *Find best setup* (9 formations × 3 styles), *Apply best XI*, *Reset*; a change log shows the effect of every change.
- **Opponents** (`/opponents/`): Scouting profile per opponent (style, formation, attack/midfield/defence ratings `0–100`). Profiles for upcoming fixtures are created automatically as `PLACEHOLDERS` — edit them with real scouting data. In the Lineup Lab you can also change the opponent's numbers on the fly and "Save as profile".
- Static pitch diagram on the Squad page (suggested XI).
- The SQL script's primary keys are not `IDENTITY`, so the app assigns `MAX(id)+1` on insert.
- After a match is played: Analyst → Matches → Edit (result, goals), then Match Stats (player ratings).
