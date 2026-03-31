from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
from functools import wraps
import os

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'librixa-secret-2024')

# ── MySQL Configuration ──────────────────────────────────────────
# Set these environment variables OR edit the defaults below:
#   MYSQL_USER     → your MySQL username      (default: root)
#   MYSQL_PASSWORD → your MySQL password      (default: password)
#   MYSQL_HOST     → MySQL server host        (default: localhost)
#   MYSQL_PORT     → MySQL server port        (default: 3306)
#   MYSQL_DB       → database name            (default: librixa)
#
# You can also set DATABASE_URL directly, e.g.:
#   mysql+pymysql://user:password@localhost:3306/librixa

MYSQL_USER     = os.environ.get('MYSQL_USER',     'root')
MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD', 'password')
MYSQL_HOST     = os.environ.get('MYSQL_HOST',     'localhost')
MYSQL_PORT     = os.environ.get('MYSQL_PORT',     '3306')
MYSQL_DB       = os.environ.get('MYSQL_DB',       'librixa')

DEFAULT_DB_URL = f'mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DB}'

app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', DEFAULT_DB_URL)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
    'pool_recycle': 280,        # recycle connections before MySQL's wait_timeout
    'pool_pre_ping': True,      # test connection health before using it
}
db = SQLAlchemy(app)

# ──────────────────────────── MODELS ────────────────────────────

class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.String(20), unique=True, nullable=False)
    title = db.Column(db.String(200), nullable=False)
    author = db.Column(db.String(100), nullable=False)
    quantity = db.Column(db.Integer, default=1)
    added_at = db.Column(db.DateTime, default=datetime.utcnow)

class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    reg_no = db.Column(db.String(20), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    name = db.Column(db.String(100), default='')
    email = db.Column(db.String(120), default='')
    phone = db.Column(db.String(15), default='')
    department = db.Column(db.String(50), default='')
    year = db.Column(db.String(10), default='')
    borrows = db.relationship('BorrowRecord', backref='student', lazy=True)

class BorrowRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    book_id = db.Column(db.Integer, db.ForeignKey('book.id'), nullable=False)
    borrow_date = db.Column(db.DateTime, default=datetime.utcnow)
    days = db.Column(db.Integer, nullable=False)
    due_date = db.Column(db.DateTime)
    return_date = db.Column(db.DateTime, nullable=True)
    status = db.Column(db.String(20), default='borrowed')
    book = db.relationship('Book')

    def __init__(self, **kw):
        super().__init__(**kw)
        if not self.due_date and self.days:
            self.due_date = datetime.utcnow() + timedelta(days=self.days)

class BookHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    action = db.Column(db.String(20))
    title = db.Column(db.String(200))
    author = db.Column(db.String(100))
    quantity = db.Column(db.String(20))
    time = db.Column(db.DateTime, default=datetime.utcnow)

# ──────────────────────────── SEED DATA ─────────────────────────

DEFAULT_BOOKS = [
    ("B001","Data Structures","Mark Allen",10),
    ("B002","Operating Systems","Abraham Silberschatz",8),
    ("B003","Computer Networks","Andrew Tanenbaum",6),
    ("B004","Database Systems","Ramakrishnan",12),
    ("B005","Java Programming","Herbert Schildt",15),
    ("B006","Python Crash Course","Eric Matthes",9),
    ("B007","C Programming Language","Dennis Ritchie",7),
    ("B008","Algorithms Unlocked","Thomas Cormen",10),
    ("B009","Software Engineering","Ian Sommerville",11),
    ("B010","Computer Architecture","Morris Mano",8),
    ("B011","Web Technologies","Jeff Friesen",10),
    ("B012","Artificial Intelligence","Stuart Russell",6),
    ("B013","Machine Learning","Tom Mitchell",9),
    ("B014","Deep Learning","Ian Goodfellow",5),
    ("B015","Discrete Mathematics","Kenneth Rosen",14),
    ("B016","Cloud Computing","Rajkumar Buyya",7),
    ("B017","Cyber Security","William Stallings",6),
    ("B018","Data Mining","Jiawei Han",8),
    ("B019","Big Data Analytics","Viktor Mayer",9),
    ("B020","Internet of Things","Arshdeep Bahga",10),
    ("B021","Compiler Design","Aho Ullman",6),
    ("B022","Theory of Computation","Michael Sipser",7),
    ("B023","Digital Electronics","Tokheim",11),
    ("B024","Microprocessors","Ramesh Gaonkar",8),
    ("B025","Unix Concepts","Sumitabha Das",9),
    ("B026","Artificial Neural Networks","Bishop",6),
    ("B027","Pattern Recognition","Sergios Theodoridis",7),
    ("B028","Mobile Computing","Asoke Talukder",8),
    ("B029","Parallel Computing","Ananth Grama",6),
    ("B030","Blockchain Basics","Daniel Drescher",7),
    ("B031","Cryptography","Bruce Schneier",9),
    ("B032","Ethical Hacking","Patrick Engebretson",6),
    ("B033","Game Development","Unity Press",10),
    ("B034","Augmented Reality","Steve Aukstakalnis",5),
    ("B035","Human Computer Interaction","Alan Dix",8),
    ("B036","Digital Image Processing","Gonzalez",6),
    ("B037","Natural Language Processing","Jurafsky",7),
    ("B038","Information Retrieval","Manning",8),
    ("B039","Data Science Handbook","Jake VanderPlas",10),
    ("B040","Statistics for Engineers","Walpole",9),
    ("B041","Numerical Methods","Burden",7),
    ("B042","Software Testing","Ron Patton",8),
    ("B043","Agile Development","Robert Martin",6),
    ("B044","Clean Code","Robert C. Martin",12),
    ("B045","Refactoring","Martin Fowler",9),
    ("B046","DevOps Handbook","Gene Kim",7),
    ("B047","System Design","Alex Xu",10),
    ("B048","Competitive Programming","Steven Halim",6),
    ("B049","Programming Paradigms","Peter Van Roy",8),
    ("B050","Computer Organization","Carl Hamacher",7),
]

with app.app_context():
    db.create_all()
    if Book.query.count() == 0:
        for bid, title, author, qty in DEFAULT_BOOKS:
            db.session.add(Book(book_id=bid, title=title, author=author, quantity=qty))
        db.session.commit()
    if not Student.query.filter_by(reg_no='24BCE1739').first():
        db.session.add(Student(
            reg_no='24BCE1739',
            password=generate_password_hash('Librixa@2024'),
            name='Kavitha',
            department='CSE',
            year='1'
        ))
        db.session.commit()

# ──────────────────────────── HELPERS ───────────────────────────

# CHANGED: admin password updated to Librixa@Admin2024
ADMIN_PASSWORD = 'Librixa@Admin2024'

def admin_required(f):
    @wraps(f)
    def dec(*a, **k):
        if not session.get('is_admin'):
            return redirect(url_for('admin_login'))
        return f(*a, **k)
    return dec

def student_required(f):
    @wraps(f)
    def dec(*a, **k):
        if not session.get('is_student'):
            return redirect(url_for('student_login'))
        return f(*a, **k)
    return dec

def late_fee_calc(borrow):
    if not borrow.due_date or borrow.status == 'returned':
        return 0
    check = borrow.return_date or datetime.utcnow()
    if check <= borrow.due_date:
        return 0
    days_late = (check - borrow.due_date).days
    weeks = (days_late + 6) // 7
    return 10 * (2 ** (weeks - 1))

def books_to_json(books):
    return [{'book_id': b.book_id, 'title': b.title,
             'author': b.author, 'quantity': b.quantity} for b in books]

@app.context_processor
def inject_now():
    return {'now': datetime.utcnow()}

# ──────────────────────────── INDEX ─────────────────────────────

@app.route('/')
def index():
    return render_template('index.html')

# ──────────────────────────── ADMIN AUTH ────────────────────────

@app.route('/admin-login.html', methods=['GET', 'POST'])
@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        uid = request.form.get('adminId', '').strip()
        pwd = request.form.get('adminPassword', '').strip()
        if uid == 'admin' and pwd == ADMIN_PASSWORD:
            session['is_admin'] = True
            return redirect(url_for('admin_dashboard'))
        flash('Invalid Admin Credentials', 'error')
    return render_template('admin-login.html')

@app.route('/admin/logout')
def admin_logout():
    session.pop('is_admin', None)
    return redirect(url_for('index'))

# ──────────────────────────── ADMIN DASHBOARD (with stats) ──────

@app.route('/admin-dashboard.html')
@app.route('/admin/dashboard')
@admin_required
def admin_dashboard():
    total_books     = Book.query.count()
    total_students  = Student.query.count()
    total_borrowed  = BorrowRecord.query.filter_by(status='borrowed').count()
    total_returned  = BorrowRecord.query.filter_by(status='returned').count()
    overdue         = BorrowRecord.query.filter(
                        BorrowRecord.status == 'borrowed',
                        BorrowRecord.due_date < datetime.utcnow()
                      ).count()
    recent_borrows  = BorrowRecord.query.order_by(
                        BorrowRecord.borrow_date.desc()).limit(5).all()
    return render_template('admin-dashboard.html',
        total_books=total_books,
        total_students=total_students,
        total_borrowed=total_borrowed,
        total_returned=total_returned,
        overdue=overdue,
        recent_borrows=recent_borrows
    )

# ──────────────────────────── MANAGE BOOKS ──────────────────────

@app.route('/manage-books.html')
@app.route('/admin/manage-books')
@admin_required
def manage_books():
    return render_template('manage-books.html')

@app.route('/add-book.html', methods=['GET', 'POST'])
@app.route('/admin/add-book', methods=['GET', 'POST'])
@admin_required
def add_book():
    if request.method == 'POST':
        book_id = request.form['bookId'].strip()
        title   = request.form['title'].strip()
        author  = request.form['author'].strip()
        qty     = int(request.form.get('quantity', 1))
        if not book_id or not title or not author or qty < 1:
            flash('All fields required', 'error')
            return redirect(url_for('add_book'))
        existing = Book.query.filter_by(book_id=book_id).first()
        if existing:
            existing.quantity += qty
            db.session.add(BookHistory(action='ADDED', title=existing.title, author=existing.author, quantity=f'+{qty}'))
        else:
            book = Book(book_id=book_id, title=title, author=author, quantity=qty)
            db.session.add(book)
            db.session.add(BookHistory(action='ADDED', title=title, author=author, quantity=f'+{qty}'))
        db.session.commit()
        flash('Book added successfully!', 'success')
        return redirect(url_for('manage_books'))
    return render_template('add-book.html')

@app.route('/remove-book.html', methods=['GET', 'POST'])
@app.route('/admin/remove-book', methods=['GET', 'POST'])
@admin_required
def remove_book():
    books = Book.query.order_by(Book.title).all()
    if request.method == 'POST':
        book_id = request.form['bookId']
        book = Book.query.filter_by(book_id=book_id).first()
        if book:
            if book.quantity > 1:
                book.quantity -= 1
                db.session.add(BookHistory(action='REMOVED', title=book.title, author=book.author, quantity='-1'))
            else:
                db.session.add(BookHistory(action='DELETED', title=book.title, author=book.author, quantity='-ALL'))
                db.session.delete(book)
            db.session.commit()
            flash('Book removed!', 'success')
        return redirect(url_for('remove_book'))
    return render_template('remove-book.html', books=books)

@app.route('/view-records.html')
@app.route('/admin/view-records')
@admin_required
def view_records():
    books = Book.query.order_by(Book.title).all()
    return render_template('view-records.html', books=books_to_json(books))

@app.route('/search-book.html')
@app.route('/admin/search-book')
@admin_required
def search_book_admin():
    q = request.args.get('q', '')
    if q:
        books = Book.query.filter(
            (Book.title.ilike(f'%{q}%')) |
            (Book.author.ilike(f'%{q}%')) |
            (Book.book_id.ilike(f'%{q}%'))
        ).all()
    else:
        books = Book.query.order_by(Book.title).all()
    return render_template('search-book.html', books=books_to_json(books), query=q)

@app.route('/book-history.html')
@app.route('/admin/book-history')
@admin_required
def book_history():
    added   = BookHistory.query.filter_by(action='ADDED').order_by(BookHistory.time.desc()).all()
    removed = BookHistory.query.filter(BookHistory.action.in_(['REMOVED','DELETED'])).order_by(BookHistory.time.desc()).all()
    return render_template('book-history.html', added=added, removed=removed)

# ──────────────────────────── STUDENT AUTH ──────────────────────

@app.route('/student-login.html', methods=['GET', 'POST'])
@app.route('/student/login', methods=['GET', 'POST'])
def student_login():
    if request.method == 'POST':
        reg_no = request.form.get('regNo', '').strip()
        pwd    = request.form.get('password', '').strip()
        student = Student.query.filter_by(reg_no=reg_no).first()
        if student and check_password_hash(student.password, pwd):
            session['is_student'] = True
            session['student_reg'] = reg_no
            session['student_id'] = student.id
            return redirect(url_for('student_dashboard'))
        flash('Invalid Register Number or Password', 'error')
    return render_template('student-login.html')

# ── NEW: Student Registration ────────────────────────────────────

@app.route('/student/register', methods=['GET', 'POST'])
def student_register():
    if request.method == 'POST':
        reg_no  = request.form.get('regNo', '').strip()
        name    = request.form.get('name', '').strip()
        dept    = request.form.get('department', '')
        year    = request.form.get('year', '')
        pwd     = request.form.get('password', '').strip()
        confirm = request.form.get('confirmPassword', '').strip()

        if not reg_no or not name or not pwd:
            flash('Register Number, Name and Password are required!', 'error')
            return redirect(url_for('student_register'))
        if pwd != confirm:
            flash('Passwords do not match!', 'error')
            return redirect(url_for('student_register'))
        if Student.query.filter_by(reg_no=reg_no).first():
            flash('Register Number already exists!', 'error')
            return redirect(url_for('student_register'))

        student = Student(
            reg_no=reg_no,
            name=name,
            department=dept,
            year=year,
            password=generate_password_hash(pwd)
        )
        db.session.add(student)
        db.session.commit()
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('student_login'))
    return render_template('student-register.html')

@app.route('/student/logout')
def student_logout():
    session.pop('is_student', None)
    session.pop('student_reg', None)
    session.pop('student_id', None)
    return redirect(url_for('index'))

# ──────────────────────────── STUDENT PAGES ─────────────────────

@app.route('/student-dashboard.html')
@app.route('/student/dashboard')
@student_required
def student_dashboard():
    student = Student.query.get(session['student_id'])
    return render_template('student-dashboard.html', student=student)

@app.route('/student-profile.html', methods=['GET', 'POST'])
@app.route('/student/profile', methods=['GET', 'POST'])
@student_required
def student_profile():
    student = Student.query.get(session['student_id'])
    if request.method == 'POST':
        student.name       = request.form.get('name', '').strip()
        student.email      = request.form.get('email', '').strip()
        student.phone      = request.form.get('phone', '').strip()
        student.department = request.form.get('department', '')
        student.year       = request.form.get('year', '')
        db.session.commit()
        flash('Profile Updated Successfully', 'success')
        return redirect(url_for('student_profile'))
    return render_template('student-profile.html', student=student)

@app.route('/student-search.html')
@app.route('/student/search')
@student_required
def student_search():
    title_q  = request.args.get('title', '')
    author_q = request.args.get('author', '')
    letter   = request.args.get('letter', 'ALL')
    query = Book.query
    if title_q:
        query = query.filter(Book.title.ilike(f'%{title_q}%'))
    if author_q:
        query = query.filter(Book.author.ilike(f'%{author_q}%'))
    if letter and letter != 'ALL':
        query = query.filter(Book.title.ilike(f'{letter}%'))
    books = query.order_by(Book.title).all()
    return render_template('student-search.html', books=books_to_json(books))

@app.route('/borrow-book.html', methods=['GET', 'POST'])
@app.route('/student/borrow', methods=['GET', 'POST'])
@student_required
def borrow_book():
    book_id = request.args.get('bookId') or request.form.get('bookId')
    book = Book.query.filter_by(book_id=book_id).first()
    if not book or book.quantity == 0:
        flash('Book unavailable', 'error')
        return redirect(url_for('student_search'))
    if request.method == 'POST':
        days = int(request.form.get('days', 0))
        if not days:
            flash('Please select number of days', 'error')
            return redirect(url_for('borrow_book', bookId=book_id))
        record = BorrowRecord(
            student_id=session['student_id'],
            book_id=book.id,
            days=days,
            due_date=datetime.utcnow() + timedelta(days=days)
        )
        book.quantity -= 1
        db.session.add(record)
        db.session.commit()
        flash('Book borrowed successfully!', 'success')
        return redirect(url_for('student_dashboard'))
    return render_template('borrow-book.html', book=book)

@app.route('/return-books.html', methods=['GET', 'POST'])
@app.route('/student/return', methods=['GET', 'POST'])
@student_required
def return_books():
    if request.method == 'POST':
        record_id = int(request.form['record_id'])
        record = BorrowRecord.query.get(record_id)
        if record and record.student_id == session['student_id']:
            record.return_date = datetime.utcnow()
            record.status = 'returned'
            record.book.quantity += 1
            db.session.commit()
            flash('Book returned successfully!', 'success')
        return redirect(url_for('return_books'))
    borrows = BorrowRecord.query.filter_by(
        student_id=session['student_id'], status='borrowed'
    ).all()
    return render_template('return-books.html', borrows=borrows)

@app.route('/late-fee.html')
@app.route('/student/late-fee')
@student_required
def late_fee():
    borrows = BorrowRecord.query.filter_by(
        student_id=session['student_id'], status='borrowed'
    ).all()
    fee_data = []
    total = 0
    for b in borrows:
        fee = late_fee_calc(b)
        days_late = max(0, (datetime.utcnow() - b.due_date).days) if b.due_date else 0
        fee_data.append({'record': b, 'fee': fee, 'days_late': days_late})
        total += fee
    return render_template('late-fee.html', fee_data=fee_data, total=total)

@app.route('/student/canvas')
@app.route('/canvas.html')
@student_required
def canvas_page():
    return render_template('canvas.html')

@app.route('/api/books')
def api_books():
    books = Book.query.order_by(Book.title).all()
    return jsonify([{'bookId': b.book_id, 'title': b.title,
                     'author': b.author, 'quantity': b.quantity} for b in books])

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
