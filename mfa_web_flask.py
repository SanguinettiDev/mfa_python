from flask import Flask, render_template, request, session, redirect, url_for
import pyotp
import qrcode
import json
import os
from io import BytesIO
import base64

app = Flask(__name__)
app.secret_key = 'sua_chave_secreta_aqui'

USERS_DB_FILE = "users_mfa_web.json"

def load_users():
    try:
        with open(USERS_DB_FILE, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

def save_users(users):
    with open(USERS_DB_FILE, 'w') as f:
        json.dump(users, f, indent=4)

def generate_qr_code(secret, usuario, emissor):
    """Gera um QR Code em formato base64 para exibição na web."""
    uri = pyotp.totp.TOTP(secret).provisioning_uri(name=usuario, issuer_name=emissor)
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(uri)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Converte a imagem para base64
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    img_base64 = base64.b64encode(buffer.getvalue()).decode()
    return img_base64

@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        usuario = request.form.get('usuario')
        senha = request.form.get('senha')
        
        users = load_users()
        
        if usuario in users and users[usuario].get('senha') == senha:
            session['usuario'] = usuario
            return redirect(url_for('mfa_verify'))
        else:
            return render_template('login.html', erro="Usuário ou senha incorretos.")
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        usuario = request.form.get('usuario')
        senha = request.form.get('senha')
        
        users = load_users()
        
        if usuario in users:
            return render_template('register.html', erro="Usuário já existe.")
        
        secret = pyotp.random_base32()
        users[usuario] = {"senha": senha, "secret": secret}
        save_users(users)
        
        qr_code = generate_qr_code(secret, usuario, "PraticaMFA-Web")
        
        return render_template('register_success.html', usuario=usuario, qr_code=qr_code, secret=secret)
    
    return render_template('register.html')

@app.route('/mfa_verify', methods=['GET', 'POST'])
def mfa_verify():
    if 'usuario' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        codigo = request.form.get('codigo')
        users = load_users()
        usuario = session['usuario']
        
        if usuario in users:
            secret = users[usuario]['secret']
            totp = pyotp.TOTP(secret)
            
            if totp.verify(codigo):
                session['autenticado'] = True
                return redirect(url_for('dashboard'))
            else:
                return render_template('mfa_verify.html', erro="Código TOTP incorreto.")
    
    return render_template('mfa_verify.html')

@app.route('/dashboard')
def dashboard():
    if 'autenticado' not in session or not session['autenticado']:
        return redirect(url_for('login'))
    
    usuario = session.get('usuario')
    return render_template('dashboard.html', usuario=usuario)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)