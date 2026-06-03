from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///grade.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# --------------------
# 数据库模型
# --------------------
class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sid = db.Column(db.String(20), unique=True, nullable=False)
    name = db.Column(db.String(50), nullable=False)
    class_name = db.Column(db.String(50))

class Course(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)

class Grade(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'))
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'))
    score = db.Column(db.Float, nullable=False)

# --------------------
# 路由
# --------------------
@app.route('/')
def index():
    return render_template('index.html')

# 学生管理
@app.route('/students', methods=['GET', 'POST'])
def students():
    if request.method == 'POST':
        s = Student(
            sid=request.form['sid'],
            name=request.form['name'],
            class_name=request.form['class_name']
        )
        db.session.add(s)
        db.session.commit()
        return redirect(url_for('students'))

    students = Student.query.all()
    return render_template('student.html', students=students)

# 课程管理
@app.route('/courses', methods=['GET', 'POST'])
def courses():
    if request.method == 'POST':
        c = Course(name=request.form['name'])
        db.session.add(c)
        db.session.commit()
        return redirect(url_for('courses'))

    courses = Course.query.all()
    return render_template('course.html', courses=courses)

# 成绩录入
@app.route('/grades', methods=['GET', 'POST'])
def grades():
    if request.method == 'POST':
        g = Grade(
            student_id=request.form['student_id'],
            course_id=request.form['course_id'],
            score=float(request.form['score'])
        )
        db.session.add(g)
        db.session.commit()
        return redirect(url_for('grades'))

    grades = Grade.query.all()
    students = Student.query.all()
    courses = Course.query.all()
    return render_template(
        'grade.html',
        grades=grades,
        students=students,
        courses=courses
    )

# 成绩统计
@app.route('/statistics')
def statistics():
    avg_score = db.session.query(db.func.avg(Grade.score)).scalar()
    max_score = db.session.query(db.func.max(Grade.score)).scalar()
    min_score = db.session.query(db.func.min(Grade.score)).scalar()

    return render_template(
        'statistics.html',
        avg=round(avg_score, 2),
        max=max_score,
        min=min_score
    )

# --------------------
# 启动
# --------------------
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)