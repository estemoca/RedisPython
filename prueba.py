from flask import Flask, render_template_string, request, redirect
import redis
import uuid

app = Flask(__name__)

# Conexión a Redis (ajusta 'localhost' si tu Docker usa otra IP)
db = redis.Redis(host='localhost', port=6379, decode_responses=True)

# Plantilla HTML simple en una cadena (para no crear archivos extra)
HTML_FORM = '''
<!DOCTYPE html>
<html>
<head><title>Taller Redis + Python</title></head>
<body>
    <h2>Registro de Usuario en Redis</h2>
    <form method="POST" action="/registrar">
        <input type="text" name="nombre" placeholder="Tu Nombre" required>
        <input type="email" name="email" placeholder="Tu Email" required>
        <button type="submit">Guardar en Redis</button>
    </form>
    <hr>
    <h3>Usuarios en la Base de Datos:</h3>
    <ul>
        {% for user in usuarios %}
            <li><strong>{{ user.nombre }}</strong> - {{ user.email }} (ID: {{ user.id }})</li>
        {% endfor %}
    </ul>
</body>
</html>
'''

@app.route('/')
def index():
    # Recuperamos todos los usuarios guardados para mostrarlos
    keys = db.keys('usuario:*')
    usuarios = []
    for key in keys:
        data = db.hgetall(key)
        data['id'] = key.split(':')[1]
        usuarios.append(data)
    return render_template_string(HTML_FORM, usuarios=usuarios)

@app.route('/registrar', methods=['POST'])
def registrar():
    nombre = request.form.get('nombre')
    email = request.form.get('email')
    
    # Generamos un ID único para el usuario
    user_id = str(uuid.uuid4())[:8]
    
    # Guardamos en Redis como un HASH
    # Estructura de la llave: usuario:123ab45
    db.hset(f"usuario:{user_id}", mapping={
        "nombre": nombre,
        "email": email
    })
    
    return redirect('/')

app.run(debug=True)