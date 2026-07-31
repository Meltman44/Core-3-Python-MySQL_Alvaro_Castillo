from flask_app import app
from flask import render_template, redirect, request, session, flash
from flask_app.models.usuario import Usuario
import bcrypt


@app.route('/')
def index():
    return render_template('index.html')

@app.route('/registro', methods=['POST'])
def registro():
    if not Usuario.validar_usuario(request.form):
        return redirect('/')

    hashed_password = bcrypt.hashpw(
        request.form['password'].encode('utf-8'), 
        bcrypt.gensalt()
    ).decode('utf-8')
    
    data = {
        'nombre': request.form['nombre'],
        'apellido': request.form['apellido'],
        'email': request.form['email'],
        'password': hashed_password,
        'fecha_nacimiento': request.form['fecha_nacimiento'],
        'genero': request.form['genero'],
        'tipo_cuenta': request.form['tipo_cuenta']
    }
    usuario_id = Usuario.crear_usuario(data)
    session['usuario_id'] = usuario_id
    return redirect('/dashboard')

@app.route('/login', methods=['POST'])
def login():
    usuario = Usuario.obtener_por_email(request.form['email'])
    if not usuario:
        flash("Correo electrónico o contraseña incorrectos", "login")
        return redirect('/')
    
    if not bcrypt.checkpw(request.form['password'].encode('utf-8'), usuario.password.encode('utf-8')):
        flash("Correo electrónico o contraseña incorrectos", "login")
        return redirect('/')
    
    session['usuario_id'] = usuario.id
    return redirect('/dashboard')

@app.route('/dashboard')
def dashboard():
    if 'usuario_id' not in session:
        return redirect('/')
    usuario = Usuario.obtener_por_id(session['usuario_id'])
    return render_template('dashboard.html', usuario=usuario)

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')