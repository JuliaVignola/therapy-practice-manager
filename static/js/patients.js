document
.getElementById("buscarPaciente")

.addEventListener("keyup", function() {
    let filtro = this.value.toLowerCase()
    let filas = document.querySelectorAll("#tablaPacientes tr")
    
    filas.forEach(function(fila, index){

        if(index === 0) return
        
        let texto = fila.textContent.toLowerCase()

        if(texto.includes(filtro)){
            fila.style.display = ""
        }
        
        else{
            fila.style.display = "none"
        }
    })
})