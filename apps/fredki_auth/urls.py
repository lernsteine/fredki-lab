"""
@project: FredKI Lab
@file: urls.py
@desc: Anmeldeeinstellungen (eingebunden unter <admin>/api/).
"""

from django.urls import path

from . import views

app_name = "fredki_auth"

urlpatterns = [
    path("auth/setting", views.LoginSettingView.as_view(), name="login_setting"),
]
