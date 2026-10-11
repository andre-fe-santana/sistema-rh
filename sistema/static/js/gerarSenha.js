let btnGerar = document.querySelector('#btn-senha')
let inputSenha = document.querySelector('#input-senha')

btnGerar.addEventListener('click', function generatePassword() {
    
    minusculas = 'abcdefghijklmnopqrstuvwxyz'
    maiusculas = minusculas.toUpperCase()
    simbolos = '!@#$%¨&*()_+=*'
    caracteres = minusculas + maiusculas + simbolos
    let password = ""

    // RANDOM
    tamanho = 8
    
    for (i = 0; i <= tamanho; i++) {
        // o index do caractere é gerado com base no random de 0 a 1 multiplicado pelo total da lista
        elemento = caracteres[(Math.floor(Math.random() * caracteres.length))]
        password += elemento
    }

    inputSenha.value = password

})