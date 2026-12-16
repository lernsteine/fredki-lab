from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from common.exception.app_exception import AppApiException
from django.test import SimpleTestCase
from fredki_auth import login_setting
from users.serializers.login import LoginSerializer


class NormaliseTests(SimpleTestCase):
    def test_defaults_without_values(self):
        self.assertEqual(login_setting.normalise({}), {"max_attempts": 5, "failed_attempts": 5, "lock_time": 10})

    def test_values_are_limited(self):
        values = login_setting.normalise({"max_attempts": 0, "failed_attempts": 99, "lock_time": 0})
        self.assertEqual(values, {"max_attempts": 1, "failed_attempts": 10, "lock_time": 1})

    def test_minus_one_switches_off(self):
        values = login_setting.normalise({"max_attempts": -1, "failed_attempts": "-1", "lock_time": "15"})
        self.assertEqual(values, {"max_attempts": -1, "failed_attempts": -1, "lock_time": 15})

    def test_invalid_values_fall_back(self):
        values = login_setting.normalise({"max_attempts": "abc", "failed_attempts": None, "lock_time": []})
        self.assertEqual(values, login_setting.DEFAULTS)


class GetLoginSettingTests(SimpleTestCase):
    def test_stored_values_are_used(self):
        stored = SimpleNamespace(meta={"max_attempts": 3, "failed_attempts": 6, "lock_time": 20})
        query = MagicMock()
        query.filter.return_value.first.return_value = stored
        with patch.object(login_setting.SystemSetting, "objects", query):
            values = login_setting.get_login_setting()
        query.filter.assert_called_once_with(type=login_setting.SETTING_TYPE)
        self.assertEqual(values, {"max_attempts": 3, "failed_attempts": 6, "lock_time": 20, "fredki": True})

    def test_defaults_without_record_or_database(self):
        query = MagicMock()
        query.filter.side_effect = RuntimeError("no database")
        with patch.object(login_setting.SystemSetting, "objects", query):
            values = login_setting.get_login_setting()
        self.assertEqual(values["max_attempts"], 5)
        self.assertTrue(values["fredki"])

    def test_login_serializer_uses_fredki_setting_without_licence_model(self):
        with (
            patch("users.serializers.login.DatabaseModelManage.get_model", return_value=None),
            patch.object(login_setting, "get_login_setting", return_value={"max_attempts": 4, "fredki": True}),
        ):
            self.assertEqual(LoginSerializer.get_auth_setting(), {"max_attempts": 4, "fredki": True})


class LoginTests(SimpleTestCase):
    """Ein Tippfehler darf Programme (Moodle-Plugins) nicht sofort per Captcha aussperren."""

    def _login(self, setting, fail_count):
        data = {"username": "service", "password": "Password1!"}
        with (
            patch.object(LoginSerializer, "get_auth_setting", return_value=setting),
            patch("users.serializers.login.DatabaseModelManage.get_model", return_value=None),
            patch.object(LoginSerializer, "_is_account_locked", return_value=False) as locked,
            patch("users.serializers.login.cache.get", return_value=fail_count),
            patch.object(LoginSerializer, "_authenticate", return_value=SimpleNamespace(id="user-id", is_active=True)),
            patch.object(LoginSerializer, "_issue_token", return_value="token"),
            patch("users.serializers.login.cache.delete"),
        ):
            return LoginSerializer.login(data), locked

    def test_no_captcha_after_one_failure(self):
        result, _ = self._login({**login_setting.DEFAULTS, "fredki": True}, fail_count=1)
        self.assertEqual(result, {"token": "token"})

    def test_captcha_after_configured_failures(self):
        with self.assertRaises(AppApiException):
            self._login({**login_setting.DEFAULTS, "fredki": True}, fail_count=5)

    def test_lock_settings_are_used_without_licence(self):
        _, locked = self._login({"max_attempts": -1, "failed_attempts": 8, "lock_time": 30, "fredki": True}, 0)
        locked.assert_called_once_with("service", 8)
