import pandas as pd
from sqlalchemy import create_engine
import urllib.parse

# MySQL connection details
username = 'root'
password = urllib.parse.quote_plus('Ri@z0647')  # Encode special characters in password
host = 'localhost'
port = 3306
database = 'pakistanelectoraldb'

# Path to the cleaned Constituency_Statistics CSV file
csv_file_path = r'E:\LastSemester\Database Engineering\DBE Project\DBE Project Datasets\cleaned_constituency_statistics.csv'

# Step 1: Load the CSV file
print("📄 Reading cleaned_constituency_statistics.csv...")
df = pd.read_csv(csv_file_path)

# Step 2: Validate required columns
required_columns = [
    'StatsID', 'ElectionID', 'ConstituencyID', 'District',
    'ValidVotes', 'RejectedVotes', 'RegisteredVotes',
    'TotalVotes', 'TurnoutPercentage'
]
missing = [col for col in required_columns if col not in df.columns]
if missing:
    raise ValueError(f"❌ Missing required columns in CSV: {missing}")

# Step 3: Connect to MySQL using SQLAlchemy
print("🔌 Connecting to MySQL...")
engine = create_engine(f'mysql+mysqlconnector://{username}:{password}@{host}:{port}/{database}', pool_pre_ping=True)

# Step 4: Insert into the Constituency_Statistics table
print("📥 Inserting data into 'Constituency_Statistics' table...")
df.to_sql(
    name='Constituency_Statistics',
    con=engine,
    if_exists='append',     # Append to existing data
    index=False,            # Do not write DataFrame index
    chunksize=1000,         # Insert in batches of 1000 rows
    method='multi'          # Use multi-row insert
)

print("✅ Data inserted successfully into 'Constituency_Statistics' table.")
