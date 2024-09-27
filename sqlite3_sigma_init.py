import sqlite3

# Создаем подключение к базе данных
conn = sqlite3.connect('sigma_db.db')
cursor = conn.cursor()

cursor.execute('''
    CREATE TABLE IF NOT EXISTS questions (
        id TEXT PRIMARY KEY,
        question TEXT,
        answer1 TEXT,
        answer2 TEXT,
        answer3 TEXT,
        prize1 INTEGER,
        prize2 INTEGER,
        prize3 INTEGER
    )
''')

# Читаем текст из файла и разделяем его на вопросы
with open('quest.txt', 'r', encoding='utf-8') as file:
    lines = file.readlines()

# Индекс вопроса, начинаем с 1
question_id = 0

# Обрабатываем каждую строку из файла
for i in range(0, len(lines), 4):
    question = lines[i].strip()
    answers = [lines[i + j].strip() for j in range(1, 4)]
    prizes = [int(answers[j].split()[-1]) for j in range(3)]

    # Записываем данные в базу данных
    cursor.execute("INSERT INTO questions (id, question, answer1, answer2, answer3, prize1, prize2, prize3) VALUES (?, ?, ?, ?, ?, ?, ?, ?)", 
                   (question_id, question, answers[0][:-3], answers[1][:-3], answers[2][:-3], prizes[0], prizes[1], prizes[2]))

    # Увеличиваем индекс вопроса
    question_id += 1

# Сохраняем изменения и закрываем соединение
conn.commit()
conn.close()