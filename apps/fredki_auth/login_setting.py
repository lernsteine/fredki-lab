"""
@project: FredKI Lab
@file: login_setting.py
@desc: Speichert und liefert die Anmeldeeinstellungen (Captcha, Kontosperre).

MaxKB liest diese Werte nur mit Lizenz aus einer eigenen Tabelle; ohne Lizenz gilt fest
"Captcha nach 1 Fehlversuch". Weil Programme wie die FredKI-Moodle-Plugins kein Captcha lösen
können, sperrte schon ein einziger Tippfehler ihre Anmeldung für 10 Minuten.

FredKI speichert die Werte in der vorhandenen Tabelle ``system_setting`` (eigener Typ, keine
Migration nötig) und gibt sie im selben Format wie MaxKB an die Anmeldung weiter.

Werte:
  max_attempts     Captcha ab so vielen Fehlversuchen (-1 = nie)
  failed_attempts  Konto sperren ab so vielen Fehlversuchen (-1 = nie)
  lock_time        Sperrdauer in Minuten
"""

from system_manage.models import SystemSetting

#: Eigener Typ in ``system_setting`` (MaxKB nutzt 0–2).
SETTING_TYPE = 100

#: Grundwerte, solange nichts gespeichert ist.
DEFAULTS = {"max_attempts": 5, "failed_attempts": 5, "lock_time": 10}

#: Kennzeichen, dass die Werte von FredKI stammen (die Anmeldung übernimmt dann auch die Sperrwerte).
MARKER = "fredki"


def _attempts(value, default: int) -> int:
    """Fehlversuche: -1 (aus) oder 1–10; 0 und ungültige Werte werden ersetzt."""
    try:
        value = int(value)
    except (TypeError, ValueError):
        return default
    if value == -1:
        return -1
    return min(10, max(1, value))


def _minutes(value, default: int) -> int:
    """Sperrdauer: 1–1440 Minuten."""
    try:
        value = int(value)
    except (TypeError, ValueError):
        return default
    return min(1440, max(1, value))


def normalise(data: dict) -> dict:
    """Bereinigte Werte aus beliebigen Eingaben (fehlende Werte = Grundwerte)."""
    data = data or {}
    return {
        "max_attempts": _attempts(data.get("max_attempts"), DEFAULTS["max_attempts"]),
        "failed_attempts": _attempts(data.get("failed_attempts"), DEFAULTS["failed_attempts"]),
        "lock_time": _minutes(data.get("lock_time"), DEFAULTS["lock_time"]),
    }


def get_login_setting() -> dict:
    """Anmeldeeinstellungen für ``LoginSerializer`` (mit Kennzeichen ``fredki``)."""
    try:
        setting = SystemSetting.objects.filter(type=SETTING_TYPE).first()
        meta = setting.meta if setting else {}
    except Exception:
        # Ohne Datenbank (z. B. beim Start) gelten die Grundwerte.
        meta = {}
    return {**normalise(meta), MARKER: True}


def save_login_setting(data: dict) -> dict:
    """Speichert die Anmeldeeinstellungen und gibt die gespeicherten Werte zurück."""
    values = normalise(data)
    SystemSetting.objects.update_or_create(type=SETTING_TYPE, defaults={"meta": values})
    return values
