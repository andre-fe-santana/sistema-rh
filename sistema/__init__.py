from flask import Flask

app = Flask(__name__)

from sistema.views import homepage # Importa a view raiz "/" obrigatoriamente quando fizer o init