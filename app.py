from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey, Table
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
from flask_login import UserMixin

Base = declarative_base()

job_to_category = Table(
    'job_to_category', Base.metadata,
    Column('job_id', Integer, ForeignKey('jobs.id')),
    Column('category_id', Integer, ForeignKey('categories.id'))
)

class User(Base, UserMixin):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True, autoincrement=True)
    surname = Column(String)
    name = Column(String)
    age = Column(Integer)
    position = Column(String)
    speciality = Column(String)
    address = Column(String)
    email = Column(String, unique=True)
    hashed_password = Column(String)
    modified_date = Column(DateTime, default=datetime.now)

    jobs = relationship("Jobs", back_populates="team_leader_rel")
    departments_chief = relationship("Department", foreign_keys="Department.chief")

    def __repr__(self):
        return f"<Colonist> {self.id} {self.surname} {self.name}"

class Jobs(Base):
    __tablename__ = 'jobs'
    id = Column(Integer, primary_key=True, autoincrement=True)
    team_leader = Column(Integer, ForeignKey('users.id'))
    job = Column(String)
    work_size = Column(Integer)
    collaborators = Column(String)
    start_date = Column(DateTime, default=datetime.now)
    end_date = Column(DateTime, nullable=True)
    is_finished = Column(Boolean, default=False)

    team_leader_rel = relationship("User", back_populates="jobs")
    categories = relationship("Category", secondary=job_to_category, back_populates="jobs")

    def __repr__(self):
        return f"<Job> {self.job}"

class Department(Base):
    __tablename__ = 'departments'
    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String)
    chief = Column(Integer, ForeignKey('users.id'))
    members = Column(String)
    email = Column(String)

class Category(Base):
    __tablename__ = 'categories'
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, unique=True)

    jobs = relationship("Jobs", secondary=job_to_category, back_populates="categories")