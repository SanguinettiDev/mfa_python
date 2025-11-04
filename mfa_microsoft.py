import pyotp
import qrcode
import time
import json

USERS_DB_FILE = "users_mfa.json"

def load_users():
    try:
        with open(USERS_DB_FILE, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

def save_users(users):
    with open(USERS_DB_FILE, 'w') as f:
        json.dump(users, f, indent=4)

users = load_users()

# 1. Define o usuário e emissor
usuario = "aluno@teste.com"
emissor = "PraticaMFA-Microsoft"

# 2. Gera uma chave secreta aleatória (para o usuário) ou carrega existente
if usuario not in users:
    secret = pyotp.random_base32()
    users[usuario] = {"secret": secret}
    save_users(users)
    print(f"🔑 Nova chave secreta gerada e salva para {usuario}: {secret}")
else:
    secret = users[usuario]["secret"]
    print(f"🔑 Chave secreta existente carregada para {usuario}: {secret}")

print("🔑 Chave secreta do usuário:", secret)

# 3. Cria o link de configuração (URI) compatível com Microsoft Authenticator
uri = pyotp.totp.TOTP(secret).provisioning_uri(name=usuario,
issuer_name=emissor)

# 4. Gera o QR Code para ser escaneado no app Microsoft Authenticator
qrcode.make(uri).save("qrcode_microsoft.png")
print("📱 QR Code gerado com sucesso! Escaneie 'qrcode_microsoft.png' no Microsoft Authenticator.")
print("Lembre-se de que o QR Code muda a cada execução do script se a chave for nova. Remova contas antigas do Authenticator se tiver problemas.")

# 5. Simulação de login com senha + código
senha_correta = "senha123"
senha = input("🔒 Digite sua senha: ")
if senha == senha_correta:
    codigo = input("📲 Digite o código do Microsoft Authenticator: ")
    totp = pyotp.TOTP(secret)
    if totp.verify(codigo):
        remaining_time = totp.interval - (time.time() % totp.interval)
        print(f"⏳ Tempo restante para o código expirar: {int(remaining_time)} segundos.")
        print("✅ Acesso permitido! MFA com Microsoft Authenticator bem-sucedido.")
    else:
        print("❌ Código incorreto. Acesso negado.")
else:
    print("❌ Senha incorreta. Tente novamente.")