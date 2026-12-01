from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3, hashlib, uuid, os, random
from datetime import datetime

app = Flask(__name__)
CORS(app)

DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'usuarios.db')

def get_conn():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_conn()
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS usuarios (
        id TEXT PRIMARY KEY,
        nome TEXT,
        email TEXT UNIQUE,
        senha TEXT,
        tipo TEXT DEFAULT 'trabalhador',
        funcao TEXT,
        obra TEXT,
        telefone TEXT,
        matricula TEXT,
        turno TEXT,
        bio TEXT,
        sangue TEXT,
        alergias TEXT,
        emergNome TEXT,
        emergTel TEXT,
        tamBota TEXT,
        tamLuva TEXT,
        tamUnif TEXT,
        corPerfil TEXT DEFAULT '#a855f7',
        foto TEXT,
        criadoEm TEXT,
        emailVerificado INTEGER DEFAULT 0,
        emailCodigo TEXT
    )''')
    conn.commit()
    conn.close()

def hash_senha(s):
    return hashlib.sha256(s.encode()).hexdigest()

def row_to_dict(row):
    if not row:
        return None
    return {k: row[k] for k in row.keys()}

@app.before_request
def _criar_tabela():
    init_db()

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({'ok': True})

@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json(silent=True) or {}
    email = (data.get('email') or '').strip().lower()
    senha = data.get('senha') or ''
    nome = (data.get('nome') or '').strip()
    tipo = data.get('tipo') or 'trabalhador'
    funcao = data.get('funcao') or ''
    obra = data.get('obra') or ''
    telefone = data.get('telefone') or ''
    foto = data.get('foto') or ''

    if not email or not senha or not nome:
        return jsonify({'erro': 'Preencha nome, e-mail e senha.'}), 400

    conn = get_conn()
    c = conn.cursor()
    if c.execute('SELECT id FROM usuarios WHERE email=?', (email,)).fetchone():
        conn.close()
        return jsonify({'erro': 'Este e-mail já está cadastrado.'}), 400

    uid = str(uuid.uuid4())
    codigo = str(random.randint(100000, 999999))
    c.execute('''INSERT INTO usuarios
        (id, nome, email, senha, tipo, funcao, obra, telefone, foto, criadoEm, emailVerificado, emailCodigo)
        VALUES (?,?,?,?,?,?,?,?,?,?,0,?)''',
        (uid, nome, email, hash_senha(senha), tipo, funcao, obra, telefone, foto,
         datetime.now().isoformat(), codigo))
    conn.commit()
    conn.close()
    return jsonify({'sucesso': True, 'id': uid, 'email': email, 'codigo': codigo})

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get('email') or '').strip().lower()
    senha = data.get('senha') or ''
    if not email or not senha:
        return jsonify({'erro': 'Informe e-mail e senha.'}), 400

    conn = get_conn()
    c = conn.cursor()
    row = c.execute('SELECT * FROM usuarios WHERE email=? AND senha=?',
                    (email, hash_senha(senha))).fetchone()
    conn.close()
    if not row:
        return jsonify({'erro': 'E-mail ou senha inválidos.'}), 401

    return jsonify({'sucesso': True, 'usuario': row_to_dict(row)})

@app.route('/api/user/<uid>', methods=['GET'])
def get_user(uid):
    conn = get_conn()
    c = conn.cursor()
    row = c.execute('SELECT * FROM usuarios WHERE id=?', (uid,)).fetchone()
    conn.close()
    if not row:
        return jsonify({'erro': 'Usuário não encontrado.'}), 404
    return jsonify({'sucesso': True, 'usuario': row_to_dict(row)})

@app.route('/api/user/<uid>', methods=['PUT'])
def update_user(uid):
    data = request.get_json(silent=True) or {}
    campos_permitidos = [
        'nome','tipo','funcao','obra','telefone','matricula','turno','bio',
        'sangue','alergias','emergNome','emergTel','tamBota','tamLuva','tamUnif',
        'corPerfil','foto','emailVerificado'
    ]
    atualizacoes = {k: v for k, v in data.items() if k in campos_permitidos}
    if not atualizacoes:
        return jsonify({'erro': 'Nenhum campo para atualizar.'}), 400

    conn = get_conn()
    c = conn.cursor()
    if not c.execute('SELECT id FROM usuarios WHERE id=?', (uid,)).fetchone():
        conn.close()
        return jsonify({'erro': 'Usuário não encontrado.'}), 404

    sets = ', '.join(f'{k}=?' for k in atualizacoes)
    valores = list(atualizacoes.values()) + [uid]
    c.execute(f'UPDATE usuarios SET {sets} WHERE id=?', valores)
    conn.commit()
    row = c.execute('SELECT * FROM usuarios WHERE id=?', (uid,)).fetchone()
    conn.close()
    return jsonify({'sucesso': True, 'usuario': row_to_dict(row)})

@app.route('/api/users', methods=['GET'])
def list_users():
    """Lista todos os usuarios (para o chat encontrar contatos por email/nome/celular)."""
    conn = get_conn()
    c = conn.cursor()
    rows = c.execute('SELECT id, nome, email, telefone, tipo, funcao, obra, foto FROM usuarios').fetchall()
    conn.close()
    return jsonify({'sucesso': True, 'usuarios': [row_to_dict(r) for r in rows]})

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)), debug=True)
