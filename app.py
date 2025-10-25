from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import (
    LoginManager,
    UserMixin,
    login_user,
    logout_user,
    login_required,
    current_user,
)
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "cambia_esta_clave_super_secreta"

# Ajusta tu conexión aquí (puerto y password)
app.config["SQLALCHEMY_DATABASE_URI"] = "mysql+pymysql://root:alexis@127.0.0.1:3306/juegos"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

# -----------------
# MODELOS
# -----------------

class Juego(db.Model):
    __tablename__ = "juegos"
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(255), nullable=False)
    descripcion = db.Column(db.String(255), nullable=False)
    precio = db.Column(db.Numeric(9, 2), nullable=False)

class User(db.Model, UserMixin):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(128), nullable=False)

    @property
    def password(self):
        raise AttributeError("password es write-only")

    @password.setter
    def password(self, pwd: str):
        self.password_hash = generate_password_hash(pwd)

    def verify_password(self, pwd: str) -> bool:
        return check_password_hash(self.password_hash, pwd)

# -----------------
# LOGIN MANAGER
# -----------------

login_manager = LoginManager(app)
login_manager.login_view = "login"   # si alguien no logueado entra a ruta protegida, lo manda a /auth/login
login_manager.session_protection = "strong"

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# opcional pero nice UX: mensaje cuando intentan entrar sin login
@login_manager.unauthorized_handler
def unauthorized():
    flash("Debes iniciar sesión para hacer eso.")
    return redirect(url_for("login"))

# -----------------
# RUTAS DE AUTENTICACIÓN
# -----------------

@app.route("/auth/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"].strip()
        pwd = request.form["password"]

        user = User.query.filter_by(username=username).first()
        if user and user.verify_password(pwd):
            login_user(user, remember=bool(request.form.get("remember")))
            flash("Has iniciado sesión.")
            return redirect(url_for("juegos"))

        flash("Usuario o contraseña incorrectos.")

    return render_template("login.html")

@app.route("/auth/logout")
@login_required
def logout():
    logout_user()
    flash("Sesión cerrada.")
    return redirect(url_for("login"))

@app.route("/auth/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"].strip()
        pwd = request.form["password"]

        if not username or not pwd:
            flash("Usuario y contraseña son obligatorios.")
            return render_template("register.html")

        if User.query.filter_by(username=username).first():
            flash("El usuario ya existe.")
            return render_template("register.html")

        nuevo = User(username=username)
        nuevo.password = pwd  # setter -> guarda hash
        db.session.add(nuevo)
        db.session.commit()

        flash("Usuario creado, ahora inicia sesión.")
        return redirect(url_for("login"))

    return render_template("register.html")

# -----------------
# RUTAS DEL CRUD DE JUEGOS
# -----------------

@app.route("/")
@app.route("/juegos")
def juegos():
    lista = Juego.query.order_by(Juego.id.desc()).all()
    return render_template("juegos.html", juegos=lista)

@app.route("/agregar_juego")
@login_required
def form_agregar():
    return render_template("agregar_juego.html")

@app.route("/guardar_juego", methods=["POST"])
@login_required
def guardar():
    nuevo = Juego(
        nombre=request.form["nombre"],
        descripcion=request.form["descripcion"],
        precio=request.form["precio"],
    )
    db.session.add(nuevo)
    db.session.commit()
    flash("Juego creado correctamente.")
    return redirect(url_for("juegos"))

@app.route("/formulario_editar_juego/<int:id>")
@login_required
def form_editar(id):
    juego = Juego.query.get_or_404(id)
    return render_template("editar_juego.html", juego=juego)

@app.route("/actualizar_juego", methods=["POST"])
@login_required
def actualizar():
    juego = Juego.query.get_or_404(request.form["id"])
    juego.nombre = request.form["nombre"]
    juego.descripcion = request.form["descripcion"]
    juego.precio = request.form["precio"]
    db.session.commit()
    flash("Juego actualizado.")
    return redirect(url_for("juegos"))

@app.route("/eliminar_juego", methods=["POST"])
@login_required
def eliminar():
    juego = Juego.query.get_or_404(request.form["id"])
    db.session.delete(juego)
    db.session.commit()
    flash("Juego eliminado.")
    return redirect(url_for("juegos"))

# -----------------
# ARRANQUE
# -----------------

if __name__ == "__main__":
    with app.app_context():
        db.create_all()  # crea tablas users/juegos si no existen
    app.run(debug=True, port=8000)