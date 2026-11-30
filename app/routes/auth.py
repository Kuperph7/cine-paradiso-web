import requests
from flask import (
    Blueprint,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from app.services.api_client import api_post, api_get, api_patch


auth_bp = Blueprint("auth", __name__)


def _mensaje_error_api(respuesta):
    """Obtiene el mensaje más útil del contrato uniforme de errores de la API."""
    try:
        datos = respuesta.json()
    except (requests.exceptions.JSONDecodeError, ValueError):
        return None

    if not isinstance(datos, dict):
        return None

    detalles = datos.get("detalles")
    if isinstance(detalles, list):
        for detalle in detalles:
            if not isinstance(detalle, dict):
                continue
            mensaje = detalle.get("mensaje")
            if isinstance(mensaje, str) and mensaje.strip():
                return mensaje.strip()

    mensaje = datos.get("mensaje")
    if isinstance(mensaje, str) and mensaje.strip():
        return mensaje.strip()

    return None


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if session.get("access_token"):
        usuario = session.get("usuario", {})

        if usuario.get("rol") == "administrador":
            return redirect(url_for("admin.peliculas"))

        return redirect(url_for("cliente.cartelera"))
    error = None
    error_titulo = None
    mensaje = request.args.get("mensaje", "").strip() or None
    destino = request.values.get("next", "")
    email = request.form.get("email", "") if request.method == "POST" else ""
    token_recuperacion = request.values.get("token", "").strip()
    mostrar_recuperacion = (
        request.values.get("recuperar") == "1" or bool(token_recuperacion)
    )

    if request.method == "POST":
        try:
            respuesta = api_post(
                "/auth/login",
                json={
                    "email": email,
                    "password": request.form.get("password", ""),
                },
            )
            if respuesta.status_code == 200:
                datos = respuesta.json()
                session["access_token"] = datos["token"]
                session["usuario"] = datos["usuario"]

                if datos["usuario"].get("rol") == "administrador":
                    return redirect(url_for("admin.peliculas"))
                if destino.startswith("/") and not destino.startswith("//"):
                    return redirect(destino)

                return redirect(url_for("cliente.cartelera"))

            mensaje_api = _mensaje_error_api(respuesta)
            if respuesta.status_code >= 500:
                error_titulo = "El servidor tuvo un problema"
                error = mensaje_api or (
                    "No fue posible procesar el inicio de sesión. "
                    "Intentá nuevamente en unos minutos."
                )
            else:
                error_titulo = "No pudimos iniciar sesión"
                error = mensaje_api or (
                    "Revisá tus datos e intentá nuevamente."
                )
        except requests.exceptions.RequestException:
            error_titulo = "No pudimos conectar"
            error = (
                "El servidor de autenticación no está disponible. "
                "Intentá nuevamente en unos minutos."
            )
        except (KeyError, ValueError):
            error_titulo = "Respuesta inesperada"
            error = (
                "El servidor devolvió una respuesta inválida. "
                "Intentá nuevamente."
            )

    return render_template(
        "auth/login.html",
        error=error,
        error_titulo=error_titulo,
        mensaje=mensaje,
        next=destino,
        email=email,
    )


@auth_bp.route("/recuperar-password", methods=["GET", "POST"])
def recuperar_password():
    token_recuperacion = request.values.get("token", "").strip()
    if request.method == "GET":
        return render_template(
            "auth/recuperar_password.html",
            token_recuperacion=token_recuperacion,
            email=request.args.get("email", "").strip(),
        )

    email = request.form.get("email", "").strip()
    try:
        respuesta = api_post(
            "/auth/recuperar-password",
            json={"email": email},
        )
        if respuesta.ok:
            datos = respuesta.json()
            mensaje = datos.get(
                "mensaje",
                "Se envió un correo con las instrucciones para restablecer tu contraseña.",
            )
            return render_template(
                "auth/recuperar_password.html",
                mensaje=mensaje,
                email=email,
                token_recuperacion="",
            )
        error = _mensaje_error_api(respuesta) or "No se pudo procesar la solicitud."
    except requests.exceptions.RequestException:
        error = "El servidor de autenticación no está disponible en este momento."

    return render_template(
        "auth/recuperar_password.html",
        error=error,
        error_titulo="No pudimos enviar el correo",
        email=email,
        token_recuperacion="",
    )


@auth_bp.post("/restablecer-password")
def restablecer_password():
    token = request.form.get("token", "").strip()
    password = request.form.get("password", "")
    try:
        respuesta = api_post(
            "/auth/restablecer-password",
            json={"token": token, "password": password},
        )
        if respuesta.ok:
            datos = respuesta.json()
            mensaje = datos.get(
                "mensaje",
                "Tu contraseña ha sido actualizada correctamente. Ya podés iniciar sesión.",
            )
            return render_template(
                "auth/login.html",
                mensaje=mensaje,
            )
        error = _mensaje_error_api(respuesta) or "No se pudo restablecer la contraseña."
    except requests.exceptions.RequestException:
        error = "El servidor de autenticación no está disponible en este momento."

    return render_template(
        "auth/recuperar_password.html",
        error=error,
        error_titulo="No pudimos actualizar la contraseña",
        token_recuperacion=token,
    )


@auth_bp.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("cliente.cartelera"))


@auth_bp.route("/registro", methods=["GET", "POST"])
def registro():
    if session.get("access_token"):
        usuario = session.get("usuario", {})

        if usuario.get("rol") == "administrador":
            return redirect(url_for("admin.peliculas"))

        return redirect(url_for("cliente.cartelera"))
    if request.method == "GET":
        return render_template("auth/registro.html")
    
    datos = {
        "nombre": request.form.get("nombre", ""),
        "email": request.form.get("email", ""),
        "password": request.form.get("password", "")
    }
    
    respuesta = api_post("/auth/register", json=datos)
    
    if respuesta.ok:
        return render_template("auth/login.html", mensaje="Registro exitoso. Por favor, inicia sesión.")
    try:
        error = respuesta.json()
        mensaje = error.get("mensaje", "No se pudo registrar el usuario")
    
    except ValueError:
        mensaje = "No se pudo registrar el usuario"

    return render_template("auth/registro.html", error=mensaje), respuesta.status_code

@auth_bp.get("/perfil")
def perfil():
    token = session.get("access_token")
    
    if not token:
        return redirect(url_for("cliente.cartelera"))
    
    respuesta= api_get("/auth/perfil", headers={"Authorization": f"Bearer {token}"})
    
    if respuesta.ok:
        usuario = respuesta.json()
        session["usuario"] = usuario
        
        return render_template( "auth/perfil.html",usuario=usuario)
    
    session.clear()
    
    return render_template(
        "auth/perfil_sin_sesion.html",
        error="La sesión expiró. Iniciá sesión nuevamente."
    )

@auth_bp.get("/logout")
def logout_get():
    session.clear()
    return redirect(url_for("cliente.cartelera"))

@auth_bp.route("/perfil/configuracion", methods=["GET", "POST"])
def configuracion_perfil():
    token = session.get("access_token")

    if not token:
        return redirect(
            url_for("auth.login", next=request.path)
        )

    usuario = session.get("usuario", {})
    error = None
    mensaje = None
    perfil_cargado = False

    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()

        if not nombre:
            error = "El nombre es obligatorio."
        else:
            try:
                respuesta = api_patch(
                    "/auth/perfil",
                    json={"nombre": nombre},
                    headers={"Authorization": f"Bearer {token}"},
                )

                if respuesta.status_code == 401:
                    session.clear()
                    return redirect(
                        url_for("auth.login", next=request.path)
                    )

                if respuesta.ok:
                    usuario = respuesta.json()
                    session["usuario"] = usuario
                    mensaje = "Tu nombre se actualizó correctamente."
                    perfil_cargado = True
                else:
                    error = (
                        _mensaje_error_api(respuesta)
                        or "No se pudo actualizar el nombre."
                    )

            except requests.exceptions.RequestException:
                error = "No se pudo conectar con el servidor."
            except ValueError:
                error = "El servidor devolvió una respuesta inválida."

    if not perfil_cargado:
        try:
            respuesta = api_get(
                "/auth/perfil",
                headers={"Authorization": f"Bearer {token}"},
            )

            if respuesta.status_code == 401:
                session.clear()
                return redirect(
                    url_for("auth.login", next=request.path)
                )

            if respuesta.ok:
                usuario = respuesta.json()
                session["usuario"] = usuario
            elif not error:
                error = (
                    _mensaje_error_api(respuesta)
                    or "No se pudieron cargar los datos del perfil."
                )

        except requests.exceptions.RequestException:
            if not error:
                error = "No se pudo conectar con el servidor."
        except ValueError:
            if not error:
                error = "El servidor devolvió una respuesta inválida."

    return render_template(
        "auth/configuracion_perfil.html",
        usuario=usuario,
        error=error,
        mensaje=mensaje,
    )
