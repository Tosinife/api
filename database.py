from sqlalchemy import create_engine, Column, Integer, String, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

DATABASE_URL = "sqlite:///./students.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

Base = declarative_base()

class StudentDB(Base):
    __tablename__ = "students"

    id =  Column(Integer, primary_key=True)
    name = Column(String)
    score = Column(Integer)
    teacher_id = Column(Integer, ForeignKey("teachers.id"))
    teacher = relationship(
        "TeacherDB",
        back_populates="students"
    )

class TeacherDB(Base):
    __tablename__ = "teachers"

    id = Column(Integer, primary_key=True)
    name = Column(String)
    students = relationship(
        "StudentDB",
        back_populates="teacher"
    )

class UserDB(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    email = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(String, default="user", nullable=False)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()

Base.metadata.create_all(bind=engine)

# with engine.connect() as connection:
#     connection.exec_driver_sql(
#         "ALTER TABLE users ADD COLUMN role VARCHAR DEFAULT 'user' NOT NULL"
#     )

# with SessionLocal() as db:
#     user = db.query(UserDB).filter(
#         UserDB.email == "test@gmail.com"
#     ).first()

#     if user and user.role is None:
#         user.role = "user"
#         db.commit()

# with SessionLocal() as db:
#     user = db.query(UserDB).filter(
#         UserDB.email == "test@gmail.com"
#     ).first()

#     if user:
#         user.role = "admin"
#         db.commit()