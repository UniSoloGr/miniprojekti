from config import db, app
from sqlalchemy import text
import os
import sqlite3

def reset_db():
  print(f"Clearing contents from table Sources")
  sql = text(f"DELETE FROM Sources")
  db.session.execute(sql)
  db.session.commit()

def tables():
  """Returns all table names from the database"""
  sql = text(
    "SELECT name FROM sqlite_master "
    "WHERE type = 'table' AND name NOT LIKE 'sqlite_%'"
  )

  result = db.session.execute(sql)
  return [row[0] for row in result.fetchall()]

def setup_db():
  """
    Creating the database
    If database tables already exist, those are dropped before the creation
  """
  tables_in_db = tables()
  if len(tables_in_db) > 0:
    print(f"Tables exist, dropping: {', '.join(tables_in_db)}")
    for table in reversed(tables_in_db):
      sql = text(f"DROP TABLE {table}")
      db.session.execute(sql)
    db.session.commit()

  print("Creating database")
  
  # Read schema from schema.sql file
  schema_path = os.path.join(os.path.dirname(__file__), 'schema.sql')
  with open(schema_path, 'r') as f:
    schema_sql = f.read().strip()
  
  statement = ""
  for line in schema_sql.splitlines():
    statement += line + "\n"
    if sqlite3.complete_statement(statement):
      db.session.execute(text(statement))
      statement = ""

  if statement.strip():
    raise ValueError("Incomplete SQL statement in schema.sql")

  db.session.commit()

if __name__ == "__main__":
    with app.app_context():
      setup_db()
