from sistema import db
from datetime import datetime, date

class Funcionario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome_completo = db.Column(db.String(240), nullable=False) # nulbable = False (NOT NULL)
    email = db.Column(db.String(120), nullable=False, unique=True)
    nome_social = db.Column(db.String(240))
    genero = db.Column(db.String(16), nullable=False)
    raca = db.Column(db.String(10), nullable=False)
    cpf = db.Column(db.String(14), unique=True, nullable=False)
    data_admissao = db.Column(db.Date, nullable=False)
    data_desligamento = db.Column(db.Date)
    pis_pasep = db.Column(db.String(13), unique=True, nullable=False )
    cep = db.Column(db.String(9), nullable=False)
    endereco = db.Column(db.String(), nullable=False)
    telfixo = db.Column(db.String(13), nullable=False)
    celular = db.Column(db.String(17), nullable=False)
    acesso = db.Column(db.String(10), nullable=False)
    status = db.Column(db.String(15), nullable=False)


# SALARIO

class Salario (db.Model):
    id_salario = db.Column(db.Integer, primary_key = True)
    valor_bruto = db.Column(db.Float, nullable=False)
    desconto_fgts = db.Column(db.Float, nullable=False)
    desconto_irpf = db.Column(db.Float, nullable=False)
    valor_liquido = db.Column(db.Float, nullable=False)
    data_criacao = db.Column(db.Date, nullable=False, default=date.today())
    data_criacao = db.Column(db.Date)

# BENEFICIOS

class HistoricoBeneficio (db.Model):
    id_historico_cargo = db.Column(db.Integer, primary_key = True)
    valor = db.Column(db.Float)
    data_inicio = db.Column(db.Date)
    data_fim = db.Column(db.Date)
    ativo = db.Column(db.Boolean)

class Beneficio (db.Model):
    id_beneficio = db.Column(db.Integer, primary_key = True)
    tipo = db.Column(db.String(64))
    data_criacao = db.Column(db.Date, nullable=False, default=date.today())
    status = db.Column(db.String(16))

class Operadora (db.Model):
    id_operadora = db.Column(db.Integer, primary_key = True)
    nome = db.Column(db.String(64))
    data_criacao = db.Column(db.Date, nullable=False, default=date.today())
    status = db.Column(db.String(16))

class Dependentes (db.Model):
    id_dependente = db.Column(db.Integer, primary_key = True)
    nome_completo = db.Column(db.String(200))
    cpf = db.Column(db.String(16))
    cpf = db.Column(db.String(64))
    data_criacao = db.Column(db.Date, nullable=False, default=date.today())
    status = db.Column(db.String(16))

# CARGO

class HistoricoCargo (db.Model):
    id_historico_cargo = db.Column(db.Integer, primary_key = True)
    data_criacao = db.Column(db.Date, nullable=False, default=date.today())
    data_fim = db.Column(db.Date)
    status = db.Column(db.String(12))

class Cargo (db.Model):
    id_cargo = db.Column(db.Integer, primary_key = True)
    titulo = db.Column(db.String(120), nullable=False)
    data_criacao = db.Column(db.Date, nullable=False, default=date.today())
    status = db.Column(db.String(15), nullable=False)

# PONTO

class Ponto (db.Model):
    id_ponto = db.Column(db.Integer, primary_key = True)
    data_registro = db.Column(db.Date, nullable=False, default=datetime.now())

# ORGANOGRAMA

class Setor (db.Model):
    id_setor = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(64), nullable=False)
    data_criacao = db.Column(db.Date, nullable=False, default=date.today())
    status = db.Column(db.String(10), nullable=False)

class Equipe (db.Model):
    id_setor = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(64), nullable=False)
    data_criacao = db.Column(db.Date, nullable=False, default=date.today())
    status = db.Column(db.String(10), nullable=False)

class Filial (db.Model):
    id_filial = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(64), nullable=False)
    logradouro = db.Column(db.String(120), nullable=False)
    numero = db.Column(db.Integer, nullable=False)
    bairro = db.Column(db.String(64), nullable=False)
    cidade = db.Column(db.String(36), nullable=False)
    estado = db.Column(db.String(36), nullable=False)
    data_criacao = db.Column(db.Date, nullable=False, default=date.today())
    status = db.Column(db.String(10), nullable=False)

# CONTRATO

class Contrato(db.Model):
    id_contrato = db.Column(db.Integer, primary_key=True)
    data_criacao = db.Column(db.Date, nullable=False, default=date.today())
    status = db.Column(db.String(10), nullable=False)

class TipoContrato (db.Model):
    id_tipo = db.Column(db.Integer, primary_key=True)
    titulo = db.Column (db.String(120), nullable=False)
    data_criacao = db.Column(db.Date, nullable=False, default=date.today())

class EmpresaTerceira (db.Model):
    id_empresa = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(120), nullable=False)
    cnpj = db.Column(db.String(18), nullable=False)
    data_criacao = db.Column(db.Date, nullable=False, default=date.today())
    email = db.Column(db.String(200), nullable=False)
    telfixo = db.Column(db.String(13), nullable=False)
    celular = db.Column(db.String(17), nullable=False)

class Jornada (db.Model):
    id_jornada = db.Column(db.Integer, primary_key=True)
    hora_inicio = db.Column(db.Time, nullable=False)
    hora_fim = db.Column(db.Time, nullable=False)
    almoco_inicio = db.Column(db.Time, nullable=False)
    almoco_fim = db.Column(db.Time, nullable=False)
