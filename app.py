from flask import Flask, render_template, request, redirect, url_for, session, flash
import json
import os

app = Flask(__name__)
app.secret_key = 'axio_secret_key_2026'

# ── Base de datos en JSON ──────────────────────────────────────────
DB_FILE = 'database.json'

def load_db():
    if not os.path.exists(DB_FILE):
        data = {
            "usuarios": [{"id": 1, "usuario": "admin", "password": "admin123", "rol": "admin"}],
            "productos": [],
            "clientes": []
        }
        save_db(data)
    with open(DB_FILE, 'r') as f:
        return json.load(f)

def save_db(data):
    with open(DB_FILE, 'w') as f:
        json.dump(data, f, indent=2)

def next_id(lista):
    return max((x['id'] for x in lista), default=0) + 1

# ── AUTENTICACIÓN ──────────────────────────────────────────────────
def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'usuario' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

@app.route('/admin/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        db = load_db()
        usuario = request.form['usuario']
        password = request.form['password']
        user = next((u for u in db['usuarios'] if u['usuario'] == usuario and u['password'] == password), None)
        if user:
            session['usuario'] = user['usuario']
            session['rol'] = user['rol']
            return redirect(url_for('dashboard'))
        flash('Usuario o contraseña incorrectos')
    return render_template('admin/login.html')

@app.route('/admin/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# ── DASHBOARD ──────────────────────────────────────────────────────
@app.route('/admin')
@login_required
def dashboard():
    db = load_db()
    stats = {
        'usuarios': len(db['usuarios']),
        'productos': len(db['productos']),
        'clientes': len(db['clientes'])
    }
    return render_template('admin/dashboard.html', stats=stats)

# ── CRUD USUARIOS ──────────────────────────────────────────────────
@app.route('/admin/usuarios')
@login_required
def usuarios():
    db = load_db()
    return render_template('admin/usuarios.html', usuarios=db['usuarios'])

@app.route('/admin/usuarios/nuevo', methods=['GET', 'POST'])
@login_required
def usuario_nuevo():
    if request.method == 'POST':
        db = load_db()
        nuevo = {
            'id': next_id(db['usuarios']),
            'usuario': request.form['usuario'],
            'password': request.form['password'],
            'rol': request.form['rol']
        }
        db['usuarios'].append(nuevo)
        save_db(db)
        flash('Usuario creado correctamente')
        return redirect(url_for('usuarios'))
    return render_template('admin/usuario_form.html', accion='Nuevo', item=None)

@app.route('/admin/usuarios/editar/<int:uid>', methods=['GET', 'POST'])
@login_required
def usuario_editar(uid):
    db = load_db()
    user = next((u for u in db['usuarios'] if u['id'] == uid), None)
    if not user:
        return redirect(url_for('usuarios'))
    if request.method == 'POST':
        user['usuario'] = request.form['usuario']
        user['password'] = request.form['password']
        user['rol'] = request.form['rol']
        save_db(db)
        flash('Usuario actualizado')
        return redirect(url_for('usuarios'))
    return render_template('admin/usuario_form.html', accion='Editar', item=user)

@app.route('/admin/usuarios/eliminar/<int:uid>')
@login_required
def usuario_eliminar(uid):
    db = load_db()
    db['usuarios'] = [u for u in db['usuarios'] if u['id'] != uid]
    save_db(db)
    flash('Usuario eliminado')
    return redirect(url_for('usuarios'))

# ── CRUD PRODUCTOS ─────────────────────────────────────────────────
@app.route('/admin/productos')
@login_required
def admin_productos():
    db = load_db()
    return render_template('admin/productos.html', productos=db['productos'])

@app.route('/admin/productos/nuevo', methods=['GET', 'POST'])
@login_required
def producto_nuevo():
    if request.method == 'POST':
        db = load_db()
        nuevo = {
            'id': next_id(db['productos']),
            'nombre': request.form['nombre'],
            'descripcion': request.form['descripcion'],
            'precio': request.form['precio'],
            'estado': request.form['estado']
        }
        db['productos'].append(nuevo)
        save_db(db)
        flash('Producto creado correctamente')
        return redirect(url_for('admin_productos'))
    return render_template('admin/producto_form.html', accion='Nuevo', item=None)

@app.route('/admin/productos/editar/<int:pid>', methods=['GET', 'POST'])
@login_required
def producto_editar(pid):
    db = load_db()
    prod = next((p for p in db['productos'] if p['id'] == pid), None)
    if not prod:
        return redirect(url_for('admin_productos'))
    if request.method == 'POST':
        prod['nombre'] = request.form['nombre']
        prod['descripcion'] = request.form['descripcion']
        prod['precio'] = request.form['precio']
        prod['estado'] = request.form['estado']
        save_db(db)
        flash('Producto actualizado')
        return redirect(url_for('admin_productos'))
    return render_template('admin/producto_form.html', accion='Editar', item=prod)

@app.route('/admin/productos/eliminar/<int:pid>')
@login_required
def producto_eliminar(pid):
    db = load_db()
    db['productos'] = [p for p in db['productos'] if p['id'] != pid]
    save_db(db)
    flash('Producto eliminado')
    return redirect(url_for('admin_productos'))

# ── CRUD CLIENTES ──────────────────────────────────────────────────
@app.route('/admin/clientes')
@login_required
def clientes():
    db = load_db()
    return render_template('admin/clientes.html', clientes=db['clientes'])

@app.route('/admin/clientes/nuevo', methods=['GET', 'POST'])
@login_required
def cliente_nuevo():
    if request.method == 'POST':
        db = load_db()
        nuevo = {
            'id': next_id(db['clientes']),
            'nombre': request.form['nombre'],
            'email': request.form['email'],
            'telefono': request.form['telefono']
        }
        db['clientes'].append(nuevo)
        save_db(db)
        flash('Cliente creado correctamente')
        return redirect(url_for('clientes'))
    return render_template('admin/cliente_form.html', accion='Nuevo', item=None)

@app.route('/admin/clientes/editar/<int:cid>', methods=['GET', 'POST'])
@login_required
def cliente_editar(cid):
    db = load_db()
    cliente = next((c for c in db['clientes'] if c['id'] == cid), None)
    if not cliente:
        return redirect(url_for('clientes'))
    if request.method == 'POST':
        cliente['nombre'] = request.form['nombre']
        cliente['email'] = request.form['email']
        cliente['telefono'] = request.form['telefono']
        save_db(db)
        flash('Cliente actualizado')
        return redirect(url_for('clientes'))
    return render_template('admin/cliente_form.html', accion='Editar', item=cliente)

@app.route('/admin/clientes/eliminar/<int:cid>')
@login_required
def cliente_eliminar(cid):
    db = load_db()
    db['clientes'] = [c for c in db['clientes'] if c['id'] != cid]
    save_db(db)
    flash('Cliente eliminado')
    return redirect(url_for('clientes'))

# ── WEB PÚBLICA ────────────────────────────────────────────────────
@app.route('/')
def home():
    db = load_db()
    # Solo mostrar productos que estén "Activo"
    productos_activos = [p for p in db['productos'] if p.get('estado') == 'Activo']
    return render_template('index.html', productos=productos_activos)

if __name__ == '__main__':
    app.run(debug=True)