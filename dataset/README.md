# Dataset

No publicly available external dataset matched the specific combined requirements of this Decision Support System (player match stats, daily wellness/readiness logs, medical availability status, and opponent tactical styles in one relational schema).

Therefore, we created and populated our own custom relational database (`FTIDSS_DB`) containing realistic sample data tailored to the project's business problem and decision-making models.

The full database schema and seed data can be found in the `../database/` directory:
- `FTIDSS_Full_Database_With_Data.sql` — Core tables and populated historical records.
- `02_Add_Upcoming_Matches.sql` — Additional upcoming fixtures for decision simulation.
