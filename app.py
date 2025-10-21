from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# Ajusta pass/puerto si aplica (usa 127.0.0.1 para evitar problemas)
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:alexis@127.0.0.1:3306/juegos'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Importa rutas después de crear db si las separas; aquí lo haré inline para simplicidad
class Juego(db.Model):
    __tablename__ = 'juegos'
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(255), nullable=False)
    descripcion = db.Column(db.String(255), nullable=False)
    precio = db.Column(db.Numeric(9, 2), nullable=False)

@app.route("/")
@app.route("/juegos")
def listar():
    juegos = Juego.query.order_by(Juego.id.desc()).all()
    return render_template("juegos.html", juegos=juegos)

@app.route("/agregar_juego")
def form_agregar():
    return render_template("agregar_juego.html")

@app.route("/guardar_juego", methods=["POST"])
def guardar():
    j = Juego(
        nombre=request.form["nombre"],
        descripcion=request.form["descripcion"],
        precio=request.form["precio"]
    )
    db.session.add(j)
    db.session.commit()
    return redirect(url_for("listar"))

@app.route("/formulario_editar_juego/<int:id>")
def form_editar(id):
    juego = Juego.query.get_or_404(id)
    return render_template("editar_juego.html", juego=juego)

@app.route("/actualizar_juego", methods=["POST"])
def actualizar():
    juego = Juego.query.get_or_404(request.form["id"])
    juego.nombre = request.form["nombre"]
    juego.descripcion = request.form["descripcion"]
    juego.precio = request.form["precio"]
    db.session.commit()
    return redirect(url_for("listar"))

@app.route("/eliminar_juego", methods=["POST"])
def eliminar():
    juego = Juego.query.get_or_404(request.form["id"])
    db.session.delete(juego)
    db.session.commit()
    return redirect(url_for("listar"))

if __name__ == "__main__":
    app.run(debug=True, port=8000)
