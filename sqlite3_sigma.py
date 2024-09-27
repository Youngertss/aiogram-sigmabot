import sqlite3 as sql

async def db_start():
    global db, cur
    
    db = sql.connect("sigma_db.db")
    cur = db.cursor()

async def get_curr_question(id):
    curr_question = cur.execute(f"SELECT * FROM questions WHERE id=={id}").fetchone()
    
    return curr_question