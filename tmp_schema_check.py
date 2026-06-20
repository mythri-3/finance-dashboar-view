from sqlalchemy import create_engine, inspect, text
import os
from dotenv import load_dotenv
load_dotenv()
engine = create_engine(os.getenv('DATABASE_URL'))
with engine.connect() as conn:
    res = conn.execute(text("SELECT column_name FROM information_schema.columns WHERE table_schema = current_schema() AND table_name = 'transactions' ORDER BY ordinal_position"))
    print([row[0] for row in res])
