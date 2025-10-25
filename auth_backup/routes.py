from flask import render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required
from app import db, User
from . import auth

@auth.route("/login", methods=["GET", "POST"])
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

@auth.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Sesión cerrada.")
    return redirect(url_for("auth.login"))

@auth.route("/register", methods=["GET", "POST"])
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
        u = User(username=username)
        u.password = pwd  # setter genera el hash
        db.session.add(u)
        db.session.commit()
        flash("Usuario creado, ahora inicia sesión.")
        return redirect(url_for("auth.login"))
    return render_template("register.html")