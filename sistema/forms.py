from flask_wtf import FlaskForm
from wtforms import StringField, IntegerField, DecimalField, DateField, SelectField, FileField, PasswordField, SubmitField, TextAreaField, TelField, TimeField # quais campos serão usados no formulario
from wtforms.validators import DataRequired, Email, Length, NumberRange
from datetime import date, datetime, time
import random
import hashlib # criptografia de informacoes sensiveis

from sistema import db
from sistema.models import *

def hash(txt):
    hash_obj = hashlib.sha256(txt.encode('utf-8'))
    return hash_obj.hexdigest()

class FuncionarioForm(FlaskForm):

    nome_completo = StringField('Nome Completo*', 
        render_kw={"placeholder": "Insira o nome completo do funcionário"},
        validators=[
            DataRequired(),
            Length(min=3)
        ])
    
    nome_social = StringField('Nome Social')

    cpf = StringField('CPF*', 
    render_kw={'placeholder': '000.000.000-00'},
    validators=[
        DataRequired(),
        Length(min=9, max=14)
    ])

    cep = StringField('CEP*', 
    render_kw={'placeholder': '99999-999'},
    validators=[
        DataRequired(),
        Length(min=8, max=11)
    ])

    logradouro = StringField(
    'Logradouro*',
    render_kw={'placeholder': 'Rua, Avenida, Estrada...'},
    validators=[
        DataRequired(),
        Length(max=100)
        ]
    )

    numero = IntegerField(
    'Numero',
    render_kw={'placeholder': 'Ex: 55'},
    validators=[
        NumberRange(min = 0, max=99999)
        ]
    )

    bairro = StringField(
    'Bairro*',
    render_kw={'placeholder': 'Bairro'},
    validators=[
        DataRequired(),
        Length(max=150)
        ]
    )

    cidade = StringField(
    'Cidade*',
    render_kw={'placeholder': 'Cidade'},
    validators=[
        DataRequired(),
        Length(max=150)
        ]
    )

    estado = StringField(
    'Estado*',
    render_kw={'placeholder': 'Estado'},
    validators=[
        DataRequired(),
        Length(max=100)
        ]
    )

    telfixo = TelField ('Telefone Fixo*', 
        render_kw={'placeholder': '(99)9999-9999'},
        validators=[
        DataRequired(),
        Length(min=10, max=13)
    ])

    celular = TelField ('Celular*', 
        render_kw={'placeholder': '(99)99999-9999'},
        validators=[
        DataRequired(),
        Length(min=11, max=17)
    ])

    # MATRICULA

    email = StringField('E-mail*', 
        render_kw={"placeholder": "email@exemplo.com"},
        validators=[
            DataRequired(),
            Email(),
        ])
    
    senha = StringField('Senha*', 
        render_kw={"placeholder": "Nome + Três Primeiros Dígitos do CPF"},
        validators=[
            DataRequired(),
        ])
    
    acesso = SelectField('Acesso*',
    choices=[('comum', 'comum'), ('admin', 'admin')], 
    validators=[DataRequired()]
    )
    
    genero = SelectField('Gênero*', 
        choices=[('', '-- Gênero --'), ('masculino', 'Masculino'), ('feminino', 'Feminino'), ('nao-binario', 'Não-Binário')],
        validators=[DataRequired()]
        )
    
    raca = SelectField('Raça*', 
        choices=[('', '-- Raça --'), ('branco', 'Branco'), ('pardo', 'Pardo'), ('preto', 'Preto'), ('amarela', 'Amarela'), ('indigena', 'Indiígena')],
        validators=[DataRequired()]
        )

    
    data_admissao = DateField('Data de Admissão*', 
        default=date.today,
        validators=[DataRequired()]
        )

    contrato_id = SelectField('Contrato*', coerce=int, validators=[DataRequired()])    
    setor_id = SelectField('Setor*', coerce=int, validators=[DataRequired()])
    filial_id = SelectField('Filial*', coerce=int, validators=[DataRequired()])
    equipe_id = SelectField('Equipe*', coerce=int, validators=[DataRequired()])
    
    submit = SubmitField('Criar Funcionário')

    #Popula os selects com as opções no banco de dados
    def __init__(self, *args, **kwargs):
        super(FuncionarioForm, self).__init__(*args, **kwargs)

        self.contrato_id.choices = [(s.id_contrato, s.tipocontrato_id) for s in Contrato.query.filter_by(ativo=True).all()]
        self.setor_id.choices = [(s.id_setor, s.nome) for s in Setor.query.filter_by(ativo=True).all()]
        self.filial_id.choices = [(f.id_filial, f.titulo) for f in Filial.query.filter_by(ativo=True).all()]
        self.equipe_id.choices = [(e.id_equipe, e.titulo) for e in Equipe.query.filter_by(ativo=True).all()]

    def save(self):
        
        funcionario = Funcionario (

            nome_completo = self.nome_completo.data,
            nome_social = self.nome_social.data,
            cpf = self.cpf.data,
            cep = self.cep.data,
            endereco = f"{self.logradouro.data}, {self.numero.data} - {self.bairro.data} - {self.cidade.data} {self.estado.data}",
            telfixo = self.telfixo.data,
            celular = self.celular.data,
            matricula = random.randint(00000, 99999),
            email = self.email.data,
            senha = hash(self.senha.data),
            acesso = self.acesso.data,
            genero = self.genero.data,
            raca = self.raca.data,
            data_admissao = self.data_admissao.data,
            status = 'ativo',
            ativo = True,
            contrato_id = self.contrato_id.data,
            setor_id = self.setor_id.data,
            filial_id = self.filial_id.data,
            equipe_id = self.equipe_id.data

        )

        db.session.add(funcionario)
        db.session.commit()

# -- SALARIO  --

class SalarioForm(FlaskForm):

    valor_bruto =  DecimalField(
        'Valor Bruto*',
        render_kw={"placeholder", "R$"},
        validators=[
            DataRequired(),
            Length(max=6)
        ]
    )

    desconto_irpf =  DecimalField(
        'Desconto IRPF* (%)',
        render_kw={"placeholder", "Ex: 8%"},
        validators=[
            DataRequired(),
            Length(max=2)
        ]
    )

    desconto_inss =  DecimalField(
        'Desconto INSS* (%)',
        render_kw={"placeholder", "7,5%"},
        validators=[
            DataRequired(),
            NumberRange(min=0, max=10000)
        ]
    )

    desconto_vt =  DecimalField(
        'Desconto Vale Transporte* (%)',
        render_kw={"placeholder", "6%"},
        validators=[
            DataRequired(),
            NumberRange(min=0, max=10000)
        ]
    )

    desconto_va =  DecimalField(
        'Desconto Vale Alimentação* (%)',
        render_kw={"placeholder", "4%"},
        validators=[
            DataRequired(),
            NumberRange(min=0, max=10000)
        ]
    )

    desconto_vr =  DecimalField(
        'Desconto Vale Refeição* (%)',
        render_kw={"placeholder", "3%"},
        validators=[
            DataRequired(),
            NumberRange(min=0, max=10000)
        ]
    )

    valor_liquido =  DecimalField(
        'Valor Final* (%)',
        render_kw={"placeholder", "R$"},
        validators=[
            DataRequired(),
            NumberRange(min=1, max=100000)
        ]
    )

    data_inicio = DateField(
        'Data de Início',
        validators=[
            DataRequired()
        ]
    )

    funcionario_id = SelectField('Funcionario*', coerce=int, validators=[DataRequired()])    
    
    submit = SubmitField('Criar Salário')

    #Popula os selects com as opções no banco de dados
    def __init__(self, *args, **kwargs):
        super(SalarioForm, self).__init__(*args, **kwargs)

        self.funcionario_id.choices = [(f.id, f.nome_completo) for f in Funcionario.query.filter_by(status='ativo').all()]

    def save(self):

        salario = Salario (

            valor_bruto = self.valor_bruto.data,
            desconto_irpf = self.desconto_irpf.data,
            desconto_inss = self.desconto_inss.data,
            desconto_vt = self.desconto_vt.data,
            desconto_va = self.desconto_va.data,
            desconto_vr = self.desconto_vr.data,
            valor_liquido = self.valor_liquido.data,
            data_inicio = self.data_inicio.data,
            data_criacao = date.today(),
            ativo = True,
            funcionario_id = self.funcionario_id.data,

        )

        db.session.add(salario)
        db.session.commit

# -- BENEFICIOS --

class OperadoraForm (FlaskForm):
    
    nome = StringField(
        'Operadora do Benefício',
        validators=[
            DataRequired()
        ]
    )

    submit = SubmitField('Cadastrar Benefício')

    def save(self):

        operadora = Operadora(

            nome = self.nome.data,
            data_criacao = date.today(),
            ativo = True,

        )
    
        db.session.add(operadora)
        db.session.commit()

class BeneficioForm (FlaskForm):

    tipo = SelectField(
        'Tipo do Benefício',
        choices=[('', '-- Tipo --'), ('vt', 'Vale Transporte'), ('va', 'Vale Alimentação'), ('vr', 'Vale Refeição')],
        validators=[
            DataRequired()
        ]
    )

    operadora_id = SelectField('Operadora*', coerce=int, validators=[DataRequired()])

    submit = SubmitField('Cadastrar Benefício')

    def __init__(self, *args, **kwargs):
        super(SalarioForm, self).__init__(*args, **kwargs)

        self.operadora_id.choices = [(o.id_operadora, o.nome_completo) for o in Operadora.query.filter_by(status='ativo').all()]

    def save(self):

        beneficio = Beneficio (

            tipo = self.tipo.data,
            data_criacao = date.today(),
            ativo = True,
            operadora_id = self.operadora_id.data

        )

        db.session.add(beneficio)
        db.session.commit()

class HistoricoBeneficioForm(FlaskForm):

    valor = DecimalField(
        'Valor do Benefício*',
        render_kw={'placeholder': '600,00'},
        validators=[
            NumberRange(min=1, max=10000)
        ]
    )

    data_inicio = DateField(
        'Data de Início*',
        validators=[
            DataRequired()    
        ]
    )

    # FKs

    beneficio_id = SelectField(
        'Benefício*',
        coerce=int,
        validators=[
            DataRequired()
        ]
    )

    funcionario_id = SelectField(
        'Funcionário*',
        coerce=int,
        validators=[
            DataRequired()
        ]
    )

    submit = SubmitField('Cadastrar Benefício')

    def __init__(self, *args, **kwargs):
        super(HistoricoBeneficioForm, self).__init__(*args, **kwargs)

        self.beneficio_id.choices = [(b.id_beneficio, b.tipo) for b in Beneficio.query.filter_by(ativo=True).all()]
        self.funcionario_id.choices = [(f.id, f.nome_completo) for f in Funcionario.query.filter_by(ativo=True).all()]
    
    def save(self):

        historico = HistoricoBeneficio (

            valor = self.valor.data,
            data_inicio = self.data_inicio.data,
            ativo = True,
            beneficio_id = self.beneficio_id.data,
            funcionario_id = self.funcionario_id.data

        )

        db.session.add(historico)
        db.session.commit()

# -- DEPENDENTES --

class DependenteForm(FlaskForm):

    nome_completo = StringField(
    'Nome Completo*',
    validators=[
        DataRequired(),
        Length(max=200)
        ]
    )

    cpf = StringField('CPF*', 
        render_kw={'placeholder': '000.000.000-00'},
        validators=[
            DataRequired(),
            Length(min=9, max=14)
        ])
    

    funcionario_id = SelectField('Funcionario*', coerce=int, validators=[DataRequired()])    
    
    submit = SubmitField('Cadastrar Dependente')

    #Popula os selects com as opções no banco de dados
    def __init__(self, *args, **kwargs):
        super(SalarioForm, self).__init__(*args, **kwargs)

        self.funcionario_id.choices = [(f.id, f.nome_completo) for f in Funcionario.query.filter_by(status='ativo').all()]

    def save(self):
        
        dependente = Dependentes(

            nome_completo = self.nome_completo.data,
            cpf = self.cpf.data,
            data_criacao = date.today(),
            ativo = True    

        )

        db.session.add(dependente)
        db.session.commit()

# -- CARGO --

class HistoricoCargo(FlaskForm):
    
    data_inicio = DateField(
        'Data de Início*',
        validators=[
            DataRequired()
        ]
    )

    cargo_id = SelectField(
        'Cargo Designado*',
        coerce=int,
        validators=[
            DataRequired()
        ]
    )

    funcionario_id = SelectField(
        'Cargo Designado*',
        coerce=int,
        validators=[
            DataRequired()
        ]
    )

    submit = SubmitField('Atribuir Cargo')

    def __init__(self, *args, **kwargs):
        super(HistoricoBeneficioForm, self).__init__(*args, **kwargs)

        self.cargo_id.choices = [(c.id_cargo, c.titulo) for c in Cargo.query.filter_by(ativo=True).all()]
        self.funcionario_id.choices = [(f.id, f.nome_completo) for f in Funcionario.query.filter_by(ativo=True).all()]

    def save(self):

        historico_cargo = HistoricoCargo (

            data_criacao = date.today(),
            data_inicio = self.data_inicio.data,
            data_fim = self.data_fim.data,
            ativo = True,
            cargo_id = self.cargo_id.data,
            funcionario_id = self.funcionario_id.data,

        )
        
        db.session.add(historico_cargo)
        db.session.commit()

class CargoForm(FlaskForm):

    titulo = StringField(
    'Título do Cargo*',
    validators=[
        DataRequired(),
        Length(max=100)
        ]
    )

    submit = SubmitField('Cadastrar Cargo')

    def save(self):

        cargo = Cargo (

            titulo = self.titulo.data,
            data_criacao = date.today(),
            ativo = True

        )

        db.session.add(cargo)
        db.session.commit() 

# CRIAR O FORM DE HISTORICO DE CARGO

# -- ORGANOGRAMA --

class SetorForm(FlaskForm):

    nome = StringField(
    'Nome do Setor*',
    validators=[
        DataRequired(),
        Length(max=100)
        ]
    )

    submit = SubmitField('Novo Setor')

    def save(self):

        setor = Setor(

            nome = self.nome.data,
            data_criacao = date.today(),
            ativo = True

        )

        db.session.add(setor)
        db.session.commit()

class EquipeForm(FlaskForm):

    nome = StringField(
    'Nome da Equipe*',
    validators=[
        DataRequired(),
        Length(max=100)
        ]
    )

    submit = SubmitField('Cadastrar Equipe')

    def save(self):
        equipe = Equipe (

            titulo = self.nome.data,
            data_criacao = date.today(),
            ativo = True,
        
        )

        db.session.add(equipe)
        db.session.commit()

class FilialForm(FlaskForm):

    titulo = StringField(
    'Título da Filial*',
    render_kw={'placeholder': 'Título'},
    validators=[
        DataRequired(),
        Length(max=200)
        ]
    )

    cep = StringField(
        'CEP*', 
        render_kw={'placeholder': 'XXXXX-XXX'},
        validators=[
            DataRequired(),
            Length(min=8, max=11)
    ])

    logradouro = StringField(
    'Logradouro*',
    render_kw={'placeholder': 'Rua, Avenida, Estrada...'},
    validators=[
        DataRequired(),
        Length(max=100)
        ]
    )

    numero = IntegerField(
    'Numero',
    render_kw={'placeholder': 'Ex: 55'},
    validators=[
        NumberRange(min=0, max=99999)
        ]
    )

    bairro = StringField(
    'Bairro*',
    render_kw={'placeholder': 'Ex: Centro'},
    validators=[
        DataRequired(),
        Length(min=1, max=100)
        ]
    )

    cidade = StringField(
    'Cidade*',
    render_kw={'placeholder': 'Ex: Rio de Janeiro'},
    validators=[
        DataRequired(),
        Length(max=150)
        ]
    )

    estado = StringField(
    'Estado*',
    render_kw={'placeholder': 'Ex: RJ'},
    validators=[
        DataRequired(),
        Length(max=100)
        ]
    )

    submit = SubmitField('Cadastrar Filial')


    def save(self):

        filial = Filial (

            titulo = self.titulo.data,
            logradouro = self.logradouro.data,
            numero = self.numero.data,
            bairro = self.bairro.data,
            cidade = self.cidade.data,
            estado = self.estado.data,
            data_criacao = date.today(),
            ativo = True,

        )

        db.session.add(filial)
        db.session.commit()

# -- CONTRATO --

class ContratoForm(FlaskForm):

    tipocontrato_id = SelectField(
        'Tipo*',
        coerce=int,
        validators=[
            DataRequired()
        ]
    )

    empresaterceira_id = SelectField(
        'Empresa Responsável (Opcional)',
        coerce=int
    )

    jornada_id = SelectField(
        'Jornada de Trabalho*',
        coerce=int,
        validators=[
            DataRequired()
        ]
    )

    submit = SubmitField('Gerar Contrato')

    def __init__(self, *args, **kwargs):
        super(ContratoForm, self).__init__(*args, **kwargs)

        self.tipocontrato_id.choices = [
            (t.id_tipo, t.titulo) 
            for t in TipoContrato.query.all()
            ] # (1, "CLT")

        self.empresaterceira_id.choices = [(0, 'Interno')] + [(e.id_empresa, f"{e.nome} ({e.cnpj})") for e in EmpresaTerceira.query.all()] # (1, "Empresa (123.132345-12)")

        self.jornada_id.choices = [
            (j.id_jornada, f"{j.hora_inicio.strftime('%H:%M')} - {j.hora_fim.strftime('%H:%M')}") 
            for j in Jornada.query.all()
            ] # (1, "08:00 - 12:00")

    def save(self):

        contrato = Contrato (

            data_criacao = date.today(),
            tipocontrato_id = self.tipocontrato_id.data,
            empresaterceira_id = self.empresaterceira_id.data,
            jornada_id = self.jornada_id.data,
            ativo = True

        )

        print(contrato)

        db.session.add(contrato)
        db.session.commit()

class TipoContratoForm(FlaskForm):
    
    titulo = StringField(
    'Tipo*',
    render_kw={'placeholder': 'Título'},
    validators=[
        DataRequired(),
        Length(max=100)
        ]
    )
    
    submit = SubmitField('Cadastrar Tipo')

    def save(self):

        tipocontrato = TipoContrato (

            titulo = self.titulo.data,
            data_criacao = date.today(),

        )

        db.session.add(tipocontrato)
        db.session.commit()

class EmpresaTerceiraForm (FlaskForm):
    
    nome_fantasia = StringField(
    'Nome Fantasia*',
    render_kw={'placeholder': 'Título'},
    validators=[
        DataRequired(),
        Length(max=120)
        ]
    )

    cnpj = StringField(
    'CNPJ*',
    render_kw={'placeholder': 'XX.XXX.XXX/XXXX-XX'},
    validators=[
        DataRequired(),
        Length(min=14, max=18)
        ]
    )

    email = StringField(
        'Email*',
        render_kw={'placeholder': 'exemplo@gmail.com'},
        validators=[
        DataRequired(),
        Email()
        ]
    )

    telfixo = TelField ('Telefone Fixo*', 
    render_kw={'placeholder': '(99)9999-9999'},
    validators=[
    DataRequired(),
    Length(min=10, max=13)
    ])

    celular = TelField ('Celular*', 
        render_kw={'placeholder': '(99)99999-9999'},
        validators=[
        DataRequired(),
        Length(min=11, max=17)
    ])


    submit = SubmitField('Cadastrar Empresa')

    def save(self):

        empresa_terceira = EmpresaTerceira (

            nome = self.nome.data,
            cnpj = self.cnpj.data,
            data_criacao = date.today,
            email = self.email.data,

        )

        db.session.add(empresa_terceira)
        db.session.commit()
            
class JornadaForm (FlaskForm):

    hora_inicio = TimeField(
        'Início*',
        validators=[
            DataRequired()
        ]
    )

    hora_fim = TimeField(
        'Término*',
        validators=[
            DataRequired()
        ]
    )

    hora_inicio = TimeField(
        'Ida ao Almoço*',
        validators=[
            DataRequired()
        ]
    )
    hora_inicio = TimeField(
        'Volta do Almoço*',
        validators=[
            DataRequired()
        ]
    )

    submit = SubmitField('Cadastrar Jornada')

    def save(self):

        jornada = Jornada (

            hora_inicio = self.hora_inicio.data,
            hora_fim = self.hora_fim.data,
            almoco_inicio = self.almoco_inicio.data,
            almoco_fim = self.almoco_fim.data,

        )

        db.session.add(jornada)
        db.session.commit()

class PontoForm (FlaskForm):

    submit = SubmitField('Registar Ponto')
    
    def save(self):

        ponto = Ponto (

            data_registro = datetime.now(),
            funcionario_id = 1, # trocar isso depois

        )

        db.session.add(ponto)
        db.session.commit()
    

    



 
    



    

    


