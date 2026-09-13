from flask_wtf import FlaskForm
from wtforms import StringField, IntegerField, DateField, SelectField, FileField, PasswordField, SubmitField, TextAreaField, TelField # quais campos serão usados no formulario
from wtforms.validators import DataRequired, Email, Length
from datetime import date

from sistema import db
from sistema.models import Funcionario

class FuncionarioForm(FlaskForm):

    nome_completo = StringField('Nome Completo*', 
        render_kw={"placeholder": "Insira o nome completo do funcionário"},
        validators=[
            DataRequired(),
            Length(min=3)
        ])
    
    nome_social = StringField('Nome Social')

    email = StringField('E-mail*', 
        render_kw={"placeholder": "email@exemplo.com"},
        validators=[
            DataRequired(),
            Email(),
        ])
    
    genero = SelectField('Gênero*', 
        choices=[('', '-- Gênero --'), ('masculino', 'Masculino'), ('feminino', 'Feminino'), ('nao-binario', 'Não-Binário')],
        validators=[DataRequired()]
        )
    
    raca = SelectField('Raça*', 
        choices=[('', '-- Raça --'), ('branco', 'Branco'), ('pardo', 'Pardo'), ('preto', 'Preto'), ('amarela', 'Amarela'), ('indigena', 'Indiígena')],
        validators=[DataRequired()]
        )
    
    cpf = StringField('CPF*', 
        render_kw={'placeholder': '000.000.000-00'},
        validators=[
            DataRequired(),
            Length(min=9, max=14)
        ])
    
    data_admissao = DateField('Data de Admissão*', 
        default=date.today,
        validators=[DataRequired()]
        )

    pispasep = StringField('PIS/PASEP*', 
        render_kw={'placeholder': '000.00000.00-0'},                   
        validators=[
            DataRequired(),
            Length(min=11, max=15)
    ])

    cep = StringField('CEP*', 
        render_kw={'placeholder': '99999-999'},
        validators=[
            DataRequired(),
            Length(min=8, max=11)
    ])

    endereco = TextAreaField ('Endereco*', 
        render_kw={'placeholder': 'Exemplo: '},
        validators=[
        DataRequired(),
        Length(max=300)
    ])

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

    acesso = SelectField(
        'Acesso*',
        choices=[('comum', 'comum'), ('admin', 'admin')], 
        validators=[DataRequired()]
        )
    
    submit = SubmitField('Criar Funcionário')

    def save(self):
        
        funcionario = Funcionario (

            nome_completo = self.nome_completo.data,
            nome_social = self.nome_social.data,
            genero = self.genero.data,
            email = self.email.data,
            raca = self.raca.data,
            cpf = self.cpf.data,
            data_admissao = self.data_admissao.data,
            pis_pasep = self.pispasep.data,
            cep = self.cep.data,
            endereco = self.endereco.data,
            telfixo = self.telfixo.data,
            celular = self.celular.data,
            acesso = self.acesso.data,
            status = 'ativo'

        )

        db.session.add(funcionario)
        db.session.commit()

    

    


