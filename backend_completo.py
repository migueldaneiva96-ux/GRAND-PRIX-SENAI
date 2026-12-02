#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SNE safe — Backend completo (Flask + SQLAlchemy)
Expõe todas as rotas necessárias para o frontend sne-safe-cloud.html funcionar
com banco de dados centralizado, permitindo login sincronizado entre PC e celular.

Variáveis de ambiente:
  DATABASE_URL  — URL do banco (PostgreSQL no Render, SQLite local para testes)
  SECRET_KEY    — Chave secreta para sessões/JWT (padrão: 'sne-safe-dev')
"""

import os
import hashlib
import uuid
from datetime import datetime, timedelta

from flask import Flask, request, jsonify, g
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import Text, func

# ---------------------------------------------------------------------------
# Configuração da aplicação
# ---------------------------------------------------------------------------
app = Flask(__name__)
CORS(app, supports_credentials=True)

# Banco de dados: usa DATABASE_URL se existir (Render), senão SQLite local
database_url = os.environ.get('DATABASE_URL', 'sqlite:///sne_safe.db')
# Render às vezes fornece 'postgres://' em vez de 'postgresql://'
if database_url and database_url.startswith('postgres://'):
    database_url = database_url.replace('postgres://', 'postgresql://', 1)

app.config['SQLALCHEMY_DATABASE_URI'] = database_url
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'sne-safe-dev-secret')

db = SQLAlchemy(app)

# ---------------------------------------------------------------------------
# Utilitários
# ---------------------------------------------------------------------------
def hash_senha(senha):
    return hashlib.sha256(senha.encode()).hexdigest()

def agora_iso():
    return datetime.utcnow().isoformat()

def gerar_id():
    return str(uuid.uuid4())

def row_para_dict(row):
    """Converte uma instância de modelo SQLAlchemy em dicionário."""
    if row is None:
        return None
    return {c.name: getattr(row, c.name) for c in row.__table__.columns}

# ---------------------------------------------------------------------------
# Modelos do banco de dados
# ---------------------------------------------------------------------------
class Usuario(db.Model):
    __tablename__ = 'usuarios'
    id = db.Column(Text, primary_key=True, default=gerar_id)
    nome = db.Column(Text, nullable=False)
    email = db.Column(Text, unique=True, nullable=False, index=True)
    senha = db.Column(Text, nullable=False)
    tipo = db.Column(Text, default='trabalhador', index=True)
    funcao = db.Column(Text)
    obra = db.Column(Text, index=True)
    telefone = db.Column(Text)
    matricula = db.Column(Text)
    turno = db.Column(Text)
    bio = db.Column(Text)
    sangue = db.Column(Text)
    alergias = db.Column(Text)
    emerg_nome = db.Column(Text)
    emerg_tel = db.Column(Text)
    tam_bota = db.Column(Text)
    tam_luva = db.Column(Text)
    tam_unif = db.Column(Text)
    cor_perfil = db.Column(Text, default='#a855f7')
    foto = db.Column(Text)
    criado_em = db.Column(Text, default=agora_iso)
    email_verificado = db.Column(db.Integer, default=0)
    email_codigo = db.Column(Text)


class Site(db.Model):
    __tablename__ = 'sites'
    id = db.Column(Text, primary_key=True)
    nome = db.Column(Text, nullable=False, index=True)
    adesao = db.Column(db.Integer, default=0)
    alerta = db.Column(db.Integer, default=0)


class EPI(db.Model):
    __tablename__ = 'epis'
    id = db.Column(Text, primary_key=True)
    nome = db.Column(Text, nullable=False)
    categoria = db.Column(Text, nullable=False, index=True)
    emoji = db.Column(Text, default='🦺')
    uso = db.Column(Text)
    criado_em = db.Column(Text, default=agora_iso)


class EstoqueFisico(db.Model):
    __tablename__ = 'estoque_fisico'
    epi_id = db.Column(Text, db.ForeignKey('epis.id'), primary_key=True)
    quantidade = db.Column(db.Integer, default=0)
    atualizado_em = db.Column(Text, default=agora_iso)


class Log(db.Model):
    __tablename__ = 'logs'
    id = db.Column(Text, primary_key=True, default=gerar_id)
    user_id = db.Column(Text, db.ForeignKey('usuarios.id'), nullable=False, index=True)
    data = db.Column(Text, nullable=False, index=True)
    criado_em = db.Column(Text, default=agora_iso)


class LogEpi(db.Model):
    __tablename__ = 'log_epis'
    log_id = db.Column(Text, db.ForeignKey('logs.id'), primary_key=True)
    epi_id = db.Column(Text, db.ForeignKey('epis.id'), primary_key=True, index=True)


class Estoque(db.Model):
    __tablename__ = 'estoque'
    id = db.Column(Text, primary_key=True, default=gerar_id)
    user_id = db.Column(Text, db.ForeignKey('usuarios.id'), nullable=False, index=True)
    epi_id = db.Column(Text, db.ForeignKey('epis.id'), nullable=False, index=True)
    data_pegou = db.Column(Text, nullable=False, default=agora_iso)
    status = db.Column(Text, default='Em uso')
    __table_args__ = (db.UniqueConstraint('user_id', 'epi_id', name='uq_user_epi'),)


class Mensagem(db.Model):
    __tablename__ = 'mensagens'
    id = db.Column(Text, primary_key=True, default=gerar_id)
    de = db.Column(Text, db.ForeignKey('usuarios.id'), nullable=False, index=True)
    para = db.Column(Text, db.ForeignKey('usuarios.id'), nullable=False, index=True)
    texto = db.Column(Text, nullable=False)
    data = db.Column(Text, nullable=False, default=agora_iso, index=True)
    lido = db.Column(db.Integer, default=0)


class Ideia(db.Model):
    __tablename__ = 'ideias'
    id = db.Column(Text, primary_key=True, default=gerar_id)
    user_id = db.Column(Text, db.ForeignKey('usuarios.id'), nullable=False, index=True)
    titulo = db.Column(Text, nullable=False)
    descricao = db.Column(Text, nullable=False)
    categoria = db.Column(Text, nullable=False, index=True)
    obra = db.Column(Text)
    anonimo = db.Column(db.Integer, default=0)
    data = db.Column(Text, nullable=False, default=agora_iso, index=True)
    status = db.Column(Text, default='nova', index=True)


class IdeiaVoto(db.Model):
    __tablename__ = 'ideia_votos'
    ideia_id = db.Column(Text, db.ForeignKey('ideias.id'), primary_key=True, index=True)
    user_id = db.Column(Text, db.ForeignKey('usuarios.id'), primary_key=True, index=True)
    criado_em = db.Column(Text, default=agora_iso)


class Incidente(db.Model):
    __tablename__ = 'incidentes'
    id = db.Column(Text, primary_key=True, default=gerar_id)
    user_id = db.Column(Text, db.ForeignKey('usuarios.id'), nullable=False, index=True)
    tipo = db.Column(Text, nullable=False)
    descricao = db.Column(Text, nullable=False)
    gravidade = db.Column(Text, nullable=False, index=True)
    data = db.Column(Text, nullable=False, default=agora_iso, index=True)


class Solicitacao(db.Model):
    __tablename__ = 'solicitacoes'
    id = db.Column(Text, primary_key=True, default=gerar_id)
    user_id = db.Column(Text, db.ForeignKey('usuarios.id'), nullable=False, index=True)
    epi_id = db.Column(Text, db.ForeignKey('epis.id'), index=True)
    epi_nome = db.Column(Text)
    motivo = db.Column(Text, nullable=False)
    status = db.Column(Text, default='pendente', index=True)
    data = db.Column(Text, nullable=False, default=agora_iso, index=True)
    data_aprovacao = db.Column(Text)
    data_negacao = db.Column(Text)
    data_entrega = db.Column(Text)


class Verificacao(db.Model):
    __tablename__ = 'verificacoes'
    id = db.Column(Text, primary_key=True, default=gerar_id)
    user_id = db.Column(Text, db.ForeignKey('usuarios.id'), nullable=False, index=True)
    nome = db.Column(Text, nullable=False)
    obra = db.Column(Text)
    data = db.Column(Text, nullable=False, default=agora_iso, index=True)
    epis = db.Column(Text, nullable=False, default='[]')       # JSON string
    fotos = db.Column(Text, nullable=False, default='[]')      # JSON string
    obs = db.Column(Text)
    ia = db.Column(Text)                                        # JSON string
    status = db.Column(Text, default='pendente', index=True)
    revisor = db.Column(Text, db.ForeignKey('usuarios.id'))
    nota = db.Column(Text)
    revisado_em = db.Column(Text)


# ---------------------------------------------------------------------------
# Inicialização do banco
# ---------------------------------------------------------------------------
@app.before_request
def _init_db():
    db.create_all()
    _seed_se_vazio()


def _seed_se_vazio():
    """Popula dados iniciais se o banco estiver vazio (apenas primeira vez)."""
    if db.session.query(Site).first() is not None:
        return

    sites = [
        ('s1', 'Obra Central - Setor A', 87, 0),
        ('s2', 'Residencial Verde - Setor B', 62, 1),
        ('s3', 'Comercial Sul - Setor C', 91, 0),
        ('s4', 'Ponte Norte - Setor D', 48, 1),
        ('s5', 'Galpão Logístico - Setor E', 74, 0),
    ]
    for sid, nome, adesao, alerta in sites:
        db.session.add(Site(id=sid, nome=nome, adesao=adesao, alerta=alerta))

    epis = [
        ('capacete', 'Capacete de segurança', 'cabeca', '🪖', 'Protege contra impactos, objetos caindo e choques elétricos.'),
        ('oculos', 'Óculos de proteção', 'olhos', '👓', 'Protege os olhos contra partículas, poeira e respingos.'),
        ('prot-ouvido', 'Protetor auricular', 'ouvido', '🎧', 'Reduz exposição a ruídos acima de 85 dB.'),
        ('mascara', 'Máscara / Respirador', 'respiratorio', '😷', 'Protege vias respiratórias contra poeira e vapores.'),
        ('luvas', 'Luvas de proteção', 'maos', '🧤', 'Protege mãos contra cortes e produtos químicos.'),
        ('botas', 'Botas de segurança', 'pes', '🥾', 'Protege pés contra quedas e perfurações.'),
        ('cinto', 'Cinto de segurança', 'quedas', '⛓️', 'Indispensável para trabalho acima de 2 metros.'),
        ('facial', 'Protetor facial', 'olhos', '🛡️', 'Protege o rosto contra respingos e partículas.'),
    ]
    for eid, nome, cat, emoji, uso in epis:
        db.session.add(EPI(id=eid, nome=nome, categoria=cat, emoji=emoji, uso=uso))
        db.session.add(EstoqueFisico(epi_id=eid, quantidade={
            'capacete': 50, 'oculos': 60, 'prot-ouvido': 40, 'mascara': 45,
            'luvas': 70, 'botas': 35, 'cinto': 25, 'facial': 30,
        }[eid]))

    usuarios = [
        ('u1', 'João Silva', 'joao@obra.com', hash_senha('123456'), 'trabalhador', 'Pedreiro', 'Obra Central - Setor A', '(11) 99999-0001', 'MAT-001', 'Manhã'),
        ('u2', 'Maria Santos', 'maria@obra.com', hash_senha('123456'), 'trabalhador', 'Servente', 'Residencial Verde - Setor B', '(11) 99999-0002', 'MAT-002', 'Tarde'),
        ('u3', 'Carlos Oliveira', 'carlos@obra.com', hash_senha('123456'), 'almoxarife', 'Encarregado', 'Obra Central - Setor A', '(11) 99999-0003', 'MAT-003', 'Manhã'),
        ('u4', 'Ana Pereira', 'ana@obra.com', hash_senha('123456'), 'trabalhador', 'Eletricista', 'Ponte Norte - Setor D', '(11) 99999-0004', 'MAT-004', 'Noite'),
        ('u5', 'Roberto Lima', 'roberto@obra.com', hash_senha('123456'), 'almoxarife', 'Almoxarife', 'Comercial Sul - Setor C', '(11) 99999-0005', 'MAT-005', 'Integral'),
    ]
    for uid, nome, email, senha, tipo, funcao, obra, tel, mat, turno in usuarios:
        db.session.add(Usuario(
            id=uid, nome=nome, email=email, senha=senha, tipo=tipo, funcao=funcao,
            obra=obra, telefone=tel, matricula=mat, turno=turno, criado_em=agora_iso(),
        ))

    db.session.commit()


# ---------------------------------------------------------------------------
# Rotas de Autenticação e Usuários
# ---------------------------------------------------------------------------
@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({'ok': True, 'servico': 'sne-safe-backend'})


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

    if db.session.query(Usuario).filter_by(email=email).first():
        return jsonify({'erro': 'Este e-mail já está cadastrado.'}), 400

    uid = gerar_id()
    codigo = str(uuid.uuid4().int)[:6]
    u = Usuario(
        id=uid, nome=nome, email=email, senha=hash_senha(senha), tipo=tipo,
        funcao=funcao, obra=obra, telefone=telefone, foto=foto,
        criado_em=agora_iso(), email_codigo=codigo,
    )
    db.session.add(u)
    db.session.commit()
    return jsonify({'sucesso': True, 'id': uid, 'email': email, 'codigo': codigo})


@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get('email') or '').strip().lower()
    senha = data.get('senha') or ''
    if not email or not senha:
        return jsonify({'erro': 'Informe e-mail e senha.'}), 400

    u = db.session.query(Usuario).filter_by(email=email, senha=hash_senha(senha)).first()
    if not u:
        return jsonify({'erro': 'E-mail ou senha inválidos.'}), 401

    return jsonify({'sucesso': True, 'usuario': row_para_dict(u)})


@app.route('/api/user/<uid>', methods=['GET'])
def get_user(uid):
    u = db.session.query(Usuario).get(uid)
    if not u:
        return jsonify({'erro': 'Usuário não encontrado.'}), 404
    return jsonify({'sucesso': True, 'usuario': row_para_dict(u)})


@app.route('/api/user/<uid>', methods=['PUT'])
def update_user(uid):
    u = db.session.query(Usuario).get(uid)
    if not u:
        return jsonify({'erro': 'Usuário não encontrado.'}), 404

    data = request.get_json(silent=True) or {}
    campos_permitidos = [
        'nome', 'tipo', 'funcao', 'obra', 'telefone', 'matricula', 'turno', 'bio',
        'sangue', 'alergias', 'emerg_nome', 'emerg_tel', 'tam_bota', 'tam_luva',
        'tam_unif', 'cor_perfil', 'foto', 'email_verificado',
    ]
    for k in campos_permitidos:
        if k in data:
            setattr(u, k, data[k])

    db.session.commit()
    return jsonify({'sucesso': True, 'usuario': row_para_dict(u)})


@app.route('/api/users', methods=['GET'])
def list_users():
    rows = db.session.query(Usuario).all()
    return jsonify({
        'sucesso': True,
        'usuarios': [
            {k: r[k] for k in ['id', 'nome', 'email', 'telefone', 'tipo', 'funcao', 'obra', 'foto']}
            for r in map(row_para_dict, rows)
        ],
    })


# ---------------------------------------------------------------------------
# Rotas de EPIs
# ---------------------------------------------------------------------------
@app.route('/api/epis', methods=['GET'])
def list_epis():
    categoria = request.args.get('categoria')
    query = db.session.query(EPI)
    if categoria:
        query = query.filter_by(categoria=categoria)
    epis = query.all()
    return jsonify({'sucesso': True, 'epis': [row_para_dict(e) for e in epis]})


@app.route('/api/epis/<epi_id>', methods=['GET'])
def get_epi(epi_id):
    e = db.session.query(EPI).get(epi_id)
    if not e:
        return jsonify({'erro': 'EPI não encontrado.'}), 404
    return jsonify({'sucesso': True, 'epi': row_para_dict(e)})


# ---------------------------------------------------------------------------
# Rotas de Estoque Físico (almoxarifado)
# ---------------------------------------------------------------------------
@app.route('/api/estoque-fisico', methods=['GET'])
def list_estoque_fisico():
    rows = db.session.query(EstoqueFisico).all()
    return jsonify({'sucesso': True, 'estoque': {r.epi_id: r.quantidade for r in rows}})


@app.route('/api/estoque-fisico/<epi_id>', methods=['PUT'])
def atualizar_estoque_fisico(epi_id):
    data = request.get_json(silent=True) or {}
    qtd = data.get('quantidade')
    if qtd is None:
        return jsonify({'erro': 'Informe a quantidade.'}), 400

    ef = db.session.query(EstoqueFisico).get(epi_id)
    if not ef:
        ef = EstoqueFisico(epi_id=epi_id, quantidade=qtd, atualizado_em=agora_iso())
        db.session.add(ef)
    else:
        ef.quantidade = qtd
        ef.atualizado_em = agora_iso()
    db.session.commit()
    return jsonify({'sucesso': True, 'epi_id': epi_id, 'quantidade': ef.quantidade})


# ---------------------------------------------------------------------------
# Rotas de Estoque em Uso (retiradas)
# ---------------------------------------------------------------------------
@app.route('/api/estoque', methods=['GET'])
def list_estoque():
    user_id = request.args.get('user_id')
    query = db.session.query(Estoque)
    if user_id:
        query = query.filter_by(user_id=user_id)
    itens = query.all()
    return jsonify({'sucesso': True, 'estoque': [row_para_dict(i) for i in itens]})


@app.route('/api/estoque', methods=['POST'])
def entregar_estoque():
    """Almoxarife entrega um EPI para um trabalhador."""
    data = request.get_json(silent=True) or {}
    user_id = data.get('user_id')
    epi_id = data.get('epi_id')
    if not user_id or not epi_id:
        return jsonify({'erro': 'Informe user_id e epi_id.'}), 400

    ef = db.session.query(EstoqueFisico).get(epi_id)
    if not ef or ef.quantidade <= 0:
        return jsonify({'erro': 'Não há estoque suficiente deste EPI.'}), 400

    ja_tem = db.session.query(Estoque).filter_by(user_id=user_id, epi_id=epi_id).first()
    if ja_tem:
        return jsonify({'erro': 'Usuário já possui este EPI em uso.'}), 400

    ef.quantidade -= 1
    item = Estoque(user_id=user_id, epi_id=epi_id, status='Em uso')
    db.session.add(item)
    db.session.commit()
    return jsonify({'sucesso': True, 'estoque': row_para_dict(item)})


@app.route('/api/estoque/<item_id>/devolver', methods=['POST'])
def devolver_estoque(item_id):
    item = db.session.query(Estoque).get(item_id)
    if not item:
        return jsonify({'erro': 'Item não encontrado.'}), 404
    ef = db.session.query(EstoqueFisico).get(item.epi_id)
    if ef:
        ef.quantidade += 1
    item.status = 'Devolvido'
    db.session.commit()
    return jsonify({'sucesso': True})


# ---------------------------------------------------------------------------
# Rotas de Logs / Checklists
# ---------------------------------------------------------------------------
@app.route('/api/logs', methods=['GET'])
def list_logs():
    user_id = request.args.get('user_id')
    data = request.args.get('data')
    query = db.session.query(Log)
    if user_id:
        query = query.filter_by(user_id=user_id)
    if data:
        query = query.filter_by(data=data)
    logs = query.all()
    return jsonify({'sucesso': True, 'logs': [row_para_dict(l) for l in logs]})


@app.route('/api/logs', methods=['POST'])
def criar_log():
    data = request.get_json(silent=True) or {}
    user_id = data.get('user_id')
    data_log = data.get('data')
    epis = data.get('epis', [])
    if not user_id or not data_log:
        return jsonify({'erro': 'Informe user_id e data.'}), 400

    log = Log(id=gerar_id(), user_id=user_id, data=data_log)
    db.session.add(log)
    db.session.flush()
    for epi_id in epis:
        db.session.add(LogEpi(log_id=log.id, epi_id=epi_id))
    db.session.commit()
    return jsonify({'sucesso': True, 'log': row_para_dict(log)})


# ---------------------------------------------------------------------------
# Rotas de Solicitações de Retirada
# ---------------------------------------------------------------------------
@app.route('/api/solicitacoes', methods=['GET'])
def list_solicitacoes():
    user_id = request.args.get('user_id')
    status = request.args.get('status')
    query = db.session.query(Solicitacao)
    if user_id:
        query = query.filter_by(user_id=user_id)
    if status:
        query = query.filter_by(status=status)
    sol = query.order_by(Solicitacao.data.desc()).all()
    return jsonify({'sucesso': True, 'solicitacoes': [row_para_dict(s) for s in sol]})


@app.route('/api/solicitacoes', methods=['POST'])
def criar_solicitacao():
    data = request.get_json(silent=True) or {}
    user_id = data.get('user_id')
    epi_id = data.get('epi_id')
    epi_nome = data.get('epi_nome') or ''
    motivo = data.get('motivo') or ''
    if not user_id or not motivo:
        return jsonify({'erro': 'Informe user_id e motivo.'}), 400

    s = Solicitacao(
        id=gerar_id(), user_id=user_id, epi_id=epi_id, epi_nome=epi_nome,
        motivo=motivo, status='pendente', data=agora_iso(),
    )
    db.session.add(s)
    db.session.commit()
    return jsonify({'sucesso': True, 'solicitacao': row_para_dict(s)})


@app.route('/api/solicitacoes/<sid>', methods=['PUT'])
def atualizar_solicitacao(sid):
    s = db.session.query(Solicitacao).get(sid)
    if not s:
        return jsonify({'erro': 'Solicitação não encontrada.'}), 404

    data = request.get_json(silent=True) or {}
    novo_status = data.get('status')
    if novo_status in ('aprovado', 'negado', 'entregue'):
        s.status = novo_status
        agora = agora_iso()
        if novo_status == 'aprovado':
            s.data_aprovacao = agora
        elif novo_status == 'negado':
            s.data_negacao = agora
        elif novo_status == 'entregue':
            s.data_entrega = agora
            # baixa no estoque físico
            if s.epi_id:
                ef = db.session.query(EstoqueFisico).get(s.epi_id)
                if ef and ef.quantidade > 0:
                    ef.quantidade -= 1
                    # registra entrega no estoque em uso
                    ja_tem = db.session.query(Estoque).filter_by(user_id=s.user_id, epi_id=s.epi_id).first()
                    if not ja_tem:
                        db.session.add(Estoque(user_id=s.user_id, epi_id=s.epi_id, status='Em uso'))

    db.session.commit()
    return jsonify({'sucesso': True, 'solicitacao': row_para_dict(s)})


# ---------------------------------------------------------------------------
# Rotas de Verificações (fotos + IA)
# ---------------------------------------------------------------------------
@app.route('/api/verificacoes', methods=['GET'])
def list_verificacoes():
    user_id = request.args.get('user_id')
    status = request.args.get('status')
    query = db.session.query(Verificacao)
    if user_id:
        query = query.filter_by(user_id=user_id)
    if status:
        query = query.filter_by(status=status)
    v = query.order_by(Verificacao.data.desc()).all()
    return jsonify({'sucesso': True, 'verificacoes': [row_para_dict(x) for x in v]})


@app.route('/api/verificacoes', methods=['POST'])
def criar_verificacao():
    data = request.get_json(silent=True) or {}
    user_id = data.get('user_id')
    nome = data.get('nome') or ''
    obra = data.get('obra') or ''
    epis = data.get('epis', [])
    fotos = data.get('fotos', [])
    obs = data.get('obs') or ''
    ia = data.get('ia')
    if not user_id or not nome:
        return jsonify({'erro': 'Informe user_id e nome.'}), 400

    import json
    v = Verificacao(
        id=gerar_id(), user_id=user_id, nome=nome, obra=obra,
        epis=json.dumps(epis, ensure_ascii=False),
        fotos=json.dumps(fotos, ensure_ascii=False),
        obs=obs, ia=json.dumps(ia, ensure_ascii=False) if ia else None,
        status='pendente', data=agora_iso(),
    )
    db.session.add(v)
    db.session.commit()
    return jsonify({'sucesso': True, 'verificacao': row_para_dict(v)})


@app.route('/api/verificacoes/<vid>', methods=['PUT'])
def revisar_verificacao(vid):
    v = db.session.query(Verificacao).get(vid)
    if not v:
        return jsonify({'erro': 'Verificação não encontrada.'}), 404

    data = request.get_json(silent=True) or {}
    novo_status = data.get('status')
    if novo_status in ('aprovada', 'reprovada'):
        v.status = novo_status
        v.revisor = data.get('revisor')
        v.nota = data.get('nota')
        v.revisado_em = agora_iso()
    db.session.commit()
    return jsonify({'sucesso': True, 'verificacao': row_para_dict(v)})


# ---------------------------------------------------------------------------
# Rotas de Mensagens (Chat)
# ---------------------------------------------------------------------------
@app.route('/api/mensagens', methods=['GET'])
def list_mensagens():
    de = request.args.get('de')
    para = request.args.get('para')
    query = db.session.query(Mensagem)
    if de and para:
        query = query.filter(
            ((Mensagem.de == de) & (Mensagem.para == para)) |
            ((Mensagem.de == para) & (Mensagem.para == de))
        )
    elif de:
        query = query.filter_by(de=de)
    elif para:
        query = query.filter_by(para=para)
    msgs = query.order_by(Mensagem.data.asc()).all()
    return jsonify({'sucesso': True, 'mensagens': [row_para_dict(m) for m in msgs]})


@app.route('/api/mensagens', methods=['POST'])
def enviar_mensagem():
    data = request.get_json(silent=True) or {}
    de = data.get('de')
    para = data.get('para')
    texto = data.get('texto') or ''
    if not de or not para or not texto:
        return jsonify({'erro': 'Informe de, para e texto.'}), 400

    m = Mensagem(id=gerar_id(), de=de, para=para, texto=texto, data=agora_iso())
    db.session.add(m)
    db.session.commit()
    return jsonify({'sucesso': True, 'mensagem': row_para_dict(m)})


# ---------------------------------------------------------------------------
# Rotas de Ideias
# ---------------------------------------------------------------------------
@app.route('/api/ideias', methods=['GET'])
def list_ideias():
    categoria = request.args.get('categoria')
    ordem = request.args.get('ordem', 'votos')
    query = db.session.query(Ideia)
    if categoria:
        query = query.filter_by(categoria=categoria)
    ideias = query.all()
    resultado = [row_para_dict(i) for i in ideias]

    if ordem == 'votos':
        resultado.sort(key=lambda x: (-len(x.get('votos', [])), x.get('data', '')))
    else:
        resultado.sort(key=lambda x: x.get('data', ''), reverse=True)

    return jsonify({'sucesso': True, 'ideias': resultado})


@app.route('/api/ideias', methods=['POST'])
def criar_ideia():
    data = request.get_json(silent=True) or {}
    user_id = data.get('user_id')
    titulo = data.get('titulo') or ''
    descricao = data.get('descricao') or ''
    categoria = data.get('categoria') or 'Outro'
    obra = data.get('obra') or ''
    anonimo = data.get('anonimo', False)
    if not user_id or not titulo or not descricao:
        return jsonify({'erro': 'Informe user_id, título e descrição.'}), 400

    i = Ideia(
        id=gerar_id(), user_id=user_id, titulo=titulo, descricao=descricao,
        categoria=categoria, obra=obra, anonimo=1 if anonimo else 0,
        status='nova', data=agora_iso(),
    )
    db.session.add(i)
    db.session.flush()
    # o autor vota na própria ideia
    db.session.add(IdeiaVoto(ideia_id=i.id, user_id=user_id))
    db.session.commit()
    return jsonify({'sucesso': True, 'ideia': row_para_dict(i)})


@app.route('/api/ideias/<iid>/votar', methods=['POST'])
def votar_ideia(iid):
    data = request.get_json(silent=True) or {}
    user_id = data.get('user_id')
    if not user_id:
        return jsonify({'erro': 'Informe user_id.'}), 400

    i = db.session.query(Ideia).get(iid)
    if not i:
        return jsonify({'erro': 'Ideia não encontrada.'}), 404

    voto = db.session.query(IdeiaVoto).filter_by(ideia_id=iid, user_id=user_id).first()
    if voto:
        db.session.delete(voto)
        apoiou = False
    else:
        db.session.add(IdeiaVoto(ideia_id=iid, user_id=user_id))
        apoiou = True
    db.session.commit()

    total_votos = db.session.query(IdeiaVoto).filter_by(ideia_id=iid).count()
    return jsonify({'sucesso': True, 'apoiou': apoiou, 'total_votos': total_votos})


@app.route('/api/ideias/<iid>/status', methods=['PUT'])
def mudar_status_ideia(iid):
    i = db.session.query(Ideia).get(iid)
    if not i:
        return jsonify({'erro': 'Ideia não encontrada.'}), 404
    data = request.get_json(silent=True) or {}
    status = data.get('status')
    if status not in ('nova', 'analise', 'aprovada', 'implementada'):
        return jsonify({'erro': 'Status inválido.'}), 400
    i.status = status
    db.session.commit()
    return jsonify({'sucesso': True, 'ideia': row_para_dict(i)})


@app.route('/api/ideias/<iid>', methods=['DELETE'])
def excluir_ideia(iid):
    i = db.session.query(Ideia).get(iid)
    if not i:
        return jsonify({'erro': 'Ideia não encontrada.'}), 404
    db.session.delete(i)
    db.session.commit()
    return jsonify({'sucesso': True})


# ---------------------------------------------------------------------------
# Rotas de Incidentes
# ---------------------------------------------------------------------------
@app.route('/api/incidentes', methods=['GET'])
def list_incidentes():
    user_id = request.args.get('user_id')
    query = db.session.query(Incidente)
    if user_id:
        query = query.filter_by(user_id=user_id)
    incs = query.order_by(Incidente.data.desc()).all()
    return jsonify({'sucesso': True, 'incidentes': [row_para_dict(x) for x in incs]})


@app.route('/api/incidentes', methods=['POST'])
def criar_incidente():
    data = request.get_json(silent=True) or {}
    user_id = data.get('user_id')
    tipo = data.get('tipo') or ''
    descricao = data.get('descricao') or ''
    gravidade = data.get('gravidade') or 'Baixa'
    if not user_id or not tipo or not descricao:
        return jsonify({'erro': 'Informe user_id, tipo e descrição.'}), 400

    inc = Incidente(
        id=gerar_id(), user_id=user_id, tipo=tipo, descricao=descricao,
        gravidade=gravidade, data=agora_iso(),
    )
    db.session.add(inc)
    db.session.commit()
    return jsonify({'sucesso': True, 'incidente': row_para_dict(inc)})


# ---------------------------------------------------------------------------
# Rotas de Sites
# ---------------------------------------------------------------------------
@app.route('/api/sites', methods=['GET'])
def list_sites():
    sites = db.session.query(Site).all()
    return jsonify({'sucesso': True, 'sites': [row_para_dict(s) for s in sites]})


# ---------------------------------------------------------------------------
# Execução
# ---------------------------------------------------------------------------
if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_DEBUG', '1') == '1'
    app.run(host='0.0.0.0', port=port, debug=debug)
