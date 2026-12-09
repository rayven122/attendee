from unittest.mock import MagicMock
from django.test import SimpleTestCase
from bots.google_meet_bot_adapter.google_meet_ui_methods import GoogleMeetUIMethods


class GoogleMeetLoginGuardTests(SimpleTestCase):
    def test_google_confirmation_is_not_authenticated_even_with_cookie(self):
        driver = MagicMock()
        driver.current_url = 'https://accounts.google.com/v3/signin/confirmidentifier'
        driver.get_cookies.return_value = [{'name': 'SID'}]
        self.assertFalse(GoogleMeetUIMethods().has_google_cookies_that_indicate_logged_in(driver))

    def test_google_speedbump_is_not_authenticated_even_with_cookie(self):
        driver = MagicMock()
        driver.current_url = 'https://accounts.google.com/speedbump/samlconfirmaccount'
        driver.get_cookies.return_value = [{'name': 'SID'}]
        self.assertFalse(GoogleMeetUIMethods().has_google_cookies_that_indicate_logged_in(driver))

    def test_google_cookies_after_confirmation_can_be_accepted(self):
        driver = MagicMock()
        driver.current_url = 'https://myaccount.google.com/'
        driver.get_cookies.return_value = [{'name': 'SID'}]
        self.assertTrue(GoogleMeetUIMethods().has_google_cookies_that_indicate_logged_in(driver))
