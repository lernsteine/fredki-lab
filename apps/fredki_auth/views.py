"""
@project: FredKI Lab
@file: views.py
@desc: Schnittstelle der Seite "Anmeldeeinstellungen" (GET/PUT <admin>/api/auth/setting).

Gleiche Adresse und gleiches Format wie in MaxKB mit Lizenz, damit die vorhandene Oberfläche
funktioniert. Nur Captcha und Kontosperre werden gespeichert; Anmeldemethoden und Rollen
für Fremdsysteme gibt es ohne Lizenz nicht (Rückgabe: nur lokale Anmeldung).
"""

from common.auth import TokenAuth
from common.auth.authentication import has_permissions
from common.auth.constants.permission_constants import PermissionConstants
from common.auth.constants.role_constants import RoleConstants
from common.result import result
from rest_framework.request import Request
from rest_framework.views import APIView

from .login_setting import get_login_setting, save_login_setting


def _payload(values: dict) -> dict:
    return {
        "login_methods": ["LOCAL"],
        "default_value": "LOCAL",
        "max_attempts": values["max_attempts"],
        "failed_attempts": values["failed_attempts"],
        "lock_time": values["lock_time"],
        "system_options": [{"value": "LOCAL", "label": "LOCAL"}],
    }


class LoginSettingView(APIView):
    authentication_classes = [TokenAuth]

    @has_permissions(PermissionConstants.LOGIN_AUTH_READ, RoleConstants.ADMIN)
    def get(self, request: Request):
        return result.success(_payload(get_login_setting()))

    @has_permissions(PermissionConstants.LOGIN_AUTH_EDIT, RoleConstants.ADMIN)
    def put(self, request: Request):
        return result.success(_payload(save_login_setting(request.data)))
