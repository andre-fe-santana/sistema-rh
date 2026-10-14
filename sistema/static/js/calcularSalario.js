let inputValorBruto = document.querySelector('#inputValorBruto')
let inputDescontoINSS = document.querySelector('#inputDescontoINSS')
let inputDescontoIRPF = document.querySelector('#inputDescontoIRPF')
let inputDescontoVT = document.querySelector('#inputDescontoVT')
let inputDescontoVAVR = document.querySelector('#inputDescontoVAVR')
let inputValorLiquido = document.querySelector('#inputValorLiquido')

let valor_liquido = inputValorLiquido.value

function calculaSalario() {
    
    let valor_bruto = inputValorBruto.value
    let desconto_irpf = (inputDescontoIRPF.value)/100
    let desconto_inss = (inputDescontoINSS.value)/100
    let desconto_vt = (inputDescontoVT.value)/100

    console.log(`Bruto: R$${valor_bruto} | INSS: ${desconto_inss} | VT: ${desconto_vt}`)

    inputValorLiquido.value = (valor_bruto - (valor_bruto * desconto_irpf) - (valor_bruto * desconto_inss) - (valor_bruto * desconto_vt)).toFixed(2)

}

inputValorBruto.addEventListener('change', calculaSalario)
inputDescontoINSS.addEventListener('change', calculaSalario)
inputDescontoVT.addEventListener('change', calculaSalario)
inputDescontoVAVR.addEventListener('change', calculaSalario)