from sistema import app, db
from flask import render_template, url_for , request , redirect 
# render_template -> biblioteca para utilizar arquivos html
# url_for -> atualiza rota de links no template html
# request -> requisições de formularios

from sistema.forms import *
from sistema.models import *
from datetime import datetime, time

@app.route("/")
def homepage():
    context = {

        'titulo': 'Sistema RH'

    }

    return render_template('index.html', context=context)

@app.route("/inicio", methods=['GET', 'POST'])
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

    form = PontoForm() 

    if form.validate_on_submit(): # se os dados estão de acordo
        form.save()

    context = {
        'titulo': 'Início',
        'name': 'Angelo',
        'username': 'angel',
        'hora': hora,
        'saudacao': saudacao
    }
    
    return render_template('home.html', context=context, form=form)

# CRUD [FUNCIONARIOS]

# Create
@app.route("/funcionarios/criar", methods=['GET', 'POST']) # Criar funcionarios
def criarFuncionario():

    form = FuncionarioForm()
    context = {

        'titulo': 'Novo Funcionário',

    }

    if form.validate_on_submit(): # se os dados estão de acordo
        form.save()

        return redirect(url_for('listarFuncionarios'))


    return render_template('funcionarios/criar.html', context=context, form=form)

# Read
@app.route("/funcionarios", methods=['GET']) # methods é para dizer quais estão permitidos
def listarFuncionarios():

    if request.method == 'GET':
        pesquisa = request.args.get('pesquisa')

    query = Funcionario.query.order_by('nome_completo')
    
    if pesquisa: # se a pesquisa não estiver vazia
         query = query.filter(Funcionario.nome_completo.ilike(f"%{pesquisa}%"))

    dados = query.all()

    total_funcionarios = Funcionario.query.filter_by(ativo = True).count() # faz contagem de todos os registros de funcionários da tabela

    context = {
        'titulo': 'Funcionários',
        'dados': dados,
        'total_funcionarios': total_funcionarios
    }

    return render_template('funcionarios/listar.html', context=context)

# CRUD [EQUIPES]

# Create
@app.route("/equipes/criar", methods=['GET', 'POST'])
def criarEquipe():

    form = EquipeForm()

    context = {

        'titulo': 'Criar Equipe',

    }

    if form.validate_on_submit():
        form.save()

        return redirect(url_for('listarEquipes'))
    
    return render_template('equipes/criar.html', context=context, form=form)


# Read
@app.route('/equipes', methods=['GET'])
def listarEquipes():

    if request.method == 'GET':
        pesquisa = request.args.get('pesquisa')

    query = Equipe.query.order_by('titulo')

    if pesquisa:
        query = query.filter(Equipe.titulo.ilike(f"%{pesquisa}%"))

    dados = query.all()

    total_equipes = Funcionario.query.count()

    context = {
        'titulo': 'Equipes',
        'equipes': dados,
        'total_equipes': total_equipes
    }

    return render_template('equipes/listar.html', context=context)

# FILIAIS [CRUD]
# Create
@app.route("/filiais/criar", methods=['GET', 'POST'])
def criarFilial():

    form = FilialForm()

    context = {

        'titulo': 'Nova Filial',

    }

    if form.validate_on_submit():
        form.save()

        return redirect(url_for('listarFiliais'))
    
    return render_template('filiais/criar.html', context=context, form=form)


# Read
@app.route('/filial', methods=['GET'])
def listarFiliais():

    if request.method == 'GET':
        pesquisa = request.args.get('pesquisa')

    query = Filial.query.order_by('titulo')

    if pesquisa:
        query = query.filter(Filial.titulo.ilike(f"%{pesquisa}%"))

    dados = query.all()

    print(dados)

    total_filiais = Filial.query.count()

    context = {
        'titulo': 'Filiais',
        'filiais': dados,
        'total_filiais': total_filiais
    }

    return render_template('filiais/listar.html', context=context)