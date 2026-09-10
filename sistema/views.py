from sistema import app
from flask import render_template #biblioteca para utilizar arquivos html

@app.route("/")
def homepage():
    return render_template('index.html')
