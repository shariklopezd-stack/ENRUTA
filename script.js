const formulario =
document.getElementById("registroForm");

formulario.addEventListener("submit", function(e){

    e.preventDefault();

    alert(
        "Registro exitoso. Ahora selecciona un domiciliario."
    );

    document.getElementById("registro")
    .style.display = "none";

    document.getElementById("domiciliarios")
    .style.display = "block";
});

function seleccionar(nombre){

    document.getElementById("mensaje").innerHTML =
    "✅ Has seleccionado a " +
    nombre +
    " para realizar tus entregas.";

}