const formulario = document.getElementById("registroForm");

formulario.addEventListener("submit", function(e){

    e.preventDefault();

    alert(
        "✅ Registro exitoso. Ahora selecciona un domiciliario."
    );

    // Ocultar formulario
    document.getElementById("registro").style.display = "none";

    // Mostrar domiciliarios
    document.getElementById("domiciliarios").style.display = "block";

    // Mostrar menú lateral
    document.querySelector(".sidebar").style.display = "block";

    // Mover contenido a la derecha
    document.body.style.marginLeft = "260px";

});

function seleccionar(nombre){

    document.getElementById("mensaje").innerHTML =
    "✅ Has seleccionado a <strong>" +
    nombre +
    "</strong> para realizar tus entregas.";

    document.getElementById("mensaje").scrollIntoView({
        behavior: "smooth"
    });

}