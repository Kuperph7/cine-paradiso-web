
document.addEventListener("DOMContentLoaded", () => {
    const busqueda = document.getElementById("funciones-busqueda");

    if (busqueda) {
        const buscador = document.getElementById("buscar-funcion");
        const sinResultados = document.getElementById("funciones-sin-resultados");
        const total = document.getElementById("funciones-total");
        const normalizar = (texto) => texto.trim().toLowerCase().normalize("NFD").replace(/\p{M}/gu, "");
        const funciones = Array.from(document.querySelectorAll("[data-titulo-pelicula]"), (fila) => ({
            fila,
            titulo: normalizar(fila.dataset.tituloPelicula),
        }));

        function filtrarFunciones() {
            const consulta = normalizar(buscador.value);
            let coincidencias = 0;

            for (const { fila, titulo } of funciones) {
                const coincide = titulo.includes(consulta);
                fila.hidden = !coincide;
                if (coincide) {
                    coincidencias += 1;
                }
            }

            sinResultados.hidden = coincidencias > 0;
            total.textContent = coincidencias === 1 ? "1 función listada" : `${coincidencias} funciones listadas`;
        }

        buscador.addEventListener("input", filtrarFunciones);
        busqueda.hidden = false;
        filtrarFunciones();
    }

    const dialog = document.getElementById("funcion-dialog");

    if (!dialog) {
        return;
    }

    const funcionId = document.getElementById("funcion-id-edicion");
    const pelicula = document.getElementById("pelicula-edicion");
    const sala = document.getElementById("sala-edicion");
    const fecha = document.getElementById("fecha-edicion");
    const horario = document.getElementById("horario-edicion");
    const precio = document.getElementById("precio-edicion");
    const formato = document.getElementById("formato-edicion");
    const idioma = document.getElementById("idioma-edicion");

    document.querySelectorAll("[data-editar-funcion]").forEach((boton) => {

        boton.addEventListener("click", () => {

            funcionId.value = boton.dataset.funcionId;
            pelicula.value = boton.dataset.peliculaId;
            sala.value = boton.dataset.salaId;
            fecha.value = boton.dataset.fecha;
            horario.value = boton.dataset.horario;
            precio.value = boton.dataset.precio;
            formato.value = boton.dataset.formato;
            idioma.value = boton.dataset.idioma;

            dialog.showModal();

        });
    });

    dialog.querySelectorAll("[data-cerrar-dialog]").forEach((boton) => {

        boton.addEventListener("click", () => {
            dialog.close();
        });

    });

});
