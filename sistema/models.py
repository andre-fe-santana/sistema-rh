from sistema import db
from datetime import datetime, date
from flask_login import UserMixin # estabelece qual tabela vai ser considerada como Usuarios

# --- FUNCIONARIO ---

class Funcionario(UserMixin, db.Model):
    __tablename__ = 'funcionario'

    id = db.Column(db.Integer, primary_key=True)
    nome_completo = db.Column(db.String(240), nullable=False)
    nome_social = db.Column(db.String(240))
    cpf = db.Column(db.String(14), unique=True, nullable=False)
    cep = db.Column(db.String(9), nullable=False)
    endereco = db.Column(db.Text, nullable=False)

    telfixo = db.Column(db.String(13), nullable=False)
    celular = db.Column(db.String(17), nullable=False)

    matricula = db.Column(db.Integer(), nullable=False)
    email = db.Column(db.String(120), nullable=False, unique=True)
    senha = db.Column(db.String, nullable=False)
    acesso = db.Column(db.String(10), nullable=False)

    genero = db.Column(db.String(16), nullable=False)
    raca = db.Column(db.String(10), nullable=False)

    data_admissao = db.Column(db.Date, nullable=False)
    data_desligamento = db.Column(db.Date)

    status = db.Column(db.String(15), nullable=False)
    ativo = db.Column(db.Boolean(), nullable=False)
    
    contrato_id = db.Column(db.Integer, db.ForeignKey('contrato.id_contrato'), nullable=True)
    setor_id = db.Column(db.Integer, db.ForeignKey('setor.id_setor'), nullable=True)
    filial_id = db.Column(db.Integer, db.ForeignKey('filial.id_filial'), nullable=True)
    equipe_id = db.Column(db.Integer, db.ForeignKey('equipe.id_equipe'), nullable=True)


# --- SALARIO ---

class Salario(db.Model):
    __tablename__ = 'salario'

    id_salario = db.Column(db.Integer, primary_key=True)
    valor_bruto = db.Column(db.Float, nullable=False)
    desconto_irpf = db.Column(db.Float, nullable=False)
    desconto_inss = db.Column(db.Float, nullable=False)
    desconto_vt = db.Column(db.Float, nullable=False)
    desconto_va = db.Column(db.Float, nullable=False)
    desconto_vr = db.Column(db.Float, nullable=False)
    valor_liquido = db.Column(db.Float, nullable=False)
    data_inicio = data_criacao = db.Column(db.Date, nullable=False)
    data_fim = data_criacao = db.Column(db.Date)
    data_criacao = db.Column(db.Date, nullable=False, default=date.today)
    ativo = db.Column(db.Boolean(), nullable=False)
    
    funcionario_id = db.Column(db.Integer, db.ForeignKey('funcionario.id'), nullable=False)

    funcionario = db.relationship('Funcionario', backref='salarios')


# --- BENEFICIOS E OPERADORA ---

class Operadora(db.Model):
    __tablename__ = 'operadora'

    id_operadora = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(64), nullable=False)
    data_criacao = db.Column(db.Date, nullable=False, default=date.today)
    ativo = db.Column(db.Boolean(), nullable=False)

    beneficios = db.relationship('Beneficio', backref='operadora', lazy=True)


class Beneficio(db.Model):
    __tablename__ = 'beneficio' 
    
    id_beneficio = db.Column(db.Integer, primary_key=True)
    tipo = db.Column(db.String(64), nullable=False)
    data_criacao = db.Column(db.Date, nullable=False, default=date.today)
    ativo = db.Column(db.Boolean(), nullable=False)

    operadora_id = db.Column(db.Integer, db.ForeignKey('operadora.id_operadora'), nullable=False)


class HistoricoBeneficio(db.Model):
    __tablename__ = 'historico_beneficio'

    id_historico_beneficio = db.Column(db.Integer, primary_key=True)
    valor = db.Column(db.Float)
    data_inicio = db.Column(db.Date)
    data_fim = db.Column(db.Date)
    ativo = db.Column(db.Boolean, default=True)

    beneficio_id = db.Column(db.Integer, db.ForeignKey('beneficio.id_beneficio'), nullable=False)
    funcionario_id = db.Column(db.Integer, db.ForeignKey('funcionario.id'), nullable=False)

    beneficio = db.relationship('Beneficio', backref='historico_beneficios')
    funcionario = db.relationship('Funcionario', backref='historico_beneficios')


# --- DEPENDENTES ---

class Dependentes(db.Model):
    __tablename__ = 'dependentes'

    id_dependente = db.Column(db.Integer, primary_key=True)
    nome_completo = db.Column(db.String(200), nullable=False)
    cpf = db.Column(db.String(14))
    data_criacao = db.Column(db.Date, nullable=False, default=date.today)
    ativo = db.Column(db.Boolean(), nullable=False)

    funcionario_id = db.Column(db.Integer, db.ForeignKey('funcionario.id'), nullable=False)
    funcionario = db.relationship('Funcionario', backref='dependentes')


# --- CARGO ---

class Cargo(db.Model):
    __tablename__ = 'cargo'

    id_cargo = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(120), nullable=False)
    data_criacao = db.Column(db.Date, nullable=False, default=date.today)
    ativo = db.Column(db.Boolean(), nullable=False)


class HistoricoCargo(db.Model):
    __tablename__ = 'historico_cargo'

    id_historico_cargo = db.Column(db.Integer, primary_key=True)
    data_criacao = db.Column(db.Date, nullable=False, default=date.today)
    data_inicio = db.Column(db.Date, nullable=False)
    data_fim = db.Column(db.Date)
    ativo = db.Column(db.Boolean, default=True)

    cargo_id = db.Column(db.Integer, db.ForeignKey('cargo.id_cargo'), nullable=False)
    funcionario_id = db.Column(db.Integer, db.ForeignKey('funcionario.id'), nullable=False)

    cargo = db.relationship('Cargo', backref='historico_cargos')
    funcionario = db.relationship('Funcionario', backref='historico_cargos')


# --- PONTO ---

class Ponto(db.Model):
    __tablename__ = 'ponto'

    id_ponto = db.Column(db.Integer, primary_key=True)
    data_registro = db.Column(db.DateTime, nullable=False, default=datetime.now)

    funcionario_id = db.Column(db.Integer, db.ForeignKey('funcionario.id'), nullable=False)
    funcionario = db.relationship('Funcionario', backref='pontos')


# --- ORGANOGRAMA ---

class Setor(db.Model):
    __tablename__ = 'setor'
    
    id_setor = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(64), nullable=False)
    data_criacao = db.Column(db.Date, nullable=False, default=date.today)
    ativo = db.Column(db.Boolean(), nullable=False)

    funcionarios = db.relationship('Funcionario', backref='setor', lazy=True)


class Equipe(db.Model):
    __tablename__ = 'equipe'

    id_equipe = db.Column(db.Integer, primary_key=True, autoincrement=True)
    titulo = db.Column(db.String(64), nullable=False)
    data_criacao = db.Column(db.Date, nullable=False, default=date.today)
    ativo = db.Column(db.Boolean(), nullable=False)

    funcionarios = db.relationship('Funcionario', backref='equipe', lazy=True)


class Filial(db.Model):
    __tablename__ = 'filial'

    id_filial = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(64), nullable=False)
    logradouro = db.Column(db.String(120), nullable=False)
    numero = db.Column(db.Integer, nullable=False)
    bairro = db.Column(db.String(64), nullable=False)
    cidade = db.Column(db.String(36), nullable=False)
    estado = db.Column(db.String(36), nullable=False)
    data_criacao = db.Column(db.Date, nullable=False, default=date.today)
    ativo = db.Column(db.Boolean(), nullable=False)

    funcionarios = db.relationship('Funcionario', backref='filial', lazy=True)


# --- CONTRATO ---

class TipoContrato(db.Model):
    __tablename__ = 'tipo_contrato'

    id_tipo = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(120), nullable=False)
    data_criacao = db.Column(db.Date, nullable=False, default=date.today)

    contratos = db.relationship('Contrato', backref='tipo_contrato', lazy=True)


class EmpresaTerceira(db.Model):
    __tablename__ = 'empresa_terceira'

    id_empresa = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(120), nullable=False)
    cnpj = db.Column(db.String(18), nullable=False)
    data_criacao = db.Column(db.Date, nullable=False, default=date.today)
    email = db.Column(db.String(200), nullable=False)
    telfixo = db.Column(db.String(13), nullable=False)
    celular = db.Column(db.String(17), nullable=False)

    contratos = db.relationship('Contrato', backref='empresa_terceira', lazy=True)


class Jornada(db.Model):
    __tablename__ = 'jornada'

    id_jornada = db.Column(db.Integer, primary_key=True)
    hora_inicio = db.Column(db.Time, nullable=False)
    hora_fim = db.Column(db.Time, nullable=False)
    almoco_inicio = db.Column(db.Time)
    almoco_fim = db.Column(db.Time)

    contratos = db.relationship('Contrato', backref='jornada', lazy=True)


class Contrato(db.Model):
    __tablename__ = 'contrato'

    id_contrato = db.Column(db.Integer, primary_key=True)
    data_criacao = db.Column(db.Date, nullable=False, default=date.today)
    ativo = db.Column(db.Boolean(), nullable=False)
    
    tipocontrato_id = db.Column(db.Integer, db.ForeignKey('tipo_contrato.id_tipo'), nullable=True)
    empresaterceira_id = db.Column(db.Integer, db.ForeignKey('empresa_terceira.id_empresa'), nullable=True)
    jornada_id = db.Column(db.Integer, db.ForeignKey('jornada.id_jornada'), nullable=True)

    funcionarios = db.relationship('Funcionario', backref='contrato', lazy=True)