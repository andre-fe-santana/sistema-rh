from flask import current_app
from flask_wtf import FlaskForm
from wtforms import StringField, IntegerField, DecimalField, DateField, SelectField, SubmitField, TelField, TimeField, FileField, TextAreaField
from wtforms.validators import DataRequired, Email, Length, NumberRange, Optional, EqualTo
from datetime import date
import random
import hashlib
from werkzeug.utils import secure_filename # criptografa o nome do arquivo para o banco de dados
import uuid as uuid
import os # gerenciamento de arquivos dentro do sistema

from sistema import db
from sistema.models import *

def hash(txt):
    hash_obj = hashlib.sha256(txt.encode('utf-8'))
    return hash_obj.hexdigest()


# --- FUNCIONÁRIO ---

class FuncionarioForm(FlaskForm):

    foto_perfil = FileField('Foto de Perfil',
        render_kw={'placeholder':'Foto de Perfil'})

    nome_completo = StringField('Nome Completo*', 
        render_kw={"placeholder": "Insira o nome completo do funcionário"},
        validators=[DataRequired(), Length(min=3)])
    
    cpf = StringField('CPF*', 
        render_kw={'placeholder': '000.000.000-00'},
        validators=[DataRequired(), Length(min=9, max=14)])
    
    genero = SelectField('Gênero*', 
        choices=[
        ('', '-- Gênero --'), 
        ('Homem-Cis', 'Homem-Cis'), 
        ('Homem-Trans', 'Homem-Trans'), 
        ('Mulher-Cis', 'Mulher-Cis'), 
        ('Mulher-Trans', 'Mulher-Trans'), 
        ('Agênero', 'Agênero'), 
        ('Gênero-Fluido', 'Gênero-Fluido'), 
        ('Bigênero', 'Bigênero'), 
        ('Queer', 'Queer'), 
        ('Não-Binário', 'Não-Binário')
    ], validators=[DataRequired()])
    
    raca = SelectField('Raça*', 
        choices=[('', '-- Raça --'), ('Branco', 'Branco'), ('Pardo', 'Pardo'), ('Preto', 'Preto'), ('Amarelo', 'Amarelo'), ('Indígena', 'Indígena')],
        validators=[DataRequired()])
    
    # -- ENDERECO -- 

    cep = StringField('CEP*', 
        render_kw={'placeholder': '99999-999'},
        validators=[DataRequired(), Length(min=8, max=11)])

    logradouro = StringField('Logradouro*',
        render_kw={'placeholder': 'Rua, Avenida, Estrada...'},
        validators=[DataRequired(), Length(max=100)])

    numero = IntegerField('Número',
        render_kw={'placeholder': 'Ex: 55'},
        validators=[Optional(), NumberRange(min=0, max=99999)])

    bairro = StringField('Bairro*',
        render_kw={'placeholder': 'Bairro'},
        validators=[DataRequired(), Length(max=150)])

    cidade = StringField('Cidade*',
        render_kw={'placeholder': 'Cidade'},
        validators=[DataRequired(), Length(max=150)])

    estado = StringField('Estado*',
        render_kw={'placeholder': 'Estado'},
        validators=[DataRequired(), Length(max=100)])

    # -- CONTATO --

    telfixo = TelField('Telefone Fixo*', 
        render_kw={'placeholder': '(99)9999-9999'},
        validators=[Length(min=10, max=14)])

    celular = TelField('Celular*', 
        render_kw={'placeholder': '(99)99999-9999'},
        validators=[DataRequired(), Length(min=11, max=17)])

    # -- CONTA --

    email = StringField('E-mail*', 
        render_kw={"placeholder": "email@exemplo.com"},
        validators=[DataRequired(), Email()])
    
    senha = StringField('Senha*', 
        render_kw={"placeholder": "Clique no botão ao lado para gerar a senha"},
        validators=[DataRequired()])
    
    confirmar_senha = StringField('Confirme a Senha', 
        validators=[EqualTo('senha', message='As senhas devem ser iguais')])
    
    acesso = SelectField('Acesso*',
        choices=[('comum', 'Comum'), ('admin', 'Admin')], 
        validators=[DataRequired()])
    

    data_admissao = DateField('Data de Admissão*', 
        default=date.today,
        validators=[DataRequired()])

    # -- EQUIPE, OCUPAÇÃO E FILIAL -- 

    gestor_id = SelectField('Gestor Direto', coerce=int, validators=[Optional()])

    hora_inicio = TimeField('Início do Expediente*', validators=[DataRequired()])
    
    hora_fim = TimeField('Término do Expediente*', validators=[DataRequired()])

    tipo_contrato = SelectField('Tipo*', choices=[('CLT', 'CLT'), ('PJ', 'PJ')], validators=[DataRequired()])
    
    empresa_terceira = SelectField('Empresa Terceira*',
        choices=[(None, 'Nenhum'), ('Empresa 1', 'Empresa 1'), ('Empresa 2', 'Empresa 2')])

    departamento_id = SelectField('Departamento*', coerce=int, validators=[DataRequired()])

    filial_id = SelectField('Filial*', coerce=int, validators=[DataRequired()])

    equipe_id = SelectField('Equipe*', coerce=int, validators=[DataRequired()])

    cargo_id = SelectField('Cargo*', coerce=int, validators=[DataRequired()])
    
    # -- SALÁRIO --

    valor_bruto = DecimalField('Valor Bruto*', 
        render_kw={"placeholder": "1621,00"}, 
        validators=[DataRequired()])
    
    desconto_irpf = DecimalField('IRPF*', 
        render_kw={"placeholder": "Ex: 2%"}, 
        validators=[DataRequired()])
    
    desconto_inss = DecimalField('INSS*', 
        render_kw={"placeholder": "Ex: 7,5%"}, 
        validators=[DataRequired()])
    
    desconto_vt = DecimalField('Vale Transporte*', 
        render_kw={"placeholder": "Ex: 6%"})
    
    desconto_va_vr = DecimalField('VA/VR', 
        render_kw={"placeholder": "Ex: 5%"}, 
        validators=[Optional()])
    
    valor_liquido = DecimalField('Valor Líquido*', 
        render_kw={"placeholder": "Informe os valores acima para calcular", "readonly" : "True"}, 
        validators=[DataRequired()])
    

    submit = SubmitField('Criar Funcionário')



    def __init__(self, *args, **kwargs):
        super(FuncionarioForm, self).__init__(*args, **kwargs)

        self.gestor_id.choices = [(0, 'Nenhum (Gestor)')] + [(g.id, g.nome_completo) for g in Funcionario.query.filter_by(ativo=True).all()]
        


        self.departamento_id.choices = [(d.id, d.nome) for d in Departamento.query.filter_by(ativo=True).all()]
        
        self.filial_id.choices = [(f.id, f.titulo) for f in Filial.query.filter_by(ativo=True).all()]
        
        self.equipe_id.choices = [(e.id, f"{e.titulo} ({e.departamento.nome})") for e in Equipe.query.filter_by(ativo=True).all()]

        self.cargo_id.choices = [(c.id, f"{c.titulo}") for c in Cargo.query.filter_by(ativo=True).all()]

    def save(self):

        # verifica se o campo de perfil foi preenchido
        if self.foto_perfil.data: 
            # Transforme a imagem em um string de caminho
            arquivo_imagem = secure_filename(self.foto_perfil.data.filename)
            # UUID - Cria uma chave unica para o nome do arquivo para evitar duplicidade de nome de arquivo de usuarios
            nome_imagem = str(uuid.uuid1())+ "_" + arquivo_imagem # Concatena o ID com o nome do arquivo

            # cria o caminho do arquivo
            caminho_pasta = os.path.join(current_app.root_path, 'static', 'img', 'imagens-perfil')
            os.makedirs(caminho_pasta, exist_ok=True)
            caminho_completo = os.path.join(caminho_pasta, nome_imagem)

            imagem = self.foto_perfil.data
            imagem.save(caminho_completo)

        else:
            nome_imagem = 'default.png'

        funcionario = Funcionario(            
            foto_perfil=nome_imagem,
            nome_completo=self.nome_completo.data,
            genero=self.genero.data,
            raca=self.raca.data,
            cpf = (self.cpf.data).replace('-', '').replace('.', '').strip(),
            cep=self.cep.data,
            logradouro = self.logradouro.data,
            numero = self.numero.data,
            bairro = self.bairro.data,
            cidade = self.cidade.data,
            estado = self.estado.data,
            telfixo=(self.telfixo.data).replace('()', '').replace('-', '').strip(),
            celular=(self.celular.data).replace('()', '').replace('-', '').strip(),
            matricula=random.randint(10000, 99999),
            email=self.email.data,
            senha=hash(self.senha.data),
            acesso=self.acesso.data,
            data_admissao=self.data_admissao.data,
            gestor_id=self.gestor_id.data if self.gestor_id.data != 0 else None,
            departamento_id=self.departamento_id.data,
            filial_id=self.filial_id.data,
            equipe_id=self.equipe_id.data,
            ativo=True
        )

        db.session.add(funcionario)

        db.session.flush() # mantém a sessão aberta para receber o registro de cargo
        
        # Fazendo se a equipe que está sendo cadastrada existe
        equipe = Equipe.query.get_or_404(funcionario.equipe_id)
        
        # se existe
        if equipe and not equipe.lider.id :  
            # Atualizando a FK lider_id com o funcionario
            equipe.lider_id = funcionario.id
            db.session.flush()
        
        salario = Salario (
            valor_bruto = self.valor_bruto.data,
            desconto_irpf = self.desconto_irpf.data,
            desconto_inss = self.desconto_inss.data,
            desconto_vt = self.desconto_vt.data,
            desconto_va_vr = self.desconto_va_vr.data if self.desconto_va_vr.data != 0 else None,
            valor_liquido = self.valor_liquido.data,
            data_inicio = self.data_admissao.data,
            data_criacao = date.today(),
        )

        db.session.add(salario)

        db.session.flush()
        
        historico_cargo = HistoricoCargo(
            cargo_id = self.cargo_id.data,
            funcionario_id = funcionario.id,
            salario_id = salario.id,
            hora_inicio = self.hora_inicio.data,
            hora_fim = self.hora_fim.data,
            tipo = self.tipo_contrato.data,
            data_criacao = date.today(),
            data_inicio = self.data_admissao.data,
            ativo = True
        )

        db.session.add(historico_cargo)

        db.session.commit()

# -- (EDITAR) FORMULÁRIO

class EditarFuncionarioForm(FlaskForm):
    
    foto_perfil = FileField('Nova Foto de Perfil', render_kw={'placeholder':'Foto de Perfil'})
    nome_completo = StringField('Nome Completo*', validators=[DataRequired(), Length(min=3)])
    cpf = StringField('CPF*', render_kw={'readonly': True})  # CPF travado para edição

    cep = StringField('CEP*', 
        render_kw={'placeholder': '99999999'},
        validators=[DataRequired(), Length(min=8, max=11)])
    logradouro = StringField('Logradouro*', validators=[Optional()])
    numero = IntegerField('Número', validators=[Optional()])
    bairro = StringField('Bairro*', validators=[Optional()])
    cidade = StringField('Cidade*', validators=[Optional()])
    estado = StringField('Estado*', validators=[Optional()])

    telfixo = TelField('Telefone Fixo')
    celular = TelField('Celular*', validators=[DataRequired()])
    email = StringField('E-mail*', validators=[DataRequired(), Email()])
    nova_senha = StringField('Nova Senha', validators=[Length(max=100)])
    confirmar_senha = StringField('Confirme a Senha', validators=[EqualTo('nova_senha', message='As senhas devem ser iguais')])

    acesso = SelectField('Acesso*', choices=[('comum', 'Comum'), ('admin', 'Admin')], validators=[DataRequired()])
    genero = SelectField('Gênero*', choices=[
        ('', '-- Gênero --'), 
        ('Homem-Cis', 'Homem-Cis'), 
        ('Homem-Trans', 'Homem-Trans'), 
        ('Mulher-Cis', 'Mulher-Cis'), 
        ('Mulher-Trans', 'Mulher-Trans'), 
        ('Agênero', 'Agênero'), 
        ('Gênero-Fluido', 'Gênero-Fluido'), 
        ('Bigênero', 'Bigênero'), 
        ('Queer', 'Queer'), 
        ('Não-Binário', 'Não-Binário')
    ], validators=[DataRequired()])
    raca = SelectField('Raça*', choices=[('', '-- Raça --'), ('Branco', 'Branco'), ('Pardo', 'Pardo'), ('Preto', 'Preto'), ('Amarela', 'Amarela'), ('Indígena', 'Indígena')])

    gestor_id = SelectField('Gestor Direto', coerce=int, validators=[Optional()])
    hora_inicio = TimeField('Início do Expediente*', validators=[DataRequired()])
    hora_fim = TimeField('Término do Expediente*', validators=[DataRequired()])
    tipo_contrato = SelectField('Tipo*', choices=[('CLT', 'CLT'), ('PJ', 'PJ')], validators=[DataRequired()])
    departamento_id = SelectField('Departamento*', coerce=int, validators=[DataRequired()])
    filial_id = SelectField('Filial*', coerce=int, validators=[DataRequired()])
    equipe_id = SelectField('Equipe*', coerce=int, validators=[DataRequired()])
    cargo_id = SelectField('Cargo*', coerce=int, validators=[DataRequired()])

    # -- SALÁRIO --

    valor_bruto = DecimalField('Valor Bruto*', render_kw={"placeholder": "R$"}, validators=[DataRequired()])
    desconto_irpf = DecimalField('IRPF (%)', render_kw={"placeholder": "2%"}, validators=[DataRequired()])
    desconto_inss = DecimalField('INSS (%)', render_kw={"placeholder": "7,5%"}, validators=[DataRequired()])
    desconto_vt = DecimalField('Vale Transporte (%)', render_kw={"placeholder": "6%"})
    desconto_va_vr = DecimalField('VA/VR (%)', render_kw={"placeholder": "Ex: 5%"}, validators=[Optional()])
    valor_liquido = DecimalField('Valor Líquido*', render_kw={"placeholder": "Informe os valores anteriores para calcular"}, validators=[DataRequired()])
    data_inicio = DateField('Data de Início*', default=date.today, validators=[DataRequired()])
    
    submit = SubmitField('Salvar Alterações')

    def __init__(self, *args, **kwargs):
        super(EditarFuncionarioForm, self).__init__(*args, **kwargs)
        self.cargo_id.choices = [(c.id, c.titulo) for c in Cargo.query.filter_by(ativo=True).all()]
        self.gestor_id.choices = [(0, 'Nenhum (Topo do Organograma)')] + [(g.id, g.nome_completo) for g in Funcionario.query.filter_by(ativo=True).all()]
        self.departamento_id.choices = [(d.id, d.nome) for d in Departamento.query.filter_by(ativo=True).all()]
        self.filial_id.choices = [(f.id, f.titulo) for f in Filial.query.filter_by(ativo=True).all()]
        self.equipe_id.choices = [(e.id, e.titulo) for e in Equipe.query.filter_by(ativo=True).all()]

# --- SALÁRIO ---

class SalarioForm(FlaskForm):

    valor_bruto = DecimalField('Valor Bruto*', render_kw={"placeholder": "R$"}, validators=[DataRequired()])
    desconto_irpf = DecimalField('Desconto IRPF* (%)', render_kw={"placeholder": "Ex: 8%"}, validators=[DataRequired()])
    desconto_inss = DecimalField('Desconto INSS* (%)', render_kw={"placeholder": "7,5%"}, validators=[DataRequired()])
    desconto_vt = DecimalField('Desconto Vale Transporte* (%)', render_kw={"placeholder": "6%"}, validators=[DataRequired()])
    desconto_va = DecimalField('Desconto Vale Alimentação* (%)', render_kw={"placeholder": "4%"}, validators=[DataRequired()])
    desconto_vr = DecimalField('Desconto Vale Refeição* (%)', render_kw={"placeholder": "3%"}, validators=[DataRequired()])
    valor_liquido = DecimalField('Valor Final*', render_kw={"placeholder": "R$"}, validators=[DataRequired()])

    data_inicio = DateField('Data de Início*', validators=[DataRequired()])
    funcionario_id = SelectField('Funcionário*', coerce=int, validators=[DataRequired()])    
    
    submit = SubmitField('Criar Salário')

    def __init__(self, *args, **kwargs):
        super(SalarioForm, self).__init__(*args, **kwargs)
        self.funcionario_id.choices = [(f.id, f.nome_completo) for f in Funcionario.query.filter_by(ativo=True).all()]

    def save(self):
        salario = Salario(
            valor_bruto=self.valor_bruto.data,
            desconto_irpf=self.desconto_irpf.data,
            desconto_inss=self.desconto_inss.data,
            desconto_vt=self.desconto_vt.data,
            desconto_va=self.desconto_va.data,
            desconto_vr=self.desconto_vr.data,
            valor_liquido=self.valor_liquido.data,
            data_inicio=self.data_inicio.data,
            data_criacao=date.today(),
            ativo=True,
            funcionario_id=self.funcionario_id.data
        )

        db.session.add(salario)
        db.session.commit()


# --- BENEFÍCIOS E OPERADORA ---

class OperadoraForm(FlaskForm):
    nome = StringField('Operadora do Benefício*', validators=[DataRequired()])
    submit = SubmitField('Cadastrar Operadora')

    def save(self):
        operadora = Operadora(
            nome=self.nome.data,
            data_criacao=date.today(),
            ativo=True
        )
        db.session.add(operadora)
        db.session.commit()


class BeneficioForm(FlaskForm):

    tipo = SelectField('Tipo do Benefício*',
        choices=[('', '-- Tipo --'), ('Vale Transporte', 'Vale Transporte'), ('Vale Alimentação', 'Vale Alimentação'), ('Vale Refeição', 'Vale Refeição')],
        validators=[DataRequired()])

    operadora_id = SelectField('Operadora*', coerce=int, validators=[DataRequired()])

    submit = SubmitField('Cadastrar Benefício')

    def __init__(self, *args, **kwargs):
        super(BeneficioForm, self).__init__(*args, **kwargs)
        self.operadora_id.choices = [(0, '-- Nome da Empresa --')] + [(o.id, o.nome) for o in Operadora.query.filter_by(ativo=True).all()]

    def save(self):
        beneficio = Beneficio(
            tipo=self.tipo.data,
            data_criacao=date.today(),
            ativo=True,
            operadora_id=self.operadora_id.data
        )
        db.session.add(beneficio)
        db.session.commit()


class HistoricoBeneficioForm(FlaskForm):

    valor = DecimalField('Valor do Benefício*', render_kw={'placeholder': 'Insira o valor do Benefício'}, validators=[DataRequired()])
    data_inicio = DateField('Data de Início*', validators=[DataRequired()], default=date.today())
    beneficio_id = SelectField('Benefício*', coerce=int, validators=[DataRequired()])

    submit = SubmitField('Atribuir Benefício')

    def __init__(self, *args, **kwargs):
        super(HistoricoBeneficioForm, self).__init__(*args, **kwargs)
        self.beneficio_id.choices = [(b.id, f"{b.tipo} ({b.operadora.nome})") for b in Beneficio.query.filter_by(ativo=True).all()]


# --- CARGO ---

class CargoForm(FlaskForm):

    titulo = StringField('Título do Cargo*', validators=[DataRequired(), Length(max=120)])
    submit = SubmitField('Cadastrar Cargo')

    def save(self):
        cargo = Cargo(
            titulo=self.titulo.data,
            data_criacao=date.today(),
            ativo=True
        )
        db.session.add(cargo)
        db.session.commit()


class HistoricoCargoForm(FlaskForm):
    
    data_inicio = DateField('Data de Início*', validators=[DataRequired()])
    data_fim = DateField('Data de Término', validators=[Optional()])
    cargo_id = SelectField('Cargo Designado*', coerce=int, validators=[DataRequired()])
    funcionario_id = SelectField('Funcionário*', coerce=int, validators=[DataRequired()])

    submit = SubmitField('Atribuir Cargo')

    def __init__(self, *args, **kwargs):
        super(HistoricoCargoForm, self).__init__(*args, **kwargs)
        self.cargo_id.choices = [(c.id, c.titulo) for c in Cargo.query.filter_by(ativo=True).all()]
        self.funcionario_id.choices = [(f.id, f.nome_completo) for f in Funcionario.query.filter_by(ativo=True).all()]

    def save(self):
        historico_cargo = HistoricoCargo(
            data_criacao=date.today(),
            data_inicio=self.data_inicio.data,
            data_fim=self.data_fim.data,
            ativo=True,
            cargo_id=self.cargo_id.data,
            funcionario_id=self.funcionario_id.data
        )
        db.session.add(historico_cargo)
        db.session.commit()


# --- ORGANOGRAMA ---

class DepartamentoForm(FlaskForm):

    nome = StringField('Nome do Departamento*', validators=[DataRequired(), Length(max=64)])
    submit = SubmitField('Novo Departamento')

    def save(self):
        departamento = Departamento(
            nome=self.nome.data,
            data_criacao=date.today(),
            ativo=True
        )
        db.session.add(departamento)
        db.session.commit()


class EquipeForm(FlaskForm):

    titulo = StringField('Nome da Equipe*', validators=[DataRequired(), Length(max=64)])

    departamento_id = SelectField('Departamento*', coerce=int, validators=[DataRequired()])

    lider_id = SelectField('Líder da Equipe*', coerce=int, validators=[DataRequired()])

    submit = SubmitField('Cadastrar Equipe')

    def __init__(self, *args, **kwargs):
        super(EquipeForm, self).__init__(*args, **kwargs)
        
        self.departamento_id.choices = [(0, "-- Escolha o Departamento --")] + [(d.id, d.nome) for d in Departamento.query.filter_by(ativo=True).all()]

        self.lider_id.choices = [(f.id, f.nome_completo) for f in Funcionario.query.filter(
            Funcionario.ativo == True
        ).all()]

    def save(self):
        equipe = Equipe(
            titulo=self.titulo.data,
            departamento_id=self.departamento_id.data,
            lider_id=self.lider_id.data,
            data_criacao=date.today(),
            ativo=True
        )
        db.session.add(equipe)
        db.session.commit()


class FilialForm(FlaskForm):

    titulo = StringField('Título da Filial*', render_kw={'placeholder': 'Ex: Matriz RJ'}, validators=[DataRequired(), Length(max=64)])

    tipo = SelectField('Tipo de Prédio*',
        choices=[('', '-- Tipo --'), ('Fábrica', 'Fábrica'), ('Unidade Comercial', 'Unidade Comercial'), ('CD', 'Centro de Distribuição'), ('Escritório de Apoio', 'Escritório de Apoio')],
        validators=[DataRequired()])

    cep = StringField('CEP*', render_kw={'placeholder': '99999-999'}, validators=[DataRequired(), Length(min=8, max=11)])

    logradouro = StringField('Logradouro*', render_kw={'placeholder': 'Rua, Avenida...'}, validators=[DataRequired(), Length(max=120)])

    numero = IntegerField('Número*', render_kw={'placeholder': 'Ex: 55'}, validators=[DataRequired()])

    complemento = StringField('Complemento', render_kw={'placeholder': 'Ex: 101'}, validators=[Optional()])

    bairro = StringField('Bairro*', render_kw={'placeholder': 'Ex: Centro'}, validators=[DataRequired(), Length(max=64)])
    
    cidade = StringField('Cidade*', render_kw={'placeholder': 'Ex: Rio de Janeiro'}, validators=[DataRequired(), Length(max=36)])

    estado = StringField('Estado*', render_kw={'placeholder': 'Ex: RJ'}, validators=[DataRequired(), Length(max=36)])

    submit = SubmitField('Cadastrar Filial')

    def save(self):
        filial = Filial(
            titulo=self.titulo.data,
            tipo=self.tipo.data,
            cep=int(self.cep.data.replace('-', '').strip()),
            logradouro=self.logradouro.data,
            numero=self.numero.data,
            complemento=self.complemento.data,
            bairro=self.bairro.data,
            cidade=self.cidade.data,
            estado=self.estado.data,
            data_criacao=date.today(),
            ativo=True
        )
        
        db.session.add(filial)
        db.session.commit()

# -- EMPRESA TERCEIRA --

class EmpresaTerceiraForm(FlaskForm):

    nome = StringField('Razão Social / Nome Fantasia*', render_kw={'placeholder': 'Ex: Empresa LTDA'}, validators=[DataRequired(), Length(max=120)])
    cnpj = StringField('CNPJ*', render_kw={'placeholder': 'XX.XXX.XXX/XXXX-XX'}, validators=[DataRequired(), Length(min=14, max=18)])
    email = StringField('E-mail*', render_kw={'placeholder': 'contato@empresa.com'}, validators=[DataRequired(), Email(), Length(max=200)])
    telfixo = TelField('Telefone Fixo*', render_kw={'placeholder': '(99)9999-9999'}, validators=[DataRequired(), Length(min=10, max=13)])
    celular = TelField('Celular*', render_kw={'placeholder': '(99)99999-9999'}, validators=[DataRequired(), Length(min=11, max=17)])

    submit = SubmitField('Cadastrar Empresa')

    def save(self):
        empresa_terceira = EmpresaTerceira(
            nome=self.nome.data,
            cnpj=self.cnpj.data,
            email=self.email.data,
            telfixo=self.telfixo.data,
            celular=self.celular.data,
            data_criacao=date.today(),
            ativo=True
        )
        db.session.add(empresa_terceira)
        db.session.commit()


# --- PONTO ---

class PontoForm(FlaskForm):

    submit = SubmitField('Registrar Ponto')

# -- SUGESTAO --

class SugestaoForm(FlaskForm):

    titulo = StringField('Sugestão', 
        render_kw={'placeholder': 'O que falta para melhorar a empresa?'},
        validators=[DataRequired()])
    
    descricao = TextAreaField('Descrição',
        render_kw={
            'placeholder': "Conte mais sobre como essa solução pode ser útil...",
            'rows':'3',           
        })
    
    categoria = SelectField('Categoria', validators=[DataRequired()])
    
    submit = SubmitField('Enviar Sugestão')

    def __init__(self, *args, **kwargs):
        super(SugestaoForm, self).__init__(*args, **kwargs)

        self.categoria.choices = [(d.nome, d.nome) for d in Departamento.query.filter_by(ativo=True).all()]

    def save(self):
        
        sugestao = Sugestao(
            titulo = self.titulo.data,
            descricao = self.descricao.data if self.descricao.data else None,
            categoria = self.categoria.data,
            aprovado = False,
            data_criacao = datetime.now(),
            ultima_modificacao = datetime.now(),
            ativo = True,         
        )

        db.session.add(sugestao)

        db.session.commit()

class DocumentoForm(FlaskForm):

    motivo = StringField('Motivo do Envio', validators=[DataRequired(), Length(max=200)])

    tipo_documento = SelectField("Tipo de Documento", 
        choices=[
            ('', '-- Tipo --'), 
            ('Atestado', 'Atestado'), 
            ('Documento Pendente', 'Documento Pendente'), 
        ],                                 
        validators=[DataRequired()]
    )

    arquivo = FileField('Documento',
        render_kw={'placeholder':'Documento'})