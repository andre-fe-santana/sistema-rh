let inputCep = document.querySelector('#input-cep')
let btnBuscar = document.querySelector('#btn-pesquisar')

// INPUTS DE ENDERECO
let input_logradouro = document.querySelector("#input-logradouro")
let input_bairro = document.querySelector('#input-bairro')
let input_cidade = document.querySelector('#input-cidade')
let input_estado = document.querySelector('#input-estado')

async function getAddress() {

    cep = inputCep.value.replace("-", "")

    const url = `https://viacep.com.br/ws/${cep}/json/`

    try {

        const response = await fetch(url)
        const data = await response.json()

        // CASO O CEP NÃO EXISTA
        if (data.erro == "true") {
            inputCep.value = "CEP Inválido!"
            return
        }
            
        let logradouro = data.logradouro
        let bairro = data.bairro
        let cidade = data.localidade
        let estado = data.uf
        
        // Colocando dados nos inputs
        input_logradouro.value = logradouro
        input_bairro.value = bairro
        input_cidade.value = cidade
        input_estado.value = estado

    } catch (error) { 
        console.log(`ERRO: ${error}`)
    }
}

btnBuscar.addEventListener('click', getAddress)