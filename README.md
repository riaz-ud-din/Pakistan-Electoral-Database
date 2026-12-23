# Pakistan Electoral Database (1970–2018)

A relational database of Pakistan's National Assembly election data across ten general elections, with a PyQt5 desktop application for viewing and editing records in MySQL.

Built as a Database Engineering course project at the Department of Electrical Engineering, Namal University, Mianwali (June 2025).

> **Data accuracy warning:** the processed result file links many rows to the wrong candidate, and many to the wrong party. Do not use it for research or analysis until it is regenerated. See [Known issues](#known-issues). For analysis, use the source file `Datasets/election-database-1970-2018.csv`.

## Features

- Seven-table schema normalized to 3NF
- Desktop GUI with a tab for each table: insert, update, delete, search and refresh
- Database access from the GUI through MySQL stored procedures
- Ten sample analytical SQL queries (in the project report)

**Elections covered:** 1970, 1977, 1988, 1990, 1993, 1997, 2002, 2008, 2013, 2018. Provincial Assembly seats are not included.

## Repository structure

| Path | Description |
|---|---|
| `PakistanElectoralDB_GUI.py` | PyQt5 desktop application |
| `Insert_Data_into_Database.py` | Loads **only** the constituency statistics table |
| `PakistanElectoralDB Project Final Report.pdf` | Design document: data dictionary, ERD, normalization, DDL, queries, stored procedures, screenshots |
| `DBE_Project ERD_Final.jpg` | Entity relationship diagram |
| `Normalized  Schema.png` | Normalized schema diagram |
| `Datasets/` | Source and processed data |

### Datasets

| File | Rows | Contents |
|---|---|---|
| `election-database-1970-2018.csv` | 19,420 | Original source data |
| `party.csv` | 578 | Party IDs and names |
| `candidate.csv` | 15,911 | Candidate IDs, names, party |
| `election.csv` | 10 | Election IDs and years |
| `constituency.csv` | 953 | Constituency, district, division, province, zone, region |
| `election_result_cleaned.csv` | 19,420 | Votes per result row |
| `cleaned_constituency_statistics.csv` | 2,246 | Valid, rejected, registered and total votes, turnout |
| `result3.zip` | n/a | Another set of processed CSVs, with different result and statistics row counts |

## Database design

![Entity relationship diagram](DBE_Project%20ERD_Final.jpg)

![Normalized schema](Normalized%20%20Schema.png)

| Table | Primary key | References |
|---|---|---|
| `Party` | `PartyID` | |
| `Candidate` | `CandidateID` | `Party` |
| `Election` | `ElectionID` | |
| `Constituency` | `ConstituencyID`, `District` | |
| `ConstituencyDetails` | `ConstituencyID`, `District` | `Constituency` |
| `Election_Result` | `ResultID` | `Election`, `Constituency`, `Candidate`, `Party` |
| `Constituency_Statistics` | `StatsID` | `Election`, `ConstituencyDetails` |

## Getting started

### Requirements

- Python 3
- MySQL Server 8 (recommended)

```bash
git clone https://github.com/riaz-ud-din/Pakistan-Electoral-Database.git
cd Pakistan-Electoral-Database
pip install PyQt5 mysql-connector-python pandas sqlalchemy
```

### 1. Create the schema

```sql
CREATE DATABASE PakistanElectoralDB;
USE PakistanElectoralDB;

CREATE TABLE Party (
  PartyID VARCHAR(10) PRIMARY KEY,
  PartyShortName VARCHAR(150),
  PartyFullName VARCHAR(200)
);
CREATE TABLE Candidate (
  CandidateID VARCHAR(15) PRIMARY KEY,
  PartyID VARCHAR(10),
  CandidateName VARCHAR(150),
  FOREIGN KEY (PartyID) REFERENCES Party(PartyID)
);
CREATE TABLE Election (
  ElectionID VARCHAR(10) PRIMARY KEY,
  ElectionYear YEAR
);
CREATE TABLE Constituency (
  ConstituencyID VARCHAR(20),
  District VARCHAR(150),
  PRIMARY KEY (ConstituencyID, District)
);
CREATE TABLE ConstituencyDetails (
  ConstituencyID VARCHAR(20),
  District VARCHAR(150),
  Division VARCHAR(150),
  Province VARCHAR(150),
  Zone VARCHAR(150),
  Region VARCHAR(150),
  PRIMARY KEY (ConstituencyID, District),
  FOREIGN KEY (ConstituencyID, District) REFERENCES Constituency(ConstituencyID, District)
);
CREATE TABLE Election_Result (
  ResultID VARCHAR(20) PRIMARY KEY,
  ElectionID VARCHAR(10),
  ConstituencyID VARCHAR(20),
  District VARCHAR(150),
  CandidateID VARCHAR(15),
  PartyID VARCHAR(10),
  Votes INT,
  FOREIGN KEY (ElectionID) REFERENCES Election(ElectionID),
  FOREIGN KEY (ConstituencyID, District) REFERENCES Constituency(ConstituencyID, District),
  FOREIGN KEY (CandidateID) REFERENCES Candidate(CandidateID),
  FOREIGN KEY (PartyID) REFERENCES Party(PartyID)
);
CREATE TABLE Constituency_Statistics (
  StatsID VARCHAR(10) PRIMARY KEY,
  ElectionID VARCHAR(10),
  ConstituencyID VARCHAR(20),
  District VARCHAR(150),
  ValidVotes INT,
  RejectedVotes INT,
  RegisteredVotes INT,
  TotalVotes INT,
  TurnoutPercentage DECIMAL(5,2),
  FOREIGN KEY (ElectionID) REFERENCES Election(ElectionID),
  FOREIGN KEY (ConstituencyID, District) REFERENCES ConstituencyDetails(ConstituencyID, District)
);
```

### 2. Create the stored procedures

The GUI will not work without them. Run the SQL in **section 5.3 of the project report**. It is not yet available as a separate `.sql` file.

### 3. Load the data

Save this as `load_data.py` in the repository root, set the `DB_PASSWORD` environment variable, and run it once on the empty tables. It replaces `Insert_Data_into_Database.py`.

```python
import os
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

engine = create_engine(URL.create(
    "mysql+mysqlconnector", username="root",
    password=os.environ["DB_PASSWORD"],
    host="localhost", database="PakistanElectoralDB"))

def read(name):
    return pd.read_csv(f"Datasets/{name}.csv")

# NA-27 (Tribal Area) is listed twice; keep the first entry
places = read("constituency").drop_duplicates(["ConstituencyID", "District"])
results = read("election_result_cleaned")
# C0000 marks a missing candidate name and is not in candidate.csv
results["CandidateID"] = results["CandidateID"].replace("C0000", None)

tables = [
    ("Party", read("party")),
    ("Candidate", read("candidate")),
    ("Election", read("election")),
    ("Constituency", places[["ConstituencyID", "District"]]),
    ("ConstituencyDetails", places),
    ("Election_Result", results),
    ("Constituency_Statistics", read("cleaned_constituency_statistics")),
]
with engine.begin() as con:
    for table, data in tables:
        data.to_sql(table, con, if_exists="append", index=False, chunksize=1000)
        print(f"{table}: {len(data)} rows")
```

### 4. Run the application

Set your MySQL credentials in `db_config` inside `PakistanElectoralDB_GUI.py`, then run:

```bash
python PakistanElectoralDB_GUI.py
```

## Sample queries

Section 4.4 of the report covers top vote-getters, party presence, rejection rates, turnout and party performance. Several need fixes (see below). This example returns the winners of the 2013 election, but its names and parties are only as reliable as the loaded data:

```sql
SELECT er.ConstituencyID, er.District, c.CandidateName, p.PartyShortName, er.Votes
FROM Election_Result er
JOIN Election e ON er.ElectionID = e.ElectionID
LEFT JOIN Candidate c ON er.CandidateID = c.CandidateID
JOIN Party p ON er.PartyID = p.PartyID
WHERE e.ElectionYear = 2013
  AND er.Votes = (SELECT MAX(x.Votes) FROM Election_Result x
                  WHERE x.ElectionID = er.ElectionID
                    AND x.ConstituencyID = er.ConstituencyID
                    AND x.District = er.District);
```

## Known issues

These come from comparing the processed files with the source CSV row by row.

**Data**

- **Candidate links are wrong.** Of 16,057 result rows that have a candidate name in the source, only 5 link to that same name through `CandidateID`. The IDs appear to be shifted relative to `candidate.csv`.
- **Party links are often wrong.** `PartyID` matches the source party for about 64% of result rows. Errors begin with the 1990 election.
- **2018 has no candidate names** in the source data (3,363 rows).
- **Missing votes appear as 0** in the processed result file.
- **Party names are not standardized.** For example, independents appear as `Independent`, `IND`, `INDEP` and other variants.
- **One impossible turnout value:** 467.19% (1990, NA-133, Karachi City).
- **Statistics are incomplete**, with blank values in several columns.

**Sample queries in the report**

- Queries 4, 7 and 10 find the maximum votes across all elections, not within each election.
- Query 7 also joins statistics without matching `ElectionID`.
- Outputs shown in the report may differ from what the current files produce.

**Security**

- A database password is hardcoded in both Python scripts and in the report. Change it wherever it has been used, and read it from an environment variable instead. Deleting it from the files will not remove it from Git history.

## Future work

- Regenerate the result file from the source data, keeping candidate and party links intact
- Add the stored procedures and schema as `.sql` files
- Include Provincial Assembly results
- Add charts, CSV export, user authentication and a web interface (Flask or Django)

## Authors

- Riaz Ud Din
- Haider Ali
- Muhammad Ali

Submitted to Ms. Asiya Batool, Namal University.

## Data source

[Election Database 1970–2018, Open Data Pakistan](https://opendata.com.pk/dataset/election-database-1970-2018). Check the source's terms before reusing the data.

## License

No license file is currently included.
