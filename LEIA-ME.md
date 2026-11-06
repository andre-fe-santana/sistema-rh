1) Rode o requirements.txt para usar as bibliotecas que eu utilizo no desenvolvimento
 
2) Para funcionar o db (banco de dados), você vai criar um .env na pasta raiz do projeto e inserir as variaveis que usamos no sistema:
    Ex:
    SQLALCHEMY_DATABASE_URI = 'caminho-da-base'
    SECRET_KEY = Gere sua chave aleatória

3) Para ter os registros que eu coloquei no banco de dados, utilize o comando 'flask db upgrade' para rodar os migrations (historico de mudanças) no app

4) Para rodar o servidor, execute o arquivo 'main.py'