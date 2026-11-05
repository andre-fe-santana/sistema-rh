from sistema import db
from datetime import datetime, date
from flask_login import UserMixin # estabelece qual tabela vai ser considerada como Usuarios

# --- FUNCIONARIO ---

class Funcionario(UserMixin, db.Model):
    __tablename__ = 'funcionario'

    id = db.Column(db.Integer, primary_key=True)
    
    foto_perfil = db.Column(db.String(), default='default.png')
    nome_completo = db.Column(db.String(240), nullable=False)
    genero = db.Column(db.String(16), nullable=False)
    raca = db.Column(db.String(10), nullable=False)
    cpf = db.Column(db.String(14), unique=True, nullable=False)
    
    cep = db.Column(db.String(11))
    logradouro = db.Column(db.String(100))
    numero = db.Column(db.Integer())
    bairro = db.Column(db.String(100))
    cidade = db.Column(db.String(100))
    estado = db.Column(db.String(2))

    telfixo = db.Column(db.String(13))
    celular = db.Column(db.String(17), nullable=False)

    matricula = db.Column(db.Integer(), nullable=False)
    email = db.Column(db.String(120), nullable=False, unique=True)
    senha = db.Column(db.String, nullable=False)
    acesso = db.Column(db.String(10), nullable=False)

    data_admissao = db.Column(db.Date, nullable=False)
    data_desligamento = db.Column(db.Date)

    gestor_id = db.Column(db.Integer, db.ForeignKey('funcionario.id'), nullable=True)
    departamento_id = db.Column(db.Integer, db.ForeignKey('departamento.id'), nullable=True)
    filial_id = db.Column(db.Integer, db.ForeignKey('filial.id'), nullable=True)
    equipe_id = db.Column(db.Integer, db.ForeignKey('equipe.id'), nullable=True)

    ativo = db.Column(db.Boolean(), nullable=False)

    gestor = db.relationship(
        'Funcionario', 
        remote_side=[id], 
        backref=db.backref('subordinados', lazy=True)
    )


# --- SALARIO ---

class Salario(db.Model):
    __tablename__ = 'salario'

    id = db.Column(db.Integer, primary_key=True)

    valor_bruto = db.Column(db.Float, nullable=False)
    desconto_irpf = db.Column(db.Float, nullable=False)
    desconto_inss = db.Column(db.Float, nullable=False)
    desconto_vt = db.Column(db.Float, nullable=False)
    desconto_va_vr = db.Column(db.Float)
    valor_liquido = db.Column(db.Float, nullable=False)

    data_inicio = data_criacao = db.Column(db.Date, nullable=False)
    data_fim = data_criacao = db.Column(db.Date)
    data_criacao = db.Column(db.Date, nullable=False, default=date.today)

# --- BENEFICIOS E OPERADORA ---

class HistoricoBeneficio(db.Model):
    __tablename__ = 'historico_beneficio'

    id = db.Column(db.Integer, primary_key=True)
    beneficio_id = db.Column(db.Integer, db.ForeignKey('beneficio.id'), nullable=False)
    funcionario_id = db.Column(db.Integer, db.ForeignKey('funcionario.id'), nullable=False)
    valor = db.Column(db.Float)
    data_inicio = db.Column(db.Date)
    data_fim = db.Column(db.Date)
    ativo = db.Column(db.Boolean, default=True)

    # RELACIOMANENTOS
    # Um Funcionário pode ter Nenhum ou Mais de Um Beneficio
    beneficio = db.relationship('Beneficio', backref='historico_beneficios')
    # Associar o Benefício ao Funcionário
    funcionario = db.relationship('Funcionario', backref='historico_beneficios')

class Beneficio(db.Model):
    __tablename__ = 'beneficio' 
    
    id = db.Column(db.Integer, primary_key=True)
    tipo = db.Column(db.String(64), nullable=False)
    data_criacao = db.Column(db.Date, nullable=False, default=date.today)
    ativo = db.Column(db.Boolean(), nullable=False)
    operadora_id = db.Column(db.Integer, db.ForeignKey('operadora.id'), nullable=False)

class Operadora(db.Model):
    __tablename__ = 'operadora'

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(64), nullable=False)
    data_criacao = db.Column(db.Date, nullable=False, default=date.today)
    ativo = db.Column(db.Boolean(), nullable=False)

    beneficios = db.relationship('Beneficio', backref='operadora', lazy=True)


# --- CARGO ---

class HistoricoCargo(db.Model):
    __tablename__ = 'historico_cargo'

    id = db.Column(db.Integer, primary_key=True)
    hora_inicio = db.Column(db.Time, nullable=False)
    hora_fim = db.Column(db.Time, nullable=False)
    tipo = db.Column(db.String(50), nullable=False)
    cargo_id = db.Column(db.Integer, db.ForeignKey('cargo.id'), nullable=False)
    funcionario_id = db.Column(db.Integer, db.ForeignKey('funcionario.id'), nullable=False)
    salario_id = db.Column(db.Integer, db.ForeignKey('salario.id'))
    terceira_id = db.Column(db.Integer, db.ForeignKey('empresa_terceira.id'))

    data_criacao = db.Column(db.Date, nullable=False, default=date.today)
    data_inicio = db.Column(db.Date, nullable=False, default=date.today)
    data_fim = db.Column(db.Date)
    
    ativo = db.Column(db.Boolean, default=True)

    # RELACIONAMENTOS 
    # Um Funcionário PODE ocupar MAIS DE UM Cargo durante a carreira
    cargo = db.relationship('Cargo', backref='historico_cargos')
    # Associado ao nome do Cargo
    funcionario = db.relationship('Funcionario', backref='historico_cargos')

class Cargo(db.Model):
    __tablename__ = 'cargo'

    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(120), nullable=False)
    data_criacao = db.Column(db.Date, nullable=False, default=date.today)
    ativo = db.Column(db.Boolean(), nullable=False) 


class EmpresaTerceira(db.Model):
    __tablename__ = 'empresa_terceira'

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(120), nullable=False)
    cnpj = db.Column(db.String(18), nullable=False)
    email = db.Column(db.String(200), nullable=False)
    telfixo = db.Column(db.String(13), nullable=False)
    celular = db.Column(db.String(17), nullable=False)
    data_criacao = db.Column(db.Date, nullable=False, default=date.today)
    ativo = db.Column(db.Boolean, nullable=False, default=True)
    
    historico = db.relationship('HistoricoCargo', backref='empresa_terceira', lazy=True)



# --- PONTO ---

class Ponto(db.Model):
    __tablename__ = 'ponto'

    id = db.Column(db.Integer, primary_key=True)
    funcionario_id = db.Column(db.Integer, db.ForeignKey('funcionario.id'), nullable=False)
    data_registro = db.Column(db.DateTime, nullable=False, default=datetime.now)
    
    #RELACIONAMENTOS
    # Um Ponto é ligado a um Funcionário
    funcionario = db.relationship('Funcionario', backref='ponto', lazy=True)


# --- ORGANOGRAMA ---

class Departamento(db.Model):
    __tablename__ = 'departamento'
    
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(64), nullable=False)
    data_criacao = db.Column(db.Date, nullable=False, default=date.today)
    ativo = db.Column(db.Boolean(), nullable=False)

    # RELACIONAMENTOS
    # Um Departamento possui várias Equipes
    equipes = db.relationship('Equipe', backref='departamento', lazy=True)
    # Um Departamento tem vários Funcionários
    funcionarios = db.relationship('Funcionario', backref='departamento', lazy=True)


class Equipe(db.Model):
    __tablename__ = 'equipe'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    titulo = db.Column(db.String(64), nullable=False)
    departamento_id = db.Column(db.Integer, db.ForeignKey("departamento.id"), nullable=False)
    lider_id = db.Column(db.Integer, db.ForeignKey("funcionario.id"), nullable=True) # Recomendável ser nullable=True para evitar problemas no cadastro inicial
    data_criacao = db.Column(db.Date, nullable=False, default=date.today)
    ativo = db.Column(db.Boolean(), nullable=False)

    lider = db.relationship('Funcionario', foreign_keys=[lider_id], backref='equipes_lideradas')

    funcionarios = db.relationship('Funcionario', foreign_keys=Funcionario.equipe_id, backref='equipe', lazy=True)


class Filial(db.Model):
    __tablename__ = 'filial'

    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(64), nullable=False)
    tipo = db.Column(db.String(64), nullable=False)
    ativo = db.Column(db.Boolean(), nullable=False)
    cep = db.Column(db.Integer, nullable=False)
    logradouro = db.Column(db.String(120), nullable=False)
    numero = db.Column(db.Integer, nullable=False)
    complemento = db.Column(db.Integer)
    bairro = db.Column(db.String(64), nullable=False)
    cidade = db.Column(db.String(36), nullable=False)
    estado = db.Column(db.String(36), nullable=False)
    data_criacao = db.Column(db.Date, nullable=False, default=date.today)

    funcionarios = db.relationship('Funcionario', backref='filial', lazy=True)

# ---- SUGESTOES ------

class Sugestao(db.Model):
    __tablename__ = 'sugestao'

    id = db.Column(db.Integer, primary_key=True)
    funcionario_id = db.Column(db.Integer, db.ForeignKey('funcionario.id'), nullable=False)
    titulo = db.Column(db.String(240), nullable=False)
    descricao = db.Column(db.String(), nullable=False)
    categoria = db.Column(db.String(30), nullable=False)
    aprovado = db.Column (db.Boolean())
    data_criacao = db.Column(db.DateTime(), nullable=False, default=datetime.now())
    ultima_modificacao = db.Column(db.DateTime())
    ativo = db.Column(db.Boolean(), nullable=False)

    funcionario = db.relationship('Funcionario', backref='sugestao', lazy=True)

class CurtidaSugestao(db.Model):
    __tablename__ = 'curtida_sugestao'

    id = db.Column(db.Integer, primary_key=True)
    funcionario_id = db.Column(db.Integer, db.ForeignKey('funcionario.id'), nullable=False)
    sugestao_id = db.Column(db.Integer, db.ForeignKey('sugestao.id'), nullable=False)
    data_criacao = db.Column(db.DateTime(), nullable=False, default=datetime.now())

    funcionario = db.relationship('Funcionario', backref='curtida_sugestao', lazy=True)

# ---- DOCUMENTOS ----

class Documento(db.Model):
    __tablename__ = "documento"

    id = db.Column(db.Integer, primary_key=True)
    funcionario_id = db.Column(db.Integer, db.ForeignKey('funcionario.id'), nullable=False)
    gestor_id = db.Column(db.Integer, db.ForeignKey('funcionario.id'))
    motivo = db.Column(db.String(200), nullable=False)
    tipo = db.Column(db.String(100), nullable=False)
    nome_arquivo = db.Column(db.String())
    arquivo = db.Column(db.String(), nullable=False)
    status = db.Column(db.String(50), nullable=False, default="Em Análise")
    ativo = db.Column(db.Boolean(), nullable=False, default=True)
    data_criacao = db.Column(db.DateTime, nullable=False, default=datetime.now)
    ultima_modificacao = db.Column(db.DateTime)
    motivo_rejeicao = db.Column(db.String(200))

    funcionario = db.relationship(
        'Funcionario',
        foreign_keys=[funcionario_id],
        backref=db.backref('documentos_enviados', lazy=True)
    )

    aprovador = db.relationship(
        'Funcionario', 
        foreign_keys=[gestor_id],
        backref=db.backref('documentos_aprovados', lazy=True)  # Nome único para evitar o conflito de duplicidade
    )
