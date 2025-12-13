import os
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app import Base, User, Jobs, Department, Category, job_to_category

app = Flask(__name__)
app.config['SECRET_KEY'] = 'mars-secret-key'

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

DB_NAME = 'mars_explorer.db'

def get_db_session():
    engine = create_engine(f'sqlite:///{DB_NAME}')
    Session = sessionmaker(bind=engine)
    return Session()

@login_manager.user_loader
def load_user(user_id):
    session = get_db_session()
    user = session.query(User).filter(User.id == int(user_id)).first()
    session.close()
    return user

def init_db_if_needed():
    engine = create_engine(f'sqlite:///{DB_NAME}')
    Base.metadata.create_all(engine)
    session = get_db_session()

    if session.query(User).first():
        session.close()
        return

    users_data = [
        {"surname": "Скотт", "name": "Ридли", "age": 21, "position": "капитан",
         "speciality": "инженер-исследователь", "address": "module_1", "email": "scott_chief@mars.org"},
        {"surname": "Смит", "name": "Джон", "age": 25, "position": "пилот",
         "speciality": "инженер-пилот", "address": "module_1", "email": "john@mars.org"},
        {"surname": "Браун", "name": "Алиса", "age": 17, "position": "стажёр",
         "speciality": "аналитик данных", "address": "module_1", "email": "alice@mars.org"},
        {"surname": "Уилсон", "name": "Майк", "age": 30, "position": "инженер средней категории",
         "speciality": "механик", "address": "module_2", "email": "mike@mars.org"},
        {"surname": "Дэвис", "name": "Эмма", "age": 28, "position": "главный учёный",
         "speciality": "геолог", "address": "module_2", "email": "emma@mars.org"},
        {"surname": "Тейлор", "name": "Крис", "age": 16, "position": "помощник",
         "speciality": "биолог", "address": "module_1", "email": "chris@mars.org"}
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
            hashed_password=generate_password_hash("qwerty")
        )
        session.add(user)

    categories = ["Развертывание", "Исследование", "Обслуживание", "Разведка"]
    for cat_name in categories:
        cat = Category(name=cat_name)
        session.add(cat)

    session.commit()

    job = Jobs(
        team_leader=1,
        job="развертывание жилых модулей 1 и 2",
        work_size=15,
        collaborators="2, 3",
        is_finished=False
    )
    session.add(job)
    session.commit()

    deployment_cat = session.query(Category).filter(Category.name == "Развертывание").first()
    if deployment_cat:
        job.categories.append(deployment_cat)
        session.commit()

    dept = Department(
        title="геологическая разведка",
        chief=5,
        members="4,5",
        email="geology@mars.org"
    )
    session.add(dept)
    session.commit()
    session.close()

@app.route('/')
def index():
    session = get_db_session()
    jobs = session.query(Jobs).all()
    job_data = []
    for j in jobs:
        leader = j.team_leader_rel
        categories = [c.name for c in j.categories]
        job_data.append({
            'id': j.id,
            'job': j.job,
            'leader_name': f"{leader.surname} {leader.name}" if leader else "Неизвестно",
            'work_size': j.work_size,
            'collaborators': j.collaborators,
            'is_finished': j.is_finished,
            'categories': ', '.join(categories),
            'can_edit': (current_user.is_authenticated and (current_user.id == j.team_leader or current_user.id == 1))
        })
    session.close()
    return render_template('index.html', jobs=job_data, user=current_user)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        session = get_db_session()
        user = session.query(User).filter(User.email == email).first()
        session.close()
        if user and check_password_hash(user.hashed_password, password):
            login_user(user)
            return redirect(url_for('index'))
        flash('Неверный логин или пароль')
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        if request.form['password'] != request.form['confirm_password']:
            flash('Пароли не совпадают')
            return render_template('register.html')
        session = get_db_session()
        if session.query(User).filter(User.email == request.form['email']).first():
            flash('Пользователь с таким email уже существует')
            session.close()
            return render_template('register.html')
        user = User(
            surname=request.form['surname'],
            name=request.form['name'],
            age=int(request.form['age']),
            position=request.form['position'],
            speciality=request.form['speciality'],
            address=request.form['address'],
            email=request.form['email'],
            hashed_password=generate_password_hash(request.form['password'])
        )
        session.add(user)
        session.commit()
        session.close()
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/add_job', methods=['GET', 'POST'])
@login_required
def add_job():
    if request.method == 'POST':
        session = get_db_session()
        job = Jobs(
            team_leader=current_user.id,
            job=request.form['job'],
            work_size=int(request.form['work_size']),
            collaborators=request.form['collaborators'],
            is_finished='is_finished' in request.form
        )
        session.add(job)
        session.commit()

        cat_ids = request.form.getlist('categories')
        if cat_ids:
            categories = session.query(Category).filter(Category.id.in_(cat_ids)).all()
            for cat in categories:
                job.categories.append(cat)
            session.commit()
        session.close()
        return redirect(url_for('index'))
    
    session = get_db_session()
    categories = session.query(Category).all()
    session.close()
    return render_template('add_job.html', categories=categories)

@app.route('/edit_job/<int:job_id>', methods=['GET', 'POST'])
@login_required
def edit_job(job_id):
    session = get_db_session()
    job = session.query(Jobs).filter(Jobs.id == job_id).first()
    if not job or not (current_user.id == job.team_leader or current_user.id == 1):
        session.close()
        return redirect(url_for('index'))

    if request.method == 'POST':
        job.job = request.form['job']
        job.work_size = int(request.form['work_size'])
        job.collaborators = request.form['collaborators']
        job.is_finished = 'is_finished' in request.form

        job.categories.clear()
        cat_ids = request.form.getlist('categories')
        if cat_ids:
            new_cats = session.query(Category).filter(Category.id.in_(cat_ids)).all()
            for c in new_cats:
                job.categories.append(c)

        session.commit()
        session.close()
        return redirect(url_for('index'))

    categories = session.query(Category).all()
    job_cats = [c.id for c in job.categories]
    session.close()
    return render_template('edit_job.html', job=job, categories=categories, job_cats=job_cats)

@app.route('/delete_job/<int:job_id>')
@login_required
def delete_job(job_id):
    session = get_db_session()
    job = session.query(Jobs).filter(Jobs.id == job_id).first()
    if job and (current_user.id == job.team_leader or current_user.id == 1):
        session.delete(job)
        session.commit()
    session.close()
    return redirect(url_for('index'))

@app.route('/departments')
def departments():
    session = get_db_session()
    depts = session.query(Department).all()
    dept_data = []
    for d in depts:
        chief = session.query(User).filter(User.id == d.chief).first()
        dept_data.append({
            'id': d.id,
            'title': d.title,
            'chief_name': f"{chief.surname} {chief.name}" if chief else "Неизвестно",
            'members': d.members,
            'email': d.email,
            'can_edit': current_user.is_authenticated and (current_user.id == d.chief or current_user.id == 1)
        })
    session.close()
    return render_template('departments.html', depts=dept_data, user=current_user)

@app.route('/add_department', methods=['GET', 'POST'])
@login_required
def add_department():
    if request.method == 'POST':
        session = get_db_session()
        dept = Department(
            title=request.form['title'],
            chief=int(request.form['chief']),
            members=request.form['members'],
            email=request.form['email']
        )
        session.add(dept)
        session.commit()
        session.close()
        return redirect(url_for('departments'))
    return render_template('add_department.html')

@app.route('/edit_department/<int:dept_id>', methods=['GET', 'POST'])
@login_required
def edit_department(dept_id):
    session = get_db_session()
    dept = session.query(Department).filter(Department.id == dept_id).first()
    if not dept or not (current_user.id == dept.chief or current_user.id == 1):
        session.close()
        return redirect(url_for('departments'))

    if request.method == 'POST':
        dept.title = request.form['title']
        dept.chief = int(request.form['chief'])
        dept.members = request.form['members']
        dept.email = request.form['email']
        session.commit()
        session.close()
        return redirect(url_for('departments'))

    session.close()
    return render_template('edit_department.html', dept=dept)

@app.route('/delete_department/<int:dept_id>')
@login_required
def delete_department(dept_id):
    session = get_db_session()
    dept = session.query(Department).filter(Department.id == dept_id).first()
    if dept and (current_user.id == dept.chief or current_user.id == 1):
        session.delete(dept)
        session.commit()
    session.close()
    return redirect(url_for('departments'))

if __name__ == '__main__':
    if not os.path.exists(DB_NAME):
        init_db_if_needed()
    else:
        engine = create_engine(f'sqlite:///{DB_NAME}')
        Base.metadata.create_all(engine)
        session = get_db_session()
        if not session.query(User).first():
            session.close()
            init_db_if_needed()
        else:
            session.close()
    app.run(debug=True)