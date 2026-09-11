from sistema import app
from flask import render_template, url_for # render_template -> biblioteca para utilizar arquivos html | url_for -> atualiza rota de links no template html

@app.route("/")
def homepage():
    return render_template('index.html')

@app.route("/login")
def login_page():
    return render_template('login.html')

@app.route("/inicio")
def home():

    context = {
        'name' : 'Angelo',
        'username': 'angel'
    }
    
    return render_template('home.html', context=context)