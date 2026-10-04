from sistema import app, db
from flask import render_template, url_for , request , redirect , flash , abort
from sistema.forms import *
from sistema.models import *
from datetime import datetime, time

from flask_login import LoginManager, login_user, login_required, logout_user, current_user

lm = LoginManager(app)
lm.login_view = 'login' #faz o redirecionamento para a view caso o usuário tente acessar sem logar

@lm.user_loader
def user_loader(id):
    usuario = db.session.query(Funcionario).filter_by(id=id).first()
    return usuario

@app.route("/")
def homepage():
    context = {

        'titulo': 'Sistema RH'

    }

    return render_template('index.html', **context)

# -- LOGIN --

@app.route("/login", methods=['GET', 'POST'])
def login():
    context = {

        'titulo': 'Login',

    }

    if request.method == "GET":
        return render_template('usuarios/login.html', **context)
    
    elif request.method == 'POST':
        matricula = request.form['matriculaForm']
        senha = hash(request.form['senhaForm'])

        user = db.session.query(Funcionario).filter_by(matricula=matricula, senha=senha).first()

        if not user:
            flash('ERRO: Usuário não encontrado ou conta desativada', 'danger')
            return redirect(url_for('login'))

        login_user(user)
        return redirect(url_for('home'))

# -- LOGOUT --

@app.route('/logout')
@login_required # se há logout então teve login
def logout():
    logout_user()

    return redirect(url_for('homepage'))

@app.route("/inicio", methods=['GET', 'POST'])
@login_required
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
        'saudacao': saudacao,
        'form': form
    }
    
    return render_template('home.html', **context)

# -- PERFIL --

@app.route("/meu-perfil", methods=['GET', 'POST'])
@login_required
def meuPerfil():

    context = {

        'titulo': 'Meu Perfil'

    }

    usuario = current_user

    if request.method == 'GET':
        return render_template('usuarios/meu-perfil.html', usuario=usuario, **context)
    
@app.route('/minha-equipe', methods=['GET', 'POST'])
@login_required
def minhaEquipe():

    context = {

        'titulo': 'Sua Equipe'

    }

    equipe = db.session.query(Funcionario).filter_by(equipe_id = current_user.equipe_id)

    return render_template('usuarios/minha-equipe.html', equipe=equipe, **context)

@app.errorhandler(404)
def error404(e):

    context = {

        'codigo': e.code,
        'nome': e.name,
        'descricao': e.description

    }

    return render_template('.partials/erro.html', **context)

@app.errorhandler(403)
def error404(e):

    context = {

        'codigo': e.code,
        'nome': e.name,
        'descricao': e.description

    }

    return render_template('.partials/erro.html', **context)

# --------------------------------------------

# ADMIN

# -- FUNCIONARIOS --

# LISTA COMPLETA
@app.route("/funcionarios", methods=['GET']) # methods é para dizer quais estão permitidos
@login_required
def listarFuncionarios():

    if current_user.acesso != 'admin':
        abort(403, 'Acesso não autorizado!')

    if request.method == 'GET':
        
        pesquisa = request.args.get('pesquisa')

        if pesquisa: # se a pesquisa não estiver vazia
         query = query.filter(Funcionario.nome_completo.ilike(f"%{pesquisa}%"))

    query = Funcionario.query.order_by('id')

    funcionarios = query.all()

    total_funcionarios = Funcionario.query.filter_by(ativo = True).count() # faz contagem de todos os registros de funcionários da tabela

    context = {
        'titulo': 'Funcionários',
        'funcionarios': funcionarios,
        'total_funcionarios': total_funcionarios,
    }

    return render_template('funcionarios/listar.html', **context)

# FUNCIONARIO INDIVIDUAL
@app.route("/funcionario/<int:id>", methods=['GET']) # methods é para dizer quais estão permitidos
@login_required
def funcionario(id):

    funcionario = Funcionario.query.get_or_404(id)

    context = {
        'titulo': (funcionario.nome_completo).split(' ', 1)[0],
        'funcionario': funcionario,
    }

    return render_template('funcionarios/funcionario.html', **context)


# CRIAR    
@app.route("/funcionarios/criar", methods=['GET', 'POST']) # Criar funcionarios
@login_required
def criarFuncionario():

    if current_user.acesso != 'admin':
        abort(403, 'Acesso não autorizado!')

    form = FuncionarioForm()
    context = {

        'titulo': 'Novo Funcionário',
        'form': form

    }

    if form.validate_on_submit(): # se os dados estão de acordo
        form.save()

        return redirect(url_for('listarFuncionarios'))


    return render_template('funcionarios/criar.html', **context)


# EDITAR
@app.route("/funcionario/<int:id>/editar", methods=['GET', 'POST']) # methods é para dizer quais estão permitidos
@login_required
def editarFuncionario(id):
    
    if current_user.acesso != "admin":
        abort(403, 'Você não tem permissão!')

    funcionario = Funcionario.query.get_or_404(id) # faz a pesquisa se o usuário existe no sistema

    form = FuncionarioForm(obj=funcionario) # cria o formulario

    context = {
        'titulo': "Editar Funcionario",
        'funcionario': funcionario,
    }

    if form.validate_on_submit():
        funcionario.nome_completo = form.nome_completo.data
        funcionario.genero = form.genero.data
        funcionario.raca = form.raca.data
        funcionario.cpf = form.cpf.data
        funcionario.endereco = f"{form.logradouro.data} {form.numero.data} - {form.bairro.data} {form.cidade.data} {form.estado.data}"
        funcionario.telfixo = form.telfixo.data
        funcionario.celular = form.celular.data
        funcionario.email = form.email.data
        funcionario.senha = hash(form.senha.data)
        funcionario.acesso = form.acesso.data
        funcionario.gestor_id = form.gestor_id.data
        funcionario.contrato_id = form.contrato_id.data
        funcionario.departamento_id = form.departamento_id.data
        funcionario.filial_id = form.filial_id.data
        funcionario.equipe_id = form.equipe_id.data

        db.session.commit()
        return redirect(url_for('listarFuncionarios'))

    return render_template('funcionarios/editar.html', **context, form=form)

# DELETAR
@app.route("/funcionarios/<int:id>/deletar", methods=['GET', 'POST'])
@login_required
def excluirFuncionario():
    
    if current_user.acesso != "admin":
        abort(403, 'Você não tem permissão')

    funcionario = Funcionario.query.get_or_404(id)

            # -- EQUIPES --

@app.route("/equipes/criar", methods=['GET', 'POST'])
@login_required
def criarEquipe():

    if current_user.acesso != 'admin':
        abort(403, 'Acesso não autorizado!')

    form = EquipeForm()

    context = {

        'titulo': 'Criar Equipe',
        'form': form

    }

    if form.validate_on_submit():
        form.save()

        return redirect(url_for('listarEquipes'))
    
    return render_template('equipes/criar.html', **context)


# Read
@app.route('/equipes', methods=['GET'])
@login_required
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

    return render_template('equipes/listar.html', **context)

# -- FILIAIS --

@app.route("/filiais/criar", methods=['GET', 'POST'])
@login_required
def criarFilial():

    form = FilialForm()

    context = {

        'titulo': 'Nova Filial',
        'form': form
    }

    if form.validate_on_submit():
        form.save()

        return redirect(url_for('listarFiliais'))
    
    return render_template('filiais/criar.html', **context)


@app.route('/filial', methods=['GET'])
@login_required
def listarFiliais():

    if request.method == 'GET':
        pesquisa = request.args.get('pesquisa')

    query = Filial.query.order_by('titulo')

    if pesquisa:
        query = query.filter(Filial.titulo.ilike(f"%{pesquisa}%"))

    dados = query.all()

    total_filiais = Filial.query.count()

    context = {
        'titulo': 'Filiais',
        'filiais': dados,
        'total_filiais': total_filiais,
    }

    return render_template('filiais/listar.html', **context)


# -- CARGOS --

@app.route('/cargos', methods=['GET', 'POST'])
@login_required
def cargos():

    # -- CONSULTA --

    query = Cargo.query.order_by('titulo')

    if request.method == 'GET':
        pesquisa = request.args.get('pesquisa')

        if pesquisa != None:
            query = query.filter(Cargo.titulo.ilike(f"%{pesquisa}%"))

    dados = query.all()

    total_cargos = Cargo.query.count()

    # -- CADASTRO --

    form = CargoForm()

    if form.validate_on_submit():
        form.save()

    context = {
        'titulo': 'Cargos Cadastrados',
        'cargos': dados,
        'total_cargos': total_cargos,
        'form': form
    }

    return render_template('cargos/cargos.html', **context)

# -- CONTRATOS --

@app.route('/contratos', methods=['GET', 'POST'])
@login_required
def contratos():

    # CADASTRO

    form = ContratoForm()

    if form.validate_on_submit():
            form.save()

            return redirect(url_for('contratos'))

    else:
        print(form.errors)

    # CONSULTA

    query = Contrato.query.order_by('id_contrato')

    dados = query.all()

    total_contratos = Contrato.query.count()

    context = {

        'titulo': 'Contratos',
        'total_contratos': total_contratos,
        'contratos': dados,
        'form': form

    }

    return render_template('contratos/contratos.html', **context)
