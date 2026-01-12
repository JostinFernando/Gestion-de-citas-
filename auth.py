from dataclasses import dataclass
from functools import wraps

from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import (
    LoginManager, UserMixin, login_user, logout_user, login_required, current_user
)
from werkzeug.security import check_password_hash

from db_singleton import DbSingleton

auth_bp = Blueprint("auth", __name__)

login_manager = LoginManager()
login_manager.login_view = "auth.login"
login_manager.login_message = "Inicia sesión para continuar."
login_manager.login_message_category = "warning"


@dataclass
class Usuario(UserMixin):
    id_usuario: int
    username: str
    rol: str
    activo: bool

    @property
    def id(self):
        return str(self.id_usuario)


def _fetchone(query: str, params: tuple):
    pool = DbSingleton.get_pool()
    with pool.connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, params)
            return cur.fetchone()


@login_manager.user_loader
def load_user(user_id: str):
    row = _fetchone(
        """
        SELECT id_usuario, username, rol, activo
        FROM usuario
        WHERE id_usuario = %s
        LIMIT 1
        """,
        (user_id,),
    )
    if not row:
        return None
    user = Usuario(*row)
    if not user.activo:
        return None
    return user


def role_required(*roles):
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if not current_user.is_authenticated:
                return login_manager.unauthorized()
            if current_user.rol not in roles:
                flash("No tienes permisos para acceder a este módulo.", "danger")
                return redirect(url_for("home"))
            return view(*args, **kwargs)
        return wrapped
    return decorator


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = (request.form.get("username") or "").strip()
        password = request.form.get("password") or ""

        row = _fetchone(
            """
            SELECT id_usuario, username, rol, activo, password_hash
            FROM usuario
            WHERE username = %s
            LIMIT 1
            """,
            (username,),
        )

        if not row:
            flash("Credenciales inválidas.", "danger")
            return redirect(url_for("auth.login"))

        id_usuario, username_db, rol, activo, password_hash = row

        if not activo:
            flash("Usuario desactivado.", "danger")
            return redirect(url_for("auth.login"))

        if not check_password_hash(password_hash, password):
            flash("Credenciales inválidas.", "danger")
            return redirect(url_for("auth.login"))

        user = Usuario(id_usuario=id_usuario, username=username_db, rol=rol, activo=activo)
        remember = bool(request.form.get("remember"))
        login_user(user, remember=remember)

        next_url = request.args.get("next")
        return redirect(next_url or url_for("home"))

    return render_template("login.html")


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Sesión cerrada.", "info")
    return redirect(url_for("auth.login"))
