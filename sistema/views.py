from sistema import app
from flask import render_template, url_for # render_template -> biblioteca para utilizar arquivos html | url_for -> atualiza rota de links no template html
from datetime import datetime, time

@app.route("/")
def homepage():
    return render_template('index.html')

@app.route("/login")
def login_page():
    return render_template('login.html')

@app.route("/inicio")
def home():
    agora = datetime.now()
    hora = agora.hour

    if 0 < hora < 12:
        saudacao = "Bom dia"
    elif 12 < hora < 18:
        saudacao = "Boa tarde"
    else:
        saudacao = "Boa noite"

    # saudacao = "Bom dia" if  0 < hora < 12  else  "Boa tarde" 

    context = {
        'name' : 'Angelo',
        'username': 'angel',
        'hora': hora,
        'saudacao': saudacao
    }
    
    return render_template('home.html', context=context)

# CRUD

# Create

@app.route("/criarfuncionario")
def criarfuncionario():
    return render_template('formularios/criarfuncionario.html')