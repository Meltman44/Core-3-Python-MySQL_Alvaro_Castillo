from flask_app.config.mysqlconnection import connectToMySQL
from flask import flash
from datetime import datetime
import re

email_regex = re.compile(r'^[a-zA-Z0-9.+_-]+@[a-zA-Z0-9._-]+\.[a-zA-Z]+$')

class Usuario:
    def __init__(self, data):
        self.id = data['id']
        self.nombre = data['nombre']
        self.apellido = data['apellido']
        self.email = data['email']
        self.password = data['password']
        self.created_at = data['created_at']
        self.updated_at = data['updated_at']

    @classmethod
    def crear_usuario(cls, data):
        query = """
            INSERT INTO usuarios (nombre, apellido, email, password, fecha_nacimiento, genero, tipo_cuenta, created_at, updated_at)
            VALUES (%(nombre)s, %(apellido)s, %(email)s, %(password)s, %(fecha_nacimiento)s, %(genero)s, %(tipo_cuenta)s, NOW(), NOW());
        """
        return connectToMySQL('esquema_registro_sesion').query_db(query, data)

    @classmethod
    def obtener_por_email(cls, email):
        query = "SELECT * FROM usuarios WHERE email = %(email)s;"
        resultado = connectToMySQL('esquema_registro_sesion').query_db(query, {'email': email})
        if resultado:
            return cls(resultado[0])
        return None

    @classmethod
    def obtener_por_id(cls, id):
        query = "SELECT * FROM usuarios WHERE id = %(id)s;"
        resultado = connectToMySQL('esquema_registro_sesion').query_db(query, {'id': id})
        if resultado:
            return cls(resultado[0])
        return None

    @staticmethod
    def validar_usuario(usuario):
        is_valid = True

        if len(usuario['nombre']) < 2 or not usuario['nombre'].isalpha():
            flash("El nombre debe tener al menos 2 caracteres y solo letras", "registro")
            is_valid = False

        if len(usuario['apellido']) < 2 or not usuario['apellido'].isalpha():
            flash("El apellido debe tener al menos 2 caracteres y solo letras", "registro")
            is_valid = False

        if not email_regex.match(usuario['email']):
            flash("Correo electrónico inválido", "registro")
            is_valid = False
        elif Usuario.obtener_por_email(usuario['email']):
            flash("Este correo ya está registrado", "registro")
            is_valid = False

        if len(usuario['password']) < 8:
            flash("La contraseña debe tener al menos 8 caracteres", "registro")
            is_valid = False

        if not re.search(r'[A-Z]', usuario['password']):
            flash("La contraseña debe tener al menos una mayúscula", "registro")
            is_valid = False

        if not re.search(r'[0-9]', usuario['password']):
            flash("La contraseña debe tener al menos un número", "registro")
            is_valid = False

        if usuario['password'] != usuario['confirm_password']:
            flash("Las contraseñas no coinciden", "registro")
            is_valid = False

        if not usuario.get('fecha_nacimiento'):
            flash("La fecha de nacimiento es requerida", "registro")
            is_valid = False
        else:
            nacimiento = datetime.strptime(usuario['fecha_nacimiento'], '%Y-%m-%d')
            hoy = datetime.today()
            edad = hoy.year - nacimiento.year - ((hoy.month, hoy.day) < (nacimiento.month, nacimiento.day))
            if edad < 18:
                flash("Debes ser mayor de edad para registrarte", "registro")
                is_valid = False

        if not usuario.get('genero'):
            flash("Selecciona un género", "registro")
            is_valid = False

        if not usuario.get('tipo_cuenta'):
            flash("Selecciona un tipo de cuenta", "registro")
            is_valid = False

        if not usuario.get('terminos'):
            flash("Debes aceptar los términos y condiciones", "registro")
            is_valid = False

        return is_valid