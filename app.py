import os
from datetime import datetime
from flask import Flask, render_template, redirect, url_for, flash, request, session
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_secret_key_here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///bookstore.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Image Upload Configuration
UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message_category = 'info'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# --- MODELS ---
class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(60), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    orders = db.relationship('Order', backref='customer', lazy=True)

class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    author = db.Column(db.String(100), nullable=False)
    isbn = db.Column(db.String(20), unique=True, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    price = db.Column(db.Float, nullable=False)
    description = db.Column(db.Text, nullable=True)
    image_url = db.Column(db.String(200), default='https://via.placeholder.com/150')

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    date_posted = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    total_price = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), nullable=False, default='Paid')
    details = db.Column(db.Text, nullable=False)

# --- ROUTES ---
@app.route("/")
@app.route("/home")
def home():
    query = request.args.get('q')
    category = request.args.get('category')
    books_query = Book.query
    if query:
        books_query = books_query.filter((Book.title.contains(query)) | (Book.author.contains(query)) | (Book.isbn.contains(query)))
    if category:
        books_query = books_query.filter_by(category=category)
    books = books_query.all()
    categories = [r.category for r in db.session.query(Book.category).distinct()]
    return render_template('index.html', books=books, categories=categories)

@app.route("/register", methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated: return redirect(url_for('home'))
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        if password != confirm_password:
            flash('Passwords do not match!', 'danger')
            return render_template('register.html')
            
        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
        user = User(email=email, password=hashed_password)
        db.session.add(user)
        try:
            db.session.commit()
            flash('Account created! You can now log in.', 'success')
            return redirect(url_for('login'))
        except: 
            db.session.rollback()
            flash('Email already registered.', 'danger')
    return render_template('register.html')

@app.route("/login", methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated: return redirect(url_for('home'))
    if request.method == 'POST':
        user = User.query.filter_by(email=request.form.get('email')).first()
        if user and bcrypt.check_password_hash(user.password, request.form.get('password')):
            login_user(user)
            return redirect(url_for('home'))
        else: flash('Login Unsuccessful.', 'danger')
    return render_template('login.html')

@app.route("/logout")
def logout():
    logout_user()
    return redirect(url_for('home'))

@app.route("/add_to_cart/<int:book_id>", methods=['POST'])
def add_to_cart(book_id):
    quantity = int(request.form.get('quantity', 1))
    if 'cart' not in session: session['cart'] = []
    cart = session['cart']
    for _ in range(quantity): cart.append(book_id)
    session['cart'] = cart
    flash(f'Added {quantity} items to cart!', 'success')
    return redirect(url_for('home'))

@app.route("/cart")
def cart():
    cart_ids = session.get('cart', [])
    books = Book.query.filter(Book.id.in_(cart_ids)).all() if cart_ids else []
    display_books = [{'book': b, 'qty': cart_ids.count(b.id)} for b in books]
    total = sum(b.price * cart_ids.count(b.id) for b in books)
    return render_template('cart.html', books=display_books, total=total)

@app.route("/clear_cart")
def clear_cart():
    session.pop('cart', None)
    return redirect(url_for('cart'))

@app.route("/checkout", methods=['POST'])
@login_required
def checkout():
    cart_ids = session.get('cart', [])
    if not cart_ids: return redirect(url_for('home'))
    books = Book.query.filter(Book.id.in_(cart_ids)).all()
    total = sum(b.price * cart_ids.count(b.id) for b in books)
    details = ", ".join([f"{b.title} (x{cart_ids.count(b.id)})" for b in books])
    order = Order(user_id=current_user.id, total_price=total, details=details)
    db.session.add(order)
    db.session.commit()
    session.pop('cart', None)
    return redirect(url_for('checkout_success'))

@app.route("/checkout_success")
@login_required
def checkout_success():
    latest_order = Order.query.filter_by(user_id=current_user.id).order_by(Order.date_posted.desc()).first()
    return render_template('success.html', order=latest_order)

@app.route("/dashboard")
@login_required
def dashboard():
    orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.date_posted.desc()).all()
    return render_template('dashboard.html', orders=orders)

@app.route("/admin", methods=['GET', 'POST'])
@login_required
def admin():
    if not current_user.is_admin: return redirect(url_for('home'))
    if request.method == 'POST':
        try:
            image_url = 'https://via.placeholder.com/150'
            file = request.files.get('image_file')
            if file and allowed_file(file.filename):
                filename = secure_filename(f"{request.form.get('isbn')}_{file.filename}")
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                image_url = url_for('static', filename=f'uploads/{filename}')
            book = Book(title=request.form.get('title'), author=request.form.get('author'), 
                        isbn=request.form.get('isbn'), category=request.form.get('category'), 
                        price=float(request.form.get('price')), image_url=image_url,
                        description=request.form.get('description'))
            db.session.add(book)
            db.session.commit()
            flash('Book added successfully!', 'success')
        except:
            db.session.rollback()
            flash('Error: This ISBN already exists!', 'danger')
    all_orders = Order.query.order_by(Order.date_posted.desc()).all()
    return render_template('admin.html', orders=all_orders)

@app.route("/admin/delete/<int:book_id>")
@login_required
def delete_book(book_id):
    if not current_user.is_admin: return redirect(url_for('home'))
    book = Book.query.get_or_404(book_id)
    db.session.delete(book)
    db.session.commit()
    flash('Book deleted.', 'warning')
    return redirect(url_for('home'))

@app.route("/admin/update_status/<int:order_id>/<string:new_status>")
@login_required
def update_status(order_id, new_status):
    if not current_user.is_admin: return redirect(url_for('home'))
    order = Order.query.get_or_404(order_id)
    order.status = new_status
    db.session.commit()
    flash(f'Order updated to {new_status}.', 'info')
    return redirect(url_for('admin'))



if __name__ == "__main__":
    with app.app_context():
        db.create_all()

    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
