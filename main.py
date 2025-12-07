import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app import Base, User, Jobs, Department
from werkzeug.security import generate_password_hash
from datetime import datetime
from flask import Flask, render_template, request, redirect

app = Flask(__name__)
app.config['SECRET_KEY'] = 'mars-secret'

DB_NAME = 'mars_explorer.db'

def setup_database():
    engine = create_engine(f'sqlite:///{DB_NAME}')
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()

    if not session.query(User).first():
        users_data = [
            {"surname": "Scott", "name": "Ridley", "age": 21, "position": "captain",
             "speciality": "research engineer", "address": "module_1", "email": "scott_chief@mars.org"},
            {"surname": "Smith", "name": "John", "age": 25, "position": "pilot",
             "speciality": "flight engineer", "address": "module_1", "email": "john@mars.org"},
            {"surname": "Brown", "name": "Alice", "age": 17, "position": "intern",
             "speciality": "data analyst", "address": "module_1", "email": "alice@mars.org"},
            {"surname": "Wilson", "name": "Mike", "age": 30, "position": "middle engineer",
             "speciality": "mechanical engineer", "address": "module_2", "email": "mike@mars.org"},
            {"surname": "Davis", "name": "Emma", "age": 28, "position": "chief scientist",
             "speciality": "geologist", "address": "module_2", "email": "emma@mars.org"},
            {"surname": "Taylor", "name": "Chris", "age": 16, "position": "assistant",
             "speciality": "biologist", "address": "module_1", "email": "chris@mars.org"}
        ]
        for u in users_data:
            user = User(
                surname=u["surname"],
                name=u["name"],
                age=u["age"],
                position=u["position"],
                speciality=u["speciality"],
                address=u["address"],
                email=u["email"],
                hashed_password=generate_password_hash("defaultpassword")
            )
            session.add(user)

        job = Jobs(
            team_leader=1,
            job="deployment of residential modules 1 and 2",
            work_size=15,
            collaborators="2, 3",
            start_date=datetime.now(),
            is_finished=False
        )
        session.add(job)

        dept = Department(
            title="geological survey",
            chief=5,
            members="4,5",
            email="geology@mars.org"
        )
        session.add(dept)

        session.commit()
    session.close()

@app.route('/jobs')
def jobs_list():
    engine = create_engine(f'sqlite:///{DB_NAME}')
    Session = sessionmaker(bind=engine)
    session = Session()
    jobs = []
    for job in session.query(Jobs).all():
        leader = session.query(User).filter(User.id == job.team_leader).first()
        jobs.append({
            'id': job.id,
            'job': job.job,
            'leader_name': f"{leader.surname} {leader.name}" if leader else "Unknown",
            'work_size': job.work_size,
            'collaborators': job.collaborators,
            'is_finished': job.is_finished
        })
    session.close()
    return render_template('jobs.html', jobs=jobs)
    
@app.route('/register', methods=['GET', 'POST'])
def register_user():
    if request.method == 'POST':
        engine = create_engine(f'sqlite:///{DB_NAME}')
        Session = sessionmaker(bind=engine)
        session = Session()
        hashed = generate_password_hash(request.form['password'])
        user = User(
            surname=request.form['surname'],
            name=request.form['name'],
            age=int(request.form['age']),
            position=request.form['position'],
            speciality=request.form['speciality'],
            address=request.form['address'],
            email=request.form['email'],
            hashed_password=hashed
        )
        session.add(user)
        session.commit()
        session.close()
        return redirect('/register')
    return render_template('register_user.html')

@app.route('/add_job', methods=['GET', 'POST'])
def add_job():
    if request.method == 'POST':
        engine = create_engine(f'sqlite:///{DB_NAME}')
        Session = sessionmaker(bind=engine)
        session = Session()
        job = Jobs(
            team_leader=int(request.form['team_leader']),
            job=request.form['job'],
            work_size=int(request.form['work_size']),
            collaborators=request.form['collaborators'],
            is_finished='is_finished' in request.form
        )
        session.add(job)
        session.commit()
        session.close()
        return redirect('/add_job')
    return render_template('add_job.html')

@app.route('/add_department', methods=['GET', 'POST'])
def add_department():
    if request.method == 'POST':
        engine = create_engine(f'sqlite:///{DB_NAME}')
        Session = sessionmaker(bind=engine)
        session = Session()
        dept = Department(
            title=request.form['title'],
            chief=int(request.form['chief']),
            members=request.form['members'],
            email=request.form['email']
        )
        session.add(dept)
        session.commit()
        session.close()
        return redirect('/add_department')
    return render_template('add_department.html')

def task1_to_12():
    engine = create_engine(f'sqlite:///{DB_NAME}')
    Session = sessionmaker(bind=engine)
    session = Session()

    print("=== Task 4 ===")
    for user in session.query(User).filter(User.address == "module_1").all():
        print(user)

    print("\n=== Task 5 ===")
    for user in session.query(User).filter(
        User.address == "module_1",
        ~User.speciality.like('%engineer%'),
        ~User.position.like('%engineer%')
    ).all():
        print(user.id)

    print("\n=== Task 6 ===")
    for user in session.query(User).filter(User.age < 18).all():
        print(f"{user.surname} {user.name} {user.age} years old")

    print("\n=== Task 7 ===")
    for user in session.query(User).filter(
        (User.position.like('%chief%')) | (User.position.like('%middle%'))
    ).all():
        print(user)

    print("\n=== Task 8 ===")
    for job in session.query(Jobs).filter(Jobs.work_size < 20, Jobs.is_finished == False).all():
        print(job)

    print("\n=== Task 9 ===")
    max_team_size = 0
    job_teams = []
    for job in session.query(Jobs).all():
        collaborators = job.collaborators.split(',') if job.collaborators else []
        team_size = len(collaborators) + 1
        if team_size > max_team_size:
            max_team_size = team_size
            job_teams = [job]
        elif team_size == max_team_size:
            job_teams.append(job)
    for job in job_teams:
        leader = session.query(User).filter(User.id == job.team_leader).first()
        if leader:
            print(f"{leader.surname} {leader.name}")

    print("\n=== Task 10 ===")
    session.query(User).filter(User.address == "module_1", User.age < 21).update({"address": "module_3"})
    session.commit()

    print("\n=== Task 12 ===")
    user_hours = {}
    for job in session.query(Jobs).all():
        leader = job.team_leader
        if leader not in user_hours:
            user_hours[leader] = 0
        user_hours[leader] += job.work_size

    for dept in session.query(Department).filter(Department.id == 1).all():
        chief = dept.chief
        members_ids = [int(x.strip()) for x in dept.members.split(',') if x.strip().isdigit()]
        target_ids = set(members_ids + [chief])

        for user in session.query(User).filter(User.id.in_(target_ids)).all():
            if user.id in user_hours and user_hours[user.id] > 25:
                print(f"{user.surname} {user.name}")

    session.close()

if __name__ == '__main__':
    setup_database()
    task1_to_12()
    app.run(debug=True)