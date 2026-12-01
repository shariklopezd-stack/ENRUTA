function mostrarInicioSesion() {
    document.querySelector(".hero").style.display = "none";
    document.getElementById("inicioSesion").style.display = "block";
    document.getElementById("registro").style.display = "none";

}

function mostrarRegistro() {
    document.querySelector(".hero").style.display = "none";
    document.getElementById("registro").style.display = "block";
    document.getElementById("inicioSesion").style.display = "none";
}

const formulario = document.getElementById("registroForm");

const loginForm = document.getElementById("loginForm");

loginForm.addEventListener("submit", async function(e) {

    e.preventDefault();

    try {

        const datos = new FormData(loginForm);

        const respuesta = await fetch("/iniciar-sesion", {
            method: "POST",
            body: datos
        });

        const resultado = await respuesta.json();

        if (!respuesta.ok) {
            alert(resultado.error);
            return;
        }

        alert("¡Bienvenido a ENRUTA!");

document.getElementById("inicioSesion").style.display = "none";
document.querySelector(".hero").style.display = "none";

document.getElementById("domiciliarios").style.display = "block";
document.querySelector(".sidebar").style.display = "block";

document.body.style.marginLeft = "260px";
    } catch (error) {

        alert("No se pudo conectar con el servidor.");

        console.error(error);

    }

});
formulario.addEventListener("submit", async function(e) {

    e.preventDefault();

    try {

       const datos = new FormData(formulario);

console.log("Datos del formulario:", [...datos.entries()]);

const respuesta = await fetch("/registro", {
    method: "POST",
    body: datos
});

        const resultado = await respuesta.json();

        if (!respuesta.ok) {
            alert(resultado.error);
            return;
        }

        alert("✅ " + resultado.mensaje + ". Ahora selecciona un domiciliario.");

        // Ocultar formulario
        document.getElementById("registro").style.display = "none";

        // Mostrar domiciliarios
        document.getElementById("domiciliarios").style.display = "block";

        // Mostrar menú lateral
        document.querySelector(".sidebar").style.display = "block";

        // Mover contenido a la derecha
        document.body.style.marginLeft = "260px";

    } catch (error) {

        alert("No se pudo conectar con el servidor. Intenta nuevamente.");

        console.error(error);

    }

});

function seleccionar(nombre) {

    document.getElementById("mensaje").innerHTML =
        "✅ Has seleccionado a <strong>" +
        nombre +
        "</strong> para realizar tus entregas.";

    document.getElementById("mensaje").scrollIntoView({
        behavior: "smooth"
    });
}
    
async function cerrarSesion() {
    try {
        const respuesta = await fetch("/cerrar-sesion", {
            method: "POST"
        });

        const resultado = await respuesta.json();

        if (!respuesta.ok) {
            alert(resultado.error);
            return;
        }

        // Ocultar el área de trabajo
        document.getElementById("domiciliarios").style.display = "none";
        document.querySelector(".sidebar").style.display = "none";

        // Mostrar la bienvenida
        document.querySelector(".hero").style.display = "block";
        document.getElementById("inicioSesion").style.display = "none";
        document.getElementById("registro").style.display = "none";

        // Limpiar el margen lateral
        document.body.style.marginLeft = "0";

        alert("Sesión cerrada correctamente.");

    } catch (error) {
        alert("No se pudo cerrar la sesión.");
        console.error(error);
    }
}
