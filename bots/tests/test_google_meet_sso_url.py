from django.test import SimpleTestCase, override_settings
from django.urls import reverse

from bots.bot_sso_utils import get_google_meet_set_cookie_url, get_google_meet_sign_in_session_cookie_cdp_params, google_meet_sso_host


class GoogleMeetSsoUrlTests(SimpleTestCase):
    @override_settings(SITE_DOMAIN="legacy.example.com", INTERNAL_SITE_DOMAIN=None, GOOGLE_MEET_SSO_BASE_URL="")
    def test_default_preserves_legacy_cookie_url(self):
        self.assertEqual(get_google_meet_sign_in_session_cookie_cdp_params("test")["url"], "https://legacy.example.com/")
        self.assertEqual(google_meet_sso_host(), "legacy.example.com")

    @override_settings(SITE_DOMAIN="legacy.example.com", INTERNAL_SITE_DOMAIN=None, GOOGLE_MEET_SSO_BASE_URL="https://mtg.example.com/attendee")
    def test_configured_base_applies_to_cookie_and_fallback(self):
        cookie = get_google_meet_sign_in_session_cookie_cdp_params("test")
        self.assertEqual(cookie["url"], "https://mtg.example.com/attendee/")
        self.assertEqual(cookie["path"], "/")
        self.assertEqual(google_meet_sso_host(), "mtg.example.com")
        self.assertEqual(get_google_meet_set_cookie_url("test"), "https://mtg.example.com/attendee" + reverse("bot_sso:google_meet_set_cookie") + "?session_id=test")

    @override_settings(GOOGLE_MEET_SSO_BASE_URL="https://example.com/attendee?unsafe=1")
    def test_rejects_unsafe_base(self):
        with self.assertRaises(ValueError):
            get_google_meet_set_cookie_url("test")
