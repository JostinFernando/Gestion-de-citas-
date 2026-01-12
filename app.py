import os
from flask import Flask, render_template, request, redirect, url_for, flash
from dotenv import load_dotenv

from repositories.pacientes_repo import listar_pacientes, crear_paciente
from repositories.medicos_repo import listar_medicos, crear_medico
from repositories.catalogos_repo import pacientes_combo, medicos_combo, consultorios_combo
from repositories.citas_repo import agenda, crear_cita

# ✅ NUEVO: especialidades para combo en médicos
from repositories.especialidades_repo import listar_especialidades

# ✅ Login pro
from flask_login import login_required, current_user
from auth import auth_bp, login_manager

load_dotenv()


def create_app():
    app = Flask(__name__)
    app.secret_key = os.getenv("SECRET_KEY", "dev-secret")

    # ✅ Inicializa Flask-Login + registra blueprint auth
    login_manager.init_app(app)
    app.register_blueprint(auth_bp)

    # ✅ Para usar current_user en todos los templates (home.html, layout.html, etc.)
    @app.context_processor
    def inject_user():
        return dict(current_user=current_user)

    # === Home (protegido) ===
    @app.get("/")
    @login_required
    def home():
        return render_template("home.html")

    # === Pacientes ===
    @app.get("/pacientes")
    @login_required
    def pacientes():
        rows = listar_pacientes()
        return render_template("pacientes/index.html", rows=rows)

    @app.get("/pacientes/nuevo")
    @login_required
    def pacientes_nuevo():
        return render_template("pacientes/nuevo.html")

    @app.post("/pacientes/nuevo")
    @login_required
    def pacientes_nuevo_post():
        nombre = request.form.get("nombre", "").strip()
        apellido = request.form.get("apellido", "").strip()
        cedula = request.form.get("cedula", "").strip()
        telefono = request.form.get("telefono") or None
        email = request.form.get("email") or None

        if not nombre or not apellido or not cedula:
            flash("Nombre, Apellido y Cédula son obligatorios.", "danger")
            return render_template(
                "pacientes/nuevo.html",
                form={
                    "nombre": nombre,
                    "apellido": apellido,
                    "cedula": cedula,
                    "telefono": telefono,
                    "email": email,
                },
            )

        try:
            crear_paciente(nombre, apellido, cedula, telefono, email)
            flash("Paciente creado correctamente.", "success")
            return redirect(url_for("pacientes"))
        except Exception as e:
            flash(f"Error al crear paciente: {e}", "danger")
            return render_template(
                "pacientes/nuevo.html",
                form={
                    "nombre": nombre,
                    "apellido": apellido,
                    "cedula": cedula,
                    "telefono": telefono,
                    "email": email,
                },
            )

    # === Médicos ===
    @app.get("/medicos")
    @login_required
    def medicos():
        rows = listar_medicos()
        return render_template("medicos/index.html", rows=rows)

    @app.get("/medicos/nuevo")
    @login_required
    def medicos_nuevo():
        especialidades = listar_especialidades()
        return render_template(
            "medicos/nuevo.html",
            especialidades=especialidades
        )

    @app.post("/medicos/nuevo")
    @login_required
    def medicos_nuevo_post():
        especialidad_id = request.form.get("especialidad_id")
        if not especialidad_id:
            especialidad_id = None
        else:
            especialidad_id = int(especialidad_id)

        data = {
            "nombre": request.form.get("nombre", "").strip(),
            "apellido": request.form.get("apellido", "").strip(),
            "especialidad_id": especialidad_id,
            "registro_profesional": request.form.get("registro_profesional") or None,
            "telefono": request.form.get("telefono") or None,
            "email": request.form.get("email") or None,
            "horario_trabajo": request.form.get("horario_trabajo") or None,
        }

        if not data["nombre"] or not data["apellido"]:
            flash("Nombre y Apellido son obligatorios.", "danger")
            especialidades = listar_especialidades()
            return render_template(
                "medicos/nuevo.html",
                form=data,
                especialidades=especialidades
            )

        try:
            crear_medico(data)
            flash("Médico creado correctamente.", "success")
            return redirect(url_for("medicos"))
        except Exception as e:
            flash(f"Error al crear médico: {e}", "danger")
            especialidades = listar_especialidades()
            return render_template(
                "medicos/nuevo.html",
                form=data,
                especialidades=especialidades
            )

    # === Citas ===
    @app.get("/citas")
    @login_required
    def citas():
        rows = agenda()
        return render_template("citas/index.html", rows=rows)

    @app.get("/citas/nueva")
    @login_required
    def citas_nueva():
        return render_template(
            "citas/nueva.html",
            pacientes=pacientes_combo(),
            medicos=medicos_combo(),
            consultorios=consultorios_combo(),
        )

    @app.post("/citas/nueva")
    @login_required
    def citas_nueva_post():
        data = {
            "paciente_id": request.form.get("paciente_id") or "",
            "medico_id": request.form.get("medico_id") or "",
            "consultorio_id": request.form.get("consultorio_id") or None,
            "fecha": request.form.get("fecha") or "",
            "hora": request.form.get("hora") or "",
            "motivo_consulta": request.form.get("motivo_consulta") or None,
            "estado": request.form.get("estado") or "PENDIENTE",
            "observaciones": request.form.get("observaciones") or None,
        }

        if not data["paciente_id"] or not data["medico_id"] or not data["fecha"] or not data["hora"]:
            flash("Paciente, Médico, Fecha y Hora son obligatorios.", "danger")
            return render_template(
                "citas/nueva.html",
                pacientes=pacientes_combo(),
                medicos=medicos_combo(),
                consultorios=consultorios_combo(),
                form=data,
            )

        try:
            crear_cita(data)
            flash("Cita agendada correctamente.", "success")
            return redirect(url_for("citas"))
        except ValueError as e:
            flash(str(e), "danger")
            return render_template(
                "citas/nueva.html",
                pacientes=pacientes_combo(),
                medicos=medicos_combo(),
                consultorios=consultorios_combo(),
                form=data,
            )
        except Exception as e:
            flash(f"Error al agendar cita: {e}", "danger")
            return render_template(
                "citas/nueva.html",
                pacientes=pacientes_combo(),
                medicos=medicos_combo(),
                consultorios=consultorios_combo(),
                form=data,
            )

    return app


app = create_app()
