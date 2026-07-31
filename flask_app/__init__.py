from flask import Flask

app = Flask(__name__)
app.secret_key = "clave_super_secreta_cambiala_luego"