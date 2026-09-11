1) Rode o requirements.txt para usar as bibliotecas que eu utilizo no desenvolvimento
 
2) Para funcionar o db (banco de dados), você vai criar um .env na pasta raiz do projeto e inserir as variaveis que usamos no sistema:
    Ex:
    SQLALCHEMY_DATABASE_URI = 'caminho-da-base'

3) Para ter os registros que eu coloquei no banco de dados, utilize o comando 'flask db upgrade' para rodar os migrations (historico de mudanças) no app

4) Para rodar o servidor, execute o arquivo 'main.py'

---------

ANOTAÇÕES

- Toda mudanças de banco de dados (excluir tabela, conectar FK entre tabelas, mudar nome de coluna, etc.) tem que ser rodado um "flask db migrate -m 'descricao da acao'"
Ex: flask db migrate -m 'minha-primeira-migrate'

- Depois disso, para salvarmos essas mudanças rodamos um "flask db upgrade"

- Por boas práticas, sempre mantenha três terminais abertos:

> git: para subir os commits pro repo
> pip: para fazer instalação de bibliotecas
> servidor: para ligar o servidor