from sistema import app, db
from flask import render_template, url_for , request , redirect , flash , abort , send_from_directory
from sistema.forms import *
from sistema.models import *
from datetime import datetime, time

from sqlalchemy import func, text

from flask_login import LoginManager, login_user, login_required, logout_user, current_user



lm = LoginManager(app)
lm.login_view = 'login' #faz o redirecionamento para a view caso o usuário tente acessar sem logar

@lm.user_loader
def user_loader(id):
    usuario = db.session.query(Funcionario).filter_by(id=id).first()
    return usuario

def getUserAcess():
    if current_user.acesso != "admin":
        abort(403, "Você não possui acesso a essa tela")

# -- LOGIN --

@app.route("/", methods=['GET', 'POST'])
def login():

    context = {

        'titulo': 'Bem-vindo ao Evolua!',

    }

    if request.method == "GET":
        return render_template('usuarios/login.html', **context)
    
    elif request.method == 'POST':
        matricula = request.form['matriculaForm']
        senha = hash(request.form['senhaForm'])

        user = db.session.query(Funcionario).filter_by(matricula=matricula, senha=senha).first()

        if not user:
            flash('Usuário não encontrado ou conta desativada', 'danger')
            return redirect(url_for('login'))

        login_user(user)
        return redirect(url_for('home'))

# -- LOGOUT --

@app.route('/logout')
@login_required # se há logout então teve login
def logout():
    logout_user()

    return redirect(url_for('login'))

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

    form = PontoForm() 

    ultimo_ponto = Ponto.query.filter_by(funcionario_id = current_user.id).order_by(Ponto.data_registro.desc()).first()

    sugestoes = db.session.query(Sugestao).filter(Sugestao.ativo == True, Sugestao.aprovado == False,).order_by(Sugestao.data_criacao).limit(3).all()

    qtd_sugestoes = db.session.execute(
        text('''
        SELECT count(*) FROM sugestao WHERE ativo = 1 AND aprovado = 0;
        ''')
    ).scalar()

    nome_usuario = f"{current_user.nome_completo.split(' ')[0]} {current_user.nome_completo.split(' ')[1]}"

    if form.validate_on_submit(): # se os dados estão de acordo
        
        ponto = Ponto(
            data_registro=datetime.now(),
            funcionario_id=current_user.id
        )

        db.session.add(ponto)
        db.session.commit()     

        return redirect(url_for('home'))   

    context = {
        'titulo': 'Tela Inicial',
        'hora': hora,
        'saudacao': saudacao,
        'form': form,
        'ultimo_ponto': ultimo_ponto,
        'nome_usuario': nome_usuario,
        'sugestoes': sugestoes,
        'qtd_sugestoes': qtd_sugestoes,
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

@app.route('/dashboard')
@login_required
def dashboard():

    # Verifica se o usuario é admin
    getUserAcess()

    # Total Funcionários

    total_funcionarios = db.session.execute(
        text('''
        SELECT count(*) FROM funcionario
        ''')
    ).scalar()

    funcionarios_ativos = db.session.execute(
        text('''
        SELECT count(*) FROM funcionario WHERE ativo = 1;
        ''')
    ).scalar()

    funcionarios_desligados = db.session.execute(
        text('''
        SELECT count(*) FROM funcionario WHERE ativo = 0;
        ''')
    ).scalar()

    # Turn Over

    turnover = round((((funcionarios_ativos/funcionarios_desligados) / 2 ) / total_funcionarios) * 100, 2)

    # Folha Salarial

    folha_salarial = db.session.execute(
        text('''
            SELECT SUM(valor_bruto) FROM salario, historico_cargo WHERE salario.id = historico_cargo.salario_id AND historico_cargo.ativo = True
        ''')
    ).scalar()

    # se a pesquisa resultar não retornar nada, o resultado vai ser 0
    folha_salarial = folha_salarial or 0 

    #TODO - Chart de linha (Contratações e Demissões)

    admissoes_demissoes = db.session.execute(
        text('''
            WITH RECURSIVE meses(data) AS (
            SELECT date('now', 'start of month', '-11 months')

            UNION ALL

            SELECT date(data, '+1 month')
            FROM meses
            WHERE data < date('now', 'start of month')
            )
            SELECT
                strftime('%Y-%m', meses.data) AS mes,
                (
                    SELECT COUNT(*)
                    FROM funcionario f
                    WHERE f.data_admissao >= meses.data
                    AND f.data_admissao < date(meses.data, '+1 month')
                ) AS contratacoes,
                (
                    SELECT COUNT(*)
                    FROM funcionario f
                    WHERE f.data_desligamento >= meses.data
                    AND f.data_desligamento < date(meses.data, '+1 month')
                ) AS demissoes
            FROM meses
            ORDER BY meses.data;
        ''')
    ).fetchall()

    meses = [linha[0] for linha in admissoes_demissoes]
    admissoes = [linha[1] for linha in admissoes_demissoes]
    desligamentos = [linha[2] for linha in admissoes_demissoes]
    
    # Contratos (CLT, PJ e Terceiro)

    tipo_contrato = db.session.execute(
        text('''
            SELECT h.tipo, COUNT(h.id) AS total
            FROM historico_cargo h
            WHERE h.ativo = 1
            GROUP BY h.tipo
        ''')
    ).fetchall() 

    contrato_labels = [linha[0] for linha in tipo_contrato]
    contrato_qtd = [linha[1] for linha in tipo_contrato]
    
    # Total de Funcionarios por Departamento

    funcionarios_departamento = db.session.execute(
        text('''
            SELECT d.nome, COUNT(f.id) AS total
            FROM departamento d
            LEFT JOIN funcionario f
                ON f.departamento_id = d.id
            WHERE f.ativo = 1
            GROUP BY d.id, d.nome
            ORDER BY d.nome
        ''')
    ).fetchall()

    departamento_labels = [linha[0] for linha in funcionarios_departamento]
    departamento_qtd = [linha[1] for linha in funcionarios_departamento]

    # Quantidade por Gênero

    raca = db.session.execute(
        text('''
            SELECT raca, COUNT(funcionario.id) FROM funcionario WHERE ativo = True GROUP BY raca 
        ''')
    ).fetchall()

    raca_labels = [linha[0] for linha in raca]
    raca_qtd = [linha[1] for linha in raca]

    generos = db.session.execute(
        text('''
           SELECT genero, count(funcionario.id) FROM funcionario WHERE ativo = True GROUP BY genero  
        ''')
    ).fetchall()

    generos_labels = [linha[0] for linha in generos]
    generos_qtd = [linha[1] for linha in generos]

    context = {

        'titulo': 'Dashboard',
        'ativos': funcionarios_ativos,
        'desligados': funcionarios_desligados,
        'turnover': turnover,
        'folha_salarial': folha_salarial,
        'departamento_labels': departamento_labels,
        'departamento_qtd': departamento_qtd,
        'contrato_labels': contrato_labels,
        'contrato_qtd': contrato_qtd,
        'meses': meses,
        'admissoes': admissoes,
        'desligamentos': desligamentos,
        'raca_labels': raca_labels,
        'raca_qtd': raca_qtd,
        'generos_labels': generos_labels,
        'generos_qtd': generos_qtd,

    }

    return render_template('graficos.html', **context)

@app.route('/organograma')
@login_required
def organograma():

    presidente = db.session.query(Funcionario, HistoricoCargo, Departamento)\
        .join(Funcionario, Funcionario.id == HistoricoCargo.funcionario_id)\
        .filter(
            Funcionario.ativo == True,
            HistoricoCargo.cargo_id == 7,
        ).first()

    departamentos = db.session.query(Departamento)\
        .filter(
            Departamento.ativo == True,
        ).all() 

    context = {
        'titulo': 'Organograma',
        'departamentos': departamentos,
        'presidente': presidente,
    }

    return render_template('organograma.html', **context)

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

    # Verifica se o usuario é admin
    getUserAcess()

    funcionarios = Funcionario.query.order_by(
        Funcionario.departamento_id
    ).filter(
        Funcionario.ativo == True
    ).all()

    pesquisa = request.args.get('pesquisa')

    if pesquisa:
        query = query.filter(Funcionario.nome_completo.ilike(f"%{pesquisa}%"))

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

    beneficios = HistoricoBeneficio.query.filter(
        HistoricoBeneficio.funcionario_id == id, # Puxa os beneficios da funcionario escolhido 
    ).all()

    cargo_atual = db.session.query(Funcionario, Cargo, HistoricoCargo, Salario)\
        .join(HistoricoCargo, HistoricoCargo.funcionario_id == Funcionario.id)\
        .join(Cargo, Cargo.id == HistoricoCargo.cargo_id)\
        .join(Salario, Salario.id == HistoricoCargo.salario_id)\
        .filter(
            Funcionario.ativo == True,
            Funcionario.id == funcionario.id,
        ).order_by(
            HistoricoCargo.ativo.desc()
        ).first()

    carreira = db.session.query(Funcionario, Cargo, HistoricoCargo, Salario)\
        .join(HistoricoCargo, HistoricoCargo.funcionario_id == Funcionario.id)\
        .join(Cargo, Cargo.id == HistoricoCargo.cargo_id)\
        .join(Salario, Salario.id == HistoricoCargo.salario_id)\
        .filter(
            Funcionario.ativo == True,
            Funcionario.id == funcionario.id,
        ).order_by(
            HistoricoCargo.ativo.desc()
        ).all()

    membros = db.session.query(Funcionario, Cargo)\
        .join(HistoricoCargo, HistoricoCargo.funcionario_id == Funcionario.id)\
        .join(Cargo, Cargo.id == HistoricoCargo.cargo_id)\
        .filter(
            Funcionario.ativo == True, # Verifica se os colegas estão na equipe
            Funcionario.equipe_id == funcionario.equipe_id, # Tem que ser da mesma equipe
            Funcionario.id != funcionario.id, # Verifica se não é o próprio perfil
            HistoricoCargo.ativo == True # Verifica se é o cargo atual da pessoa
        ).all()

    context = {
        'titulo': (funcionario.nome_completo).split(' ', 1)[0], # Separa o nome completo por espaços e pega o primeiro elemento
        'funcionario': funcionario,
        'beneficios': beneficios,
        'membros': membros, 
        'carreira': carreira,
        'cargo_atual': cargo_atual,
    }

    return render_template('funcionarios/funcionario.html', **context)


# -- CRIAR FUNCIONÁRIO --    
@app.route("/funcionarios/criar", methods=['GET', 'POST']) # Criar funcionarios
@login_required
def criarFuncionario():

    # Verifica se o usuario é admin
    getUserAcess()

    form = FuncionarioForm()
    context = {

        'titulo': 'Cadastrar Novo Funcionário',
        'form': form

    }

    if form.validate_on_submit(): # se os dados estão de acordo
        form.save()

        return redirect(url_for('listarFuncionarios'))


    return render_template('funcionarios/criar.html', **context)


# -- EDITAR FUNCIONÁRIO -- 
@app.route("/funcionario/<int:id>/editar", methods=['GET', 'POST']) # methods é para dizer quais estão permitidos
@login_required
def editarFuncionario(id):
    
    # Verifica se o usuario é admin
    getUserAcess()

    funcionario = Funcionario.query.get_or_404(id) # faz a pesquisa se o usuário existe no sistema

    # Busca o cargo ATUAL ativo no funcionário
    cargo_atual = HistoricoCargo.query.filter_by(
        funcionario_id=funcionario.id,
        ativo = True
    ).first()

    # Puxa o salário do cargo do Funcionário
    salario_atual = Salario.query.filter_by(
        id = cargo_atual.salario_id
    ).first()

    # cria o formulario com os dados do Funcionario passados pelo /editar/<id>
    form = EditarFuncionarioForm(obj=funcionario) 

    # Se o método for de retorno e a consulta 
    if request.method == 'GET':
        if cargo_atual:
            form.cargo_id.data = cargo_atual.cargo_id
            form.tipo_contrato.data = cargo_atual.tipo
            form.hora_inicio.data = cargo_atual.hora_inicio
            form.hora_fim.data = cargo_atual.hora_fim

        if salario_atual: # se a query retornar resultado, preenche os campos do formulario
            form.valor_bruto.data = salario_atual.valor_bruto
            form.desconto_irpf.data = salario_atual.desconto_irpf
            form.desconto_inss.data = salario_atual.desconto_inss
            form.desconto_vt.data = salario_atual.desconto_vt
            form.desconto_va_vr.data = salario_atual.desconto_va_vr
            form.valor_liquido.data = salario_atual.valor_liquido
            form.data_inicio.data = salario_atual.data_inicio

    if form.validate_on_submit():
        
        # Verifica se o campo de upload de imagem foi alterado
        if form.foto_perfil.data:
            # Transforme a imagem em um string de caminho
            arquivo_imagem = secure_filename(form.foto_perfil.data.filename)
            # UUID - Cria uma chave unica para o nome do arquivo para evitar duplicidade de nome de arquivo de usuarios
            nome_imagem = str(uuid.uuid1())+ "_" + arquivo_imagem # Concatena o ID com o nome do arquivo
            
            # cria o caminho do arquivo
            caminho_pasta = os.path.join(current_app.root_path, 'upload', 'img', 'imagens-perfil')
            os.makedirs(caminho_pasta, exist_ok=True)
            caminho_completo = os.path.join(caminho_pasta, nome_imagem)

            imagem = form.foto_perfil.data
            imagem.save(caminho_completo)
        
            funcionario.foto_perfil = nome_imagem

        funcionario.nome_completo = form.nome_completo.data
        funcionario.genero = form.genero.data
        funcionario.raca = form.raca.data
        funcionario.cep = form.cep.data
        funcionario.logradouro = form.logradouro.data
        funcionario.numero = form.numero.data if form.numero.data != 0 else "S/N" # Se não for informado
        funcionario.bairro = form.bairro.data
        funcionario.cidade = form.cidade.data
        funcionario.estado = form.estado.data
        funcionario.telfixo = form.telfixo.data
        funcionario.celular = form.celular.data
        funcionario.email = form.email.data
        
        if form.nova_senha.data != '':
            funcionario.senha = hash(form.nova_senha.data)

        funcionario.acesso = form.acesso.data
        funcionario.data_admissao = form.data_inicio.data

        # Atualizando FKs
        funcionario.gestor_id = form.gestor_id.data if form.gestor_id.data != 0 else None
        # funcionario.contrato_id = form.contrato_id.data
        funcionario.departamento_id = form.departamento_id.data
        funcionario.equipe_id = form.equipe_id.data
        funcionario.filial_id = form.filial_id.data

        cargo_atual.tipo = form.tipo_contrato.data
        cargo_atual.hora_inicio = form.hora_inicio.data
        cargo_atual.hora_fim = form.hora_fim.data

        # Atualiza o Histórico de Cargo, se for diferente
        novo_cargo_id = form.cargo_id.data # Dado do formulário

        # TRUE ou FALSE - Verifica se houve mudança de cargo ou de salário
        cargo_mudou = cargo_atual and (cargo_atual.cargo_id != novo_cargo_id)
        
        salario_mudou = False
        if salario_atual: # condicoes de salario alterado, verificando campos
            salario_mudou = (
                salario_atual.valor_bruto != form.valor_bruto.data or
                salario_atual.desconto_irpf != form.desconto_irpf.data or
                salario_atual.desconto_inss != form.desconto_inss.data or
                salario_atual.desconto_vt != form.desconto_vt.data or
                salario_atual.desconto_va_vr != form.desconto_va_vr.data or
                salario_atual.valor_liquido != form.valor_liquido.data
            )
        else:
            salario_mudou = True

        # Se mudou cargo, salário ou se não havia histórico anterior
        if cargo_mudou or salario_mudou or not cargo_atual:
            # Cria um novo registro de Salário
            novo_salario = Salario(
                valor_bruto=form.valor_bruto.data,
                desconto_irpf=form.desconto_irpf.data,
                desconto_inss=form.desconto_inss.data,
                desconto_vt=form.desconto_vt.data,
                desconto_va_vr=form.desconto_va_vr.data or 0.0,
                valor_liquido=form.valor_liquido.data,
                data_inicio=form.data_inicio.data,
                data_criacao=date.today(),
            )
            db.session.add(novo_salario)
            db.session.flush() # Gera o ID do salário

            if cargo_atual:
                # Inativa o histórico anterior
                cargo_atual.ativo = False
                cargo_atual.data_fim = date.today()

            # Cria o novo histórico de cargo vinculado ao novo salário
            novo_historico = HistoricoCargo(
                funcionario_id=funcionario.id,
                cargo_id=novo_cargo_id,
                salario_id=novo_salario.id,
                data_inicio=form.data_inicio.data,
                tipo = form.tipo_contrato.data,
                hora_inicio=form.hora_inicio.data,
                hora_fim=form.hora_fim.data,
                data_criacao=date.today(),
                ativo=True
            )
            db.session.add(novo_historico)
        else:
            # Caso não tenha mudado cargo nem salário, mas queira atualizar a data de início se necessário
            if salario_atual:
                salario_atual.data_inicio = form.data_inicio.data

        db.session.commit()
        return redirect(url_for('listarFuncionarios'))

    context = {
        'titulo': "Editar Funcionário",
        'funcionario': funcionario,
        'form': form
    }

    return render_template('funcionarios/editar.html', **context)

# DESLIGAR (1° ETAPA DA EXCLUSÃO)
@app.route("/funcionarios/<int:id>/desligar", methods=['GET', 'POST'])
@login_required
def desligarFuncionario(id):
    
    # Verifica se o usuario é admin
    getUserAcess()

    funcionario = Funcionario.query.get_or_404(id)

    funcionario.ativo = False
    funcionario.data_desligamento = date.today()
    db.session.commit()

    return redirect(url_for('listarFuncionarios'))

@app.route("/funcionarios/<int:id>/reativar", methods=['GET', 'POST'])
@login_required
def reativarFuncionario(id):

    # Verifica se o usuario é admin
    getUserAcess()

    funcionario = Funcionario.query.get_or_404(id)

    funcionario.ativo = True
    funcionario.data_desligamento = None
    db.session.commit()

    return redirect(url_for('listarFuncionarios'))


# ----------------------------------------------

#   -- BENEFICIOS --

# -- LISTAR E EDITAR --

@app.route('/beneficios', methods=['GET', 'POST'])
@login_required
def listarBeneficios():

    # Verifica se o usuario é admin
    getUserAcess()

    # CONSULTA

    beneficios = Beneficio.query.all()
    operadoras = Operadora.query.all()

    # CRIAÇÃO

    beneficioForm = BeneficioForm()
    operadoraForm = OperadoraForm()

    if beneficioForm.validate_on_submit():
        beneficioForm.save()

        return redirect(url_for('listarBeneficios'))
    
    if operadoraForm.validate_on_submit():
        operadoraForm.save()

        return redirect(url_for('listarBeneficios'))

    context = {

        'titulo': 'Benefícios',
        'beneficios': beneficios,  
        'operadoras': operadoras,
        'beneficioForm': beneficioForm,
        'operadoraForm': operadoraForm,

    }

    return render_template('beneficios/listar.html', **context)

#   -- CRIAR BENEFICIO --

@app.route('/beneficios/criar', methods=['GET', 'POST'])
@login_required
def criarBeneficio():

    # Verifica se o usuario é admin
    getUserAcess()

    form = BeneficioForm()

    context = {
        'titulo': 'Criar Benefício',
        'form': form,
    }

    if form.validate_on_submit():
        form.save()

        return redirect(url_for('listarBeneficios'))
    
    return render_template('beneficios/criar.html', **context)

#   -- EDITAR BENEFICIO --

@app.route('/beneficios/<int:id>/editar', methods=['GET', 'POST'])
@login_required
def editarBeneficio(id):

    # Verifica se o usuario é admin
    getUserAcess()

    beneficio = Beneficio.query.get_or_404(id)

    form = BeneficioForm(obj=beneficio)

    if form.validate_on_submit():
        beneficio.tipo = form.tipo.data
        beneficio.operadora_id = form.operadora_id.data

        db.session.commit()

        return redirect(url_for('listarBeneficios'))

    context = {

        'titulo': 'Editar Benefício',
        'form': form

    }

    return render_template('beneficios/editar.html', **context)

#   -- DESATIVAR BENEFICIO --

@app.route('/beneficio/<int:id>/desativar', methods=['POST'])
@login_required
def desativarBeneficio(id):

    # Verifica se o usuario é admin
    getUserAcess()

    beneficio = Beneficio.query.get_or_404(id)

    beneficio.ativo = False
    db.session.commit()

    return redirect(url_for('listarBeneficios'))

#   -- REATIVAR BENEFICIO --

@app.route('/beneficio/<int:id>/reativar', methods=['POST'])
@login_required
def reativarBeneficio(id):

    # Verifica se o usuario é admin
    getUserAcess()

    beneficio = Beneficio.query.get_or_404(id)

    beneficio.ativo = True
    db.session.commit()

    return redirect(url_for('listarBeneficios'))

#   -- DELETAR BENEFICIO --

@app.route('/beneficio/<int:id>/deletar', methods=['POST'])
@login_required
def deletarBeneficio(id):

    # Verifica se o usuario é admin
    getUserAcess()

    beneficio = Beneficio.query.get_or_404(id)

    db.session.delete(beneficio)
    db.session.commit()

    return redirect(url_for('listarBeneficios'))

# -- OPERADORA --

#   -- EDITAR OPERADORA --

@app.route('/beneficios/operadora/<int:id>/editar', methods=['GET', 'POST'])
@login_required
def editarOperadora(id):

    # Verifica se o usuario é admin
    getUserAcess()

    operadora = Operadora.query.get_or_404(id)

    form = OperadoraForm(obj=operadora)

    if form.validate_on_submit():
        operadora.nome = form.nome.data

        db.session.commit()

        return redirect(url_for('listarBeneficios'))
    
    context = {
        'titulo': 'Editar Beneficio',
        'form': form
    }
    
    return render_template('beneficios/operadora/editar.html', **context)

#   -- DESATIVAR OPERADORA --

@app.route('/beneficios/operadora/<int:id>/desativar', methods=['POST'])
@login_required
def desativarOperadora(id):

    # Verifica se o usuario é admin
    getUserAcess()

    operadora = Operadora.query.get_or_404(id)

    operadora.ativo = False
    db.session.commit()

    return redirect(url_for('listarBeneficios'))

#   -- REATIVAR OPERADORA --

@app.route('/beneficios/operadora/<int:id>/reativar', methods=['POST'])
@login_required
def reativarOperadora(id):

    # Verifica se o usuario é admin
    getUserAcess()

    operadora = Operadora.query.get_or_404(id)

    operadora.ativo = True
    db.session.commit()

    return redirect(url_for('listarBeneficios'))

#   -- EXCLUIR OPERADORA --

@app.route('/beneficios/operadora/<int:id>/deletar', methods=['POST'])
@login_required
def deletarOperadora(id):

    # Verifica se o usuario é admin
    getUserAcess()

    operadora = Operadora.query.get_or_404(id)

    db.session.delete(operadora)
    db.session.commit()

    return redirect(url_for('listarBeneficios'))

# -- HISTORICO BENEFICIO --

#   -- CADASTRAR HISTÓRICO BENEFICIO --

@app.route('/funcionario/<int:id>/beneficio/criar', methods=['GET', 'POST'])
@login_required
def cadastrarHistoricoBeneficio(id):

    # Verifica se o usuario é admin
    getUserAcess()
    
    form = HistoricoBeneficioForm()

    context = {
        'titulo': 'Criar Benefício',
        'form': form
    }

    if form.validate_on_submit():
        historico = HistoricoBeneficio(
            valor=form.valor.data,
            data_inicio=form.data_inicio.data,
            ativo=True,
            beneficio_id=form.beneficio_id.data,
            funcionario_id = id,
        )
        db.session.add(historico)
        db.session.commit()

        return redirect(url_for('funcionario', id=id))

    return render_template('beneficios/cadastrarHistorico.html', **context)

#   -- EDITAR HISTÓRICO BENEFÍCIO --

@app.route('/funcionario/<int:funcionario_id>/beneficio/<int:id>/editar', methods=['GET', 'POST'])
@login_required
def editarHistoricoBeneficio(id, funcionario_id):

    # Verifica se o usuario é admin
    getUserAcess()

    historico = HistoricoBeneficio.query.get_or_404(id)

    form = HistoricoBeneficioForm(obj=historico)

    if form.validate_on_submit():
        historico.valor = form.valor.data
        historico.beneficio_id = form.beneficio_id.data

        db.session.commit()

        return redirect(url_for('funcionario', id=funcionario_id))
    
    context = {

        'titulo': 'Editar Benefício',
        'form': form

    }
    
    return render_template('beneficios/editarHistorico.html', **context)

    
# -- DESATIVAR HISTÓRICO BENEFÍCIO --

@app.route('/funcionario/<int:funcionario_id>/beneficio/<int:id>/desativar', methods=['POST'])
@login_required
def desativarHistoricoBeneficio(id, funcionario_id):

    # Verifica se o usuario é admin
    getUserAcess()

    historico = HistoricoBeneficio.query.get_or_404(id)

    historico.ativo = False
    db.session.commit()

    return redirect(url_for('funcionario', id=funcionario_id))

#   -- REATIVAR HISTÓRICO BENEFÍCIO --

@app.route('/funcionario/<int:funcionario_id>/beneficio/<int:id>/reativar', methods=['POST'])
@login_required
def reativarHistoricoBeneficio(id, funcionario_id):

    # Verifica se o usuario é admin
    getUserAcess()

    historico = HistoricoBeneficio.query.get_or_404(id)

    historico.ativo = True
    db.session.commit()

    return redirect(url_for('funcionario', id=funcionario_id))

# ----------------------------------------------

            # -- DEPARTAMENTOS E EQUIPES  --

# LISTAR
@app.route('/departamentos', methods=['GET'])
@login_required
def listarDepartamentos():

    departamentos = db.session.query(Departamento).filter(
        Departamento.ativo == True,
    ).all()

    print(departamentos)

    context = {
        'titulo': 'Departamentos',
        'departamentos': departamentos
    }

    return render_template('departamentos/listar.html', **context)

# -- CRIAR DEPARTAMENTO --

@app.route('/departamentos/criar', methods=['GET', 'POST'])
@login_required
def criarDepartamento():

    # Verifica se o usuario é admin
    getUserAcess()
    
    form = DepartamentoForm()

    if form.validate_on_submit():
        form.save()

        return redirect(url_for('listarDepartamentos'))

    context = {
        
        'titulo': 'Criar Departamento',
        'form': form

    }

    return render_template('departamentos/criar.html', **context)

# -- EDITAR DEPARTAMENTO --

@app.route('/departamentos/editar/<int:id>', methods=['GET', 'POST'])
@login_required
def editarDepartamento(id):

    # Verifica se o usuario é admin
    getUserAcess()

    departamento = Departamento.query.get_or_404(id)

    form = DepartamentoForm(obj=departamento)

    context = {
        'titulo': 'Editar Departamento',
        'form': form
    }

    if form.validate_on_submit():
        departamento.nome = form.nome.data        
        
        db.session.commit()

        return redirect(url_for('listarDepartamentos'))

    return render_template('departamentos/editar.html', **context)

# -- DESATIVAR EQUIPE --

@app.route('/departamentos/desativar/<int:id>', methods=['POST'])
@login_required
def desativarDepartamento(id):

    # Verifica se o usuario é admin
    getUserAcess()

    departamento = Departamento.query.get_or_404(id)

    departamento.ativo = False

    db.session.commit()

    return redirect(url_for('listarDepartamentos'))

# -- CRIAR EQUIPE -- 

@app.route("/equipes/criar", methods=['GET', 'POST'])
@login_required
def criarEquipe():

    # Verifica se o usuario é admin
    getUserAcess()

    form = EquipeForm()

    context = {

        'titulo': 'Criar Equipe',
        'form': form

    }

    if form.validate_on_submit():
        form.save()

        return redirect(url_for('listarDepartamentos'))
    
    return render_template('equipes/criar.html', **context)

#   -- EDITAR EQUIPE --

@app.route("/equipes/editar/<int:id>", methods=['GET','POST'])
@login_required
def editarEquipe(id):

    # Verifica se o usuario é admin
    getUserAcess()
    
    equipe = Equipe.query.get_or_404(id)

    form = EquipeForm(obj=equipe)

    context = {

        'titulo': 'Editar Equipe',
        'form': form

    }

    if form.validate_on_submit():
        equipe.titulo = form.titulo.data
        equipe.departamento_id = form.departamento_id.data
        equipe.lider_id = form.lider_id.data

        db.session.commit()

        return redirect(url_for('listarDepartamentos'))
    
    return render_template('equipes/editar.html', **context)

#   -- DESATIVAR EQUIPE --

@app.route("/equipes/desativar/<int:id>", methods=['POST'])
@login_required
def desativarEquipe(id):

    # Verifica se o usuario é admin
    getUserAcess()

    equipe = Equipe.query.get_or_404(id)

    equipe.ativo = False
    db.session.commit()

    return redirect(url_for('listarDepartamentos'))

#   -- REATIVAR EQUIPE --

@app.route("/equipes/reativar/<int:id>", methods=['POST'])
@login_required
def reativarEquipe(id):

    if current_user.acesso != 'admin':
        abort(403, "Acesso não autorizado")

    equipe = Equipe.query.get_or_404(id)

    equipe.ativo = True
    db.session.commit()

    return redirect(url_for('listarDepartamentos'))

#   -- EXCLUIR EQUIPE --

@app.route("/equipes/deletar/<int:id>", methods=["POST"])
@login_required
def deletarEquipe(id):

    # Verifica se o usuario é admin
    getUserAcess()

    equipe = Equipe.query.get_or_404(id)

    db.session.delete(equipe)
    db.session.commit()

    return redirect(url_for('listarDepartamentos'))

# ------------------------

# -- FILIAIS --

@app.route('/filiais', methods=['GET'])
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

#   -- CRIAR --

@app.route("/filiais/criar", methods=['GET', 'POST'])
@login_required
def criarFilial():

    # Verifica se o usuario é admin
    getUserAcess()

    form = FilialForm()

    context = {

        'titulo': 'Nova Filial',
        'form': form
    }

    if form.validate_on_submit():
        
        form.save()

        return redirect(url_for('listarFiliais'))
    
    return render_template('filiais/criar.html', **context)

#   -- EDITAR --

@app.route("/filial/editar/<int:id>", methods=["GET", "POST"])
@login_required
def editarFilial(id):
    
    # Verifica se o usuario é admin
    getUserAcess()

    filial = Filial.query.get_or_404(id)

    form = FilialForm(obj=filial)

    if form.validate_on_submit():

        cep = int(str(form.cep.data).replace('-', '').strip())

        filial.titulo = form.titulo.data
        filial.tipo = form.tipo.data
        filial.cep = cep
        filial.logradouro = form.logradouro.data
        filial.numero = form.numero.data if form.numero.data != 0 else None
        filial.complemento = form.complemento.data
        filial.bairro = form.bairro.data
        filial.cidade = form.cidade.data
        filial.estado = form.estado.data

        db.session.commit()
        return redirect(url_for('listarFiliais'))

    context = {

        'titulo': 'Editar Filial',
        'form': form

    }


    return render_template('filiais/editar.html', **context)

#   -- DELETAR --

@app.route("/filial/deletar/<int:id>", methods=["POST"])
@login_required
def excluirFilial(id):

    # Verifica se o usuario é admin
    getUserAcess()

    filial = Filial.query.get_or_404(id)

    filial.ativo = False
    db.session.commit()

    return redirect(url_for('listarFiliais'))

@app.route("/filial/reativar/<int:id>", methods=["POST"])
@login_required
def reativarFilial(id):

    # Verifica se o usuario é admin
    getUserAcess()

    filial = Filial.query.get_or_404(id)

    filial.ativo = True
    db.session.commit()

    return redirect(url_for('listarFiliais'))

# -----------------------------------

# -- CARGOS --

@app.route('/cargos', methods=['GET', 'POST'])
@login_required
def cargos():

    # -- CONSULTA --

    # Verifica se o usuario é admin
    getUserAcess()

    cargos = db.session.query(
        Cargo, 
        func.count(HistoricoCargo.id).label("membros")
    ).join(
        HistoricoCargo, Cargo.id == HistoricoCargo.cargo_id
    ).filter(
        HistoricoCargo.ativo == True # Verifica os funcionários ativos nesse cargo
    ).group_by(
        Cargo.id
    ).all()

    if request.method == 'GET':
        pesquisa = request.args.get('pesquisa')

        if pesquisa != None:
            query = query.filter(Cargo.titulo.filter_by(ativo=True).ilike(f"%{pesquisa}%"))

    # -- CADASTRO --

    form = CargoForm()

    if form.validate_on_submit():
        form.save()

        return redirect(url_for('cargos'))

    context = {
        'titulo': 'Cargos',
        'cargos': cargos,
        'form': form
    }

    return render_template('cargos/cargos.html', **context)

# ------------------------------------------

# -- SUGESTOES --

# -- Listar Sugestoes

@app.route('/sugestoes', methods=['GET', 'POST'])
@login_required
def listarSugestoes():

    # Consulta

    # Puxa todas as sugestões que estão ativas até as que não estão com curtidas por meio do OUTER JOIN
    sugestoes = db.session.query(Sugestao, CurtidaSugestao, func.count(CurtidaSugestao.id).label("curtidas")
    ).outerjoin(
        CurtidaSugestao, 
        Sugestao.id == CurtidaSugestao.sugestao_id
    ).filter(
        Sugestao.ativo == True,
        Sugestao.aprovado == True,
    ).group_by(
        Sugestao.id
    ).order_by(
        Sugestao.data_criacao.desc()
    ).all()

    mais_votadas = db.session.query(Sugestao, CurtidaSugestao, func.count(CurtidaSugestao.id).label("curtidas")
    ).outerjoin(
        CurtidaSugestao, 
        Sugestao.id == CurtidaSugestao.sugestao_id
    ).filter(
        Sugestao.ativo == True,
        Sugestao.aprovado == True,
    ).group_by(
        Sugestao.id
    ).order_by(
        func.count(CurtidaSugestao.id).desc()
    ).limit(3).all()

    # Verifica quais curtidas da tabela CurtidaUsuario foram feitas pelo usuário atual (current_user)
    curtidas_usuario = {
        c.sugestao_id for c in db.session.query(
            CurtidaSugestao.sugestao_id
            ).filter_by(funcionario_id=current_user.id
            ).all()
    }

    # CRIA SUGESTÃO

    form = SugestaoForm()

    if form.validate_on_submit():
        sugestao = Sugestao(
            funcionario_id = current_user.id,
            titulo = form.titulo.data,
            descricao = form.descricao.data if form.descricao.data else None,
            categoria = form.categoria.data,
            aprovado = False,
            data_criacao = datetime.now(),
            ultima_modificacao = datetime.now(),
            ativo = True,         
        )

        db.session.add(sugestao)

        db.session.commit()

        return redirect(url_for('listarSugestoes'))

    context = {
        'titulo': 'Sugestões',
        'form': form,
        'sugestoes': sugestoes,
        'mais_votadas': mais_votadas,
        'curtidas_usuario': curtidas_usuario,
    }

    return render_template('sugestoes/listar.html', **context)

# -- Editar Sugestao

@app.route('/sugestoes/<int:id>/editar', methods=['GET', 'POST'])
@login_required
def editarSugestao(id):

    sugestao = Sugestao.query.get_or_404(id)

    # Se o usuário tentar editar pela URL
    if sugestao.funcionario_id != current_user.id and current_user.acesso != "admin":
        abort(403, 'Você não pode editar postagens de outros usuários') 

    form = SugestaoForm(obj=sugestao)

    context = {
        'titulo': 'Editar Sugestão',
        'form': form,
    }

    if form.validate_on_submit():
        sugestao.titulo = form.titulo.data
        sugestao.descricao = form.descricao.data
        sugestao.categoria = form.categoria.data
        sugestao.aprovado = False # Alteração no conteúdo é passivel de moderação novamente
        sugestao.ultima_modificacao = datetime.now()

        db.session.commit()

        return redirect(url_for('listarSugestoes'))

    return render_template('sugestoes/editar.html', **context)

# -- Desativar Sugestao

@app.route('/sugestoes/<int:id>/desativar', methods=['POST'])
@login_required
def desativarSugestao(id):

    sugestao = Sugestao.query.get_or_404(id)

    # se quem acessa não é o autor da sugestao ou não é admin, cancela
    if sugestao.funcionario_id != current_user.id and current_user.acesso != "admin":
        abort(403, "Você não tem permissão para executar essa ação!")

    sugestao.ativo = False
    db.session.commit()

    # Se o administrador desativou, ele deve estar na tela de pendentes
    if current_user.acesso == "admin":
        return redirect(url_for('sugestoesPendentes'))
    else:
        return redirect(url_for('listarSugestoes'))

@app.route('/sugestoes/pendentes', methods=['GET', 'POST'])
@login_required
def sugestoesPendentes():

    getUserAcess()

    sugestoes = db.session.query(Sugestao
    ).filter(
        Sugestao.ativo == True,
        Sugestao.aprovado == False,
    ).order_by(
        Sugestao.data_criacao
    ).all()

    context = {
        'titulo': 'Aprovar Sugestões',
        'sugestoes': sugestoes
    }

    return render_template('sugestoes/pendentes.html', **context)

@app.route('/sugestoes/pendentes/<int:id>/aprovar/', methods=['POST'])
@login_required
def aprovarSugestao(id):

    getUserAcess()

    sugestao = Sugestao.query.get_or_404(id)

    sugestao.aprovado = True
    sugestao.ultima_modificao = datetime.now()
    db.session.commit()

    return redirect(url_for('sugestoesPendentes'))

# -- Curtir Sugestao

@app.route('/sugestoes/<int:id>/curtir', methods=['POST'])
@login_required
def curtirSugestao(id):

    curtida = CurtidaSugestao.query.filter_by(
        funcionario_id=current_user.id,
        sugestao_id = id,
    ).first()

    # Se a pesquisa retornar um resultado, então essa postagem já foi curtida, então fecha a função
    if curtida:
        abort(405, "Essa postagem já foi curtida por você, tente novamente mais tarde")


    curtida = CurtidaSugestao(
        funcionario_id = current_user.id,
        sugestao_id = id,
        data_criacao = datetime.now(),
    )

    db.session.add(curtida)
    db.session.commit()

    return redirect(url_for('listarSugestoes'))

@app.route('/sugestoes/<int:id>/descurtir', methods=['POST'])
@login_required
def descurtirSugestao(id):

    curtida = CurtidaSugestao.query.filter_by(sugestao_id=id, funcionario_id=current_user.id).first_or_404()
    db.session.delete(curtida)
    db.session.commit()

    return redirect(url_for('listarSugestoes'))

# ------------------------------------------

# -- DOCUMENTOS --

# ---- Ver Lista de Documentos ----

@app.route('/documentos/', methods=['GET', 'POST'])
@login_required
def listarDocumentos():

    # Se for usuario comum
    if current_user.acesso == "admin":
        documentos = Documento.query.all()

    else:
        documentos = Documento.query.filter(
            Documento.funcionario_id == current_user.id,
            Documento.ativo == True
        ).order_by(
            Documento.data_criacao
        ).all()

    context = {
        'titulo': 'Documentos',
        'documentos': documentos,

    }

    return render_template('/documentos/listar.html', **context)

# ---- Enviar Documento ----

@app.route('/documentos/enviar', methods=['GET', 'POST'])
@login_required
def enviarDocumento():

    form = DocumentoForm()

    context = {
        'titulo': 'Enviar Documento',
        'form': form,
    }

    if form.validate_on_submit():
        # verifica se o campo de arquivo foi preenchido
        if form.arquivo.data: 
            # Transforme a imagem em um string de caminho
            arquivo_documento = secure_filename(form.arquivo.data.filename)
            # UUID - Cria uma chave unica para o nome do arquivo para evitar duplicidade de nome de arquivo de usuarios
            arquivo_nome = str(uuid.uuid1())+ "_" + arquivo_documento # Concatena o ID com o nome do arquivo

            # cria o caminho do arquivo
            caminho_pasta = os.path.join(current_app.root_path, 'upload', 'documentos', f'{current_user.id}')
            os.makedirs(caminho_pasta, exist_ok=True)
            caminho_completo = os.path.join(caminho_pasta, arquivo_nome)

            arquivo = form.arquivo.data
            arquivo.save(caminho_completo)

        documento = Documento(
            funcionario_id = current_user.id,
            motivo = form.motivo.data,
            tipo = form.tipo_documento.data,
            nome_arquivo = arquivo_documento,
            arquivo = arquivo_nome,
            ativo = True,
            data_criacao = datetime.now(),
            ultima_modificacao = datetime.now()
        )

        db.session.add(documento)
        db.session.commit()
                

        return redirect(url_for('listarDocumentos'))

    return render_template('/documentos/enviar.html', **context)

# ---- Visualizar Documento ----

@app.route('/documentos/ver/<int:func_id>/<filename>')
@login_required
def visualizarDocumento(func_id, filename):

    #verificando se o usuario que entrou na route é o funcionario ou o admin
    if current_user.id != func_id and current_user.acesso != 'admin':
        abort(403, "Você não tem permissão para ver outros arquivos")

    diretorio_funcionario = os.path.join(current_app.config['UPLOAD_FOLDER'], 'documentos', f'{func_id}')
    
    return send_from_directory(diretorio_funcionario, filename)

# ---- Aprovar Documento ----

@app.route('/documentos/<int:id>/aprovar')
@login_required
def aprovarDocumento(id):

    getUserAcess()

    documento = Documento.query.filter(Documento.id == id).first_or_404()

    documento.status = "Aprovado"
    documento.ultima_modificacao = datetime.now()
    documento.motivo_rejeicao = None
    documento.gestor_id = current_user.id # id do admin que aprovou ela
    db.session.commit()

    return redirect(url_for('listarDocumentos'))

# ---- Rejeitar Documento ----

@app.route('/documentos/<int:id>/reprovar', methods=['POST'])
@login_required
def reprovarDocumento(id):

    getUserAcess()

    documento = Documento.query.filter(Documento.id == id).first_or_404()

    documento.status = "Rejeitado"
    documento.ultima_modificacao = datetime.now()
    documento.gestor_id = current_user.id # id do admin que aprovou ela
    documento.motivo_rejeicao = request.form.get("motivo")

    db.session.commit()

    return redirect(url_for('listarDocumentos'))