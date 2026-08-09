from dotenv import load_dotenv
import os
from flask import Flask, render_template, request, redirect, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, Usuario, Contato

load_dotenv()
SECRET_KEY = os.getenv('SECRET_KEY')
DB_NAME = 'agenda.db'

app = Flask(__name__)
app.secret_key = SECRET_KEY
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{DB_NAME}'
db.init_app(app)

with app.app_context():
    db.create_all()

@app.route('/')
def index():
    if 'usuario_id' not in session:
        return redirect('/login')
    contatos = Contato.query.filter_by(usuario_id=session['usuario_id']).all()
    return render_template('index.html', contatos=contatos)

@app.route('/adicionar', methods=['POST'])
def adicionar():
    if 'usuario_id' not in session:
        return redirect('/login')
    nome = request.form['nome'].strip()
    telefone = request.form['telefone'].strip()
    email = request.form['email'].strip()
    if not nome or not telefone or not email:
        flash('Preencha todos os campos!')
        return redirect('/')  
    novo_contato = Contato(nome=nome, telefone=telefone, email=email, usuario_id=session['usuario_id'])
    db.session.add(novo_contato)
    db.session.commit()
    flash('Contato adicionado com sucesso!')
    return redirect('/')

@app.route('/deletar/<int:id>', methods=['POST'])
def deletar(id):
    if 'usuario_id' not in session:
        return redirect('/login')
    contato = Contato.query.filter_by(id=id, usuario_id=session['usuario_id']).first()
    if contato:
        db.session.delete(contato)
        db.session.commit()
    return redirect('/')

@app.route('/editar/<int:id>', methods=['GET'])
def editar(id):
    if 'usuario_id' not in session:
        return redirect('/login')
    contato = Contato.query.filter_by(id=id, usuario_id=session['usuario_id']).first()
    if contato is None:
        return redirect('/')
    return render_template('editar.html', contato=contato)

@app.route('/atualizar/<int:id>', methods=['POST'])
def atualizar(id):
    if 'usuario_id' not in session:
        return redirect('/login')
    nome = request.form['nome'].strip()
    telefone = request.form['telefone'].strip()
    email = request.form['email'].strip()
    if not nome or not telefone or not email:
        flash('Preencha todos os campos!')
        return redirect('/editar/' + str(id))
    contato = Contato.query.filter_by(id=id, usuario_id=session['usuario_id']).first()
    if contato:
        contato.nome = nome
        contato.telefone = telefone
        contato.email = email
        db.session.commit()
    return redirect('/')

@app.route('/cadastro', methods=['GET'])
def cadastro():
    return render_template('cadastro.html')

@app.route('/cadastrar', methods=['POST'])
def cadastrar():
    login = request.form['login'].strip()
    senha = request.form['senha'].strip()
    
    if not login or not senha:
        flash('Preencha todos os campos!')
        return redirect('/cadastro')
    
    senha_hash = generate_password_hash(senha)
    
    novo_usuario = Usuario(login=login, senha=senha_hash)
    db.session.add(novo_usuario)

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        flash('Usuário já cadastrado anteriormente!')
        return redirect('/cadastro')
    
    flash('Cadastro realizado com sucesso!')
    return redirect('/login')

@app.route('/login', methods=['GET'])
def login():
    return render_template('login.html')

@app.route('/entrar', methods=['POST'])
def entrar():
    login = request.form['login'].strip()
    senha = request.form['senha'].strip()
    
    usuario = Usuario.query.filter_by(login=login).first()
    
    if usuario and check_password_hash(usuario.senha, senha):
        session['usuario_id'] = usuario.id
        return redirect('/')
    
    flash('Login ou senha inválidos!')
    return redirect('/login')

@app.route('/logout')
def logout():
    session.pop('usuario_id', None)
    return redirect('/login')

if __name__ == '__main__':
    app.run(debug=True)