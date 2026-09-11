from sistema import db

class Funcionario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome_completo = db.Column(db.String(240), nullable=False) # nulbable = False (NOT NULL)
    email = db.Column(db.String(120), nullable=False, unique=True)
    nome_social = db.Column(db.String(240))
    genero = db.Column(db.String(16), nullable=False)
    raca = db.Column(db.String(10), nullable=False)
    cpf = db.Column(db.String(11), unique=True, nullable=False)
    data_admissao = db.Column(db.Date, nullable=False)
    data_desligamento = db.Column(db.Date)
    pis_pasep = db.Column(db.String(13), unique=True, nullable=False )
    cep = db.Column(db.String(9), nullable=False)
    endereco = db.Column(db.String(), nullable=False)
    telfixo = db.Column(db.String(13), nullable=False)
    celular = db.Column(db.String(17), nullable=False)
    acesso = db.Column(db.String(10), nullable=False)
    status = db.Column(db.String(15), nullable=False)
