document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll("[data-pagination]").forEach((contenedor) => {
        const lista = contenedor.querySelector("[data-pagination-list]");
        const controles = contenedor.querySelector("[data-pagination-controls]");
        const selectorItems = contenedor.dataset.paginationItems;
        const cantidadPorPagina = Math.max(
            1,
            Number(contenedor.dataset.pageSize) || 6
        );

        if (!lista || !controles || !selectorItems) {
            return;
        }

        const items = Array.from(lista.querySelectorAll(selectorItems));
        const totalPaginas = Math.ceil(items.length / cantidadPorPagina);
        let paginaActual = 1;

        function crearBoton(texto, pagina, etiqueta, actual = false) {
            const boton = document.createElement("button");
            boton.type = "button";
            boton.textContent = texto;
            boton.dataset.page = pagina;
            boton.setAttribute("aria-label", etiqueta);

            if (actual) {
                boton.setAttribute("aria-current", "page");
            }

            return boton;
        }

        function dibujarControles() {
            controles.replaceChildren();

            if (totalPaginas <= 1) {
                return;
            }

            const anterior = crearBoton(
                "‹",
                paginaActual - 1,
                "Página anterior"
            );
            anterior.disabled = paginaActual === 1;
            controles.appendChild(anterior);

            for (let pagina = 1; pagina <= totalPaginas; pagina++) {
                controles.appendChild(
                    crearBoton(
                        String(pagina),
                        pagina,
                        `Página ${pagina}`,
                        pagina === paginaActual
                    )
                );
            }

            const siguiente = crearBoton(
                "›",
                paginaActual + 1,
                "Página siguiente"
            );
            siguiente.disabled = paginaActual === totalPaginas;
            controles.appendChild(siguiente);
        }

        function mostrarPagina(pagina) {
            if (totalPaginas === 0) {
                return;
            }

            paginaActual = Math.max(1, Math.min(pagina, totalPaginas));

            const inicio = (paginaActual - 1) * cantidadPorPagina;
            const fin = inicio + cantidadPorPagina;

            items.forEach((item, indice) => {
                item.hidden = indice < inicio || indice >= fin;
            });

            dibujarControles();
        }

        controles.addEventListener("click", (evento) => {
            const boton = evento.target.closest("button[data-page]");

            if (!boton || boton.disabled) {
                return;
            }

            mostrarPagina(Number(boton.dataset.page));
        });

        mostrarPagina(1);
    });
});