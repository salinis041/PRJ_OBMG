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
    if not time_value:
        raise ValueError('Appointment time is required.')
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

    # The coordinator form uses one radio group, not nine independent checkboxes.
    reason_codes = {
        'established': 'EST',
        'discharge': 'DIS',
        'in_network': 'NET',
        'restricted_insurance': 'RES',
        'chosen_patient': 'PAT',
        'assigned_insurance': 'INS',
        'availability': 'AVL',
        'far_hospital': 'FAR',
        'chosen_pcp': 'PCP',
    }
    selected_reason = form.get('provider_selection_reason', '').strip()
    if selected_reason not in reason_codes:
        selected_reason = None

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
        'established': 'Y' if selected_reason == 'established' else 'N',
        'discharge': 'Y' if selected_reason == 'discharge' else 'N',
        'in_network': 'Y' if selected_reason == 'in_network' else 'N',
        'restricted_insurance': 'Y' if selected_reason == 'restricted_insurance' else 'N',
        'chosen_patient': 'Y' if selected_reason == 'chosen_patient' else 'N',
        'assigned_insurance': 'Y' if selected_reason == 'assigned_insurance' else 'N',
        'availability': 'Y' if selected_reason == 'availability' else 'N',
        'far_hospital': 'Y' if selected_reason == 'far_hospital' else 'N',
        'chosen_pcp': 'Y' if selected_reason == 'chosen_pcp' else 'N',
        'selection_notes': form.get('selection_notes', '').strip() or None,
        'provider_selection': reason_codes.get(selected_reason) if selected_reason else None,
    }


def create_appointment(form, user_id=None):
    appointment_repository.save_appointment(parse_form(form), user_id=user_id)


def update_appointment(aid, form, user_id=None):
    appointment_repository.save_appointment(parse_form(form), user_id=user_id, aid=aid)
