import pytest
from app import app
from models import db
import os

@pytest.fixture
def client():
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///test_agenda.db'
    app.config['TESTING'] = True
    
    with app.app_context():
        db.create_all()
    
    with app.test_client() as client:
        yield client
    
    with app.app_context():
        db.drop_all()
    
    if os.path.exists('test_agenda.db'):
        os.remove('test_agenda.db')

def test_pagina_login_carrega(client):
    resposta = client.get('/login')
    assert resposta.status_code == 200

def test_cadastro_cria_usuario(client):
    resposta = client.post('/cadastrar', data={
        'login': 'usuario_teste',
        'senha': 'senha123'
    }, follow_redirects=True)
    
    assert resposta.status_code == 200
    assert 'sucesso' in resposta.text

def test_login_senha_errada(client):
    client.post('/cadastrar', data={
        'login': 'usuario_login_teste',
        'senha': 'senha_correta'
    })
    
    resposta = client.post('/entrar', data={
        'login': 'usuario_login_teste',
        'senha': 'senha_errada'
    }, follow_redirects=True)
    
    assert 'inválidos' in resposta.text

def test_cadastro_login_duplicado(client):
    client.post('/cadastrar', data={
        'login': 'usuario_duplicado',
        'senha': 'senha123'
    })
    
    resposta = client.post('/cadastrar', data={
        'login': 'usuario_duplicado',
        'senha': 'outra_senha'
    }, follow_redirects=True)
    
    assert 'já cadastrado' in resposta.text

def test_nao_pode_deletar_contato_de_outro_usuario(client):
    client.post('/cadastrar', data={'login': 'usuario_a', 'senha': 'senha123'})
    client.post('/entrar', data={'login': 'usuario_a', 'senha': 'senha123'})
    client.post('/adicionar', data={'nome': 'Contato A', 'telefone': '123', 'email': 'a@teste.com'})
    client.get('/logout')
    
    client.post('/cadastrar', data={'login': 'usuario_b', 'senha': 'senha123'})
    client.post('/entrar', data={'login': 'usuario_b', 'senha': 'senha123'})
    
    resposta = client.post('/deletar/1', follow_redirects=True)
    
    with app.app_context():
        from models import Contato
        contato = Contato.query.filter_by(id=1).first()
    
    assert contato is not None