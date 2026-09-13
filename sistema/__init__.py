import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL') #definindo qual vai ser o endereco do banco de dados
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False # desabilita a checagem instantânea do bd a cada save 
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')

db = SQLAlchemy(app)
migrate = Migrate(app, db)

from sistema.views import homepage # Importa a view raiz "/" obrigatoriamente quando fizer o init
from sistema.models import Funcionario # Importa a tabela Funcionario