import sqlite3
from database import SessionLocal, StudentDB, TeacherDB

connection = sqlite3.connect("students.db")

cursor = connection.cursor()

# cursor.execute("""
# SELECT students.name, students.score, teachers.name
# FROM students
# JOIN teachers
# ON students.teacher_id = teachers.id
# """)

# connection.commit()

# student = cursor.fetchall()
# print(student)

# connection.close()

# db = SessionLocal()

# student = db.query(StudentDB).filter(
#     StudentDB.name == "Tosin"
# ).first()

# print(student.name)
# print(student.teacher.name)

# db.close()

# teacher = db.query(TeacherDB).filter(
#     TeacherDB.name == "Mr John"
# ).first()

# print(teacher.name)

# for student in teacher.students:
#     print(student.name)

# db.close()

cursor.execute("""
INSERT INTO teachers (name)
VALUES ('Olala')
""")

connection.commit()

print("Successfully added")

connection.close()