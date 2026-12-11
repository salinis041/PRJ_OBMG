from datetime import datetime
from repository import appointment_repository


def get_providers():
    return appointment_repository.list_providers()


def get_provider_addresses(provider_uid):
    return appointment_repository.list_provider_addresses(provider_uid)


def get_appointments(acct=None):
    return appointment_repository.list_appointments(acct=acct)


def get_appointment(aid):
    return appointment_repository.get_appointment(aid)


def _flag(form, name):
    return 'Y' if form.get(name) == 'on' else 'N'


def parse_form(form):
    date_value = form.get('app_date', '').strip()
    if not date_value:
        raise ValueError('Appointment date is required.')
    try:
        datetime.strptime(date_value, '%Y-%m-%d')
    except ValueError:
        raise ValueError('Enter a valid appointment date.')
    provider = form.get('provider_id', '').strip()
    if not provider.isdigit():
        raise ValueError('Please select a provider.')
    provider_uid = int(provider)
    # Specialty is authoritative provider data; never trust a value posted by the browser.
    specialty = appointment_repository.get_provider_specialty(provider_uid)
    pad_id_value = form.get('pad_id', '').strip()

    if not pad_id_value or not pad_id_value.isdigit():
        raise ValueError('Please select a practice address.')

    pad_id = int(pad_id_value)

    if not appointment_repository.provider_address_belongs_to_provider(
            int(provider), pad_id
    ):
        raise ValueError('The selected address does not belong to this provider.')
    record_type = form.get('record_type', 'N').strip().upper()
    if record_type not in ('N', 'L'):
        raise ValueError('Select a valid record type.')

    time_value = form.get('app_time', '').strip()
    if time_value:
        parsed_time = None
        for time_format in ('%I:%M %p', '%I:%M%p', '%H:%M'):
            try:
                parsed_time = datetime.strptime(time_value.upper(), time_format).time()
                break
            except ValueError:
                continue
        if parsed_time is None:
            raise ValueError('Enter appointment time like 04:30 PM.')
        time_value = parsed_time
    else:
        time_value = None

    return {
        'acct': form.get('acct', '').strip() or None,
        'mrn': form.get('mrn', '').strip() or None,
        'record_type': record_type,
        'provider_id': provider_uid,
        'pad_id': pad_id,
        'address': form.get('address', '').strip() or None,
        'date': date_value,
        'time': time_value,
        'speciality': specialty or None,
        'status': form.get('app_status', '').strip() or 'Pending',
        'instructions': form.get('app_instr', '').strip() or None,
        'established': _flag(form, 'established'),
        'discharge': _flag(form, 'discharge'),
        'in_network': _flag(form, 'in_network'),
        'restricted_insurance': _flag(form, 'restricted_insurance'),
        'chosen_patient': _flag(form, 'chosen_patient'),
        'assigned_insurance': _flag(form, 'assigned_insurance'),
        'availability': _flag(form, 'availability'),
        'far_hospital': _flag(form, 'far_hospital'),
        'chosen_pcp': _flag(form, 'chosen_pcp'),
        'selection_notes': form.get('selection_notes', '').strip() or None,
    }


def create_appointment(form, user_id=None):
    appointment_repository.save_appointment(parse_form(form), user_id=user_id)


def update_appointment(aid, form, user_id=None):
    appointment_repository.save_appointment(parse_form(form), user_id=user_id, aid=aid)
