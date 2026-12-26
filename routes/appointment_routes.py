from datetime import date, datetime
from flask import Blueprint, current_app, flash, jsonify, redirect, render_template, request, url_for
from service import appointment_service

appointment_routes = Blueprint('appointment_routes', __name__, url_prefix='/appointments')


def _json_value(value):
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    return value


def _appointment_json(row):
    return {key: _json_value(value) for key, value in row.items()}


def _form_page(appointment=None, is_edit=False):
    providers = appointment_service.get_providers()
    if not providers:
        flash("No active users with User Type 'Provider' were found.", 'error')
    return render_template('appointments_form.html', appointment=appointment,
                           providers=providers, is_edit=is_edit)


@appointment_routes.route('/', methods=['GET'])
def index():
    # Render the page immediately. Appointment rows are fetched by the
    # JavaScript /api endpoint after the document has loaded.
    return render_template('appointments.html', appointments=[])


# AJAX endpoints used by the appointments screen.
@appointment_routes.route('/api', methods=['GET'])
def api_list():
    try:
        return jsonify(success=True, appointments=[_appointment_json(a) for a in appointment_service.get_appointments()])
    except Exception:
        current_app.logger.exception('Could not load appointments')
        return jsonify(success=False, message='Could not load appointments.'), 500


@appointment_routes.route('/api/providers/<int:provider_uid>/addresses', methods=['GET'])
def api_provider_addresses(provider_uid):
    try:
        addresses = appointment_service.get_provider_addresses(provider_uid)
        return jsonify(success=True, addresses=[_appointment_json(a) for a in addresses])
    except Exception:
        current_app.logger.exception('Could not load provider addresses')
        return jsonify(success=False, message='Could not load provider addresses.'), 500


@appointment_routes.route('/new', methods=['GET', 'POST'])
def create():
    if request.method == 'POST':
        try:
            appointment_service.create_appointment(request.form)
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return jsonify(success=True, message='Appointment created successfully.')
            flash('Appointment created successfully.', 'success')
            return redirect(url_for('appointment_routes.index'))
        except ValueError as exc:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return jsonify(success=False, message=str(exc)), 400
            flash(str(exc), 'error')
        except Exception:
            current_app.logger.exception('Appointment creation failed')
            message = 'Appointment could not be created. Check the PyCharm Run console.'
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return jsonify(success=False, message=message), 500
            flash(message, 'error')
    return _form_page()


@appointment_routes.route('/<int:aid>/edit', methods=['GET', 'POST'])
def edit(aid):
    appointment = appointment_service.get_appointment(aid)
    if appointment is None:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify(success=False, message='Appointment not found.'), 404
        flash('Appointment not found.', 'error')
        return redirect(url_for('appointment_routes.index'))
    if request.method == 'POST':
        try:
            appointment_service.update_appointment(aid, request.form)
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return jsonify(success=True, message='Appointment updated successfully.')
            flash('Appointment updated successfully.', 'success')
            return redirect(url_for('appointment_routes.index'))
        except ValueError as exc:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return jsonify(success=False, message=str(exc)), 400
            flash(str(exc), 'error')
        except Exception:
            current_app.logger.exception('Appointment update failed')
            message = 'Appointment could not be updated. Check the PyCharm Run console.'
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return jsonify(success=False, message=message), 500
            flash(message, 'error')
    return _form_page(appointment, True)
