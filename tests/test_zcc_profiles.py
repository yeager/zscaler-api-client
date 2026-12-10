import unittest
from unittest.mock import patch

from PySide6.QtCore import QCoreApplication, QEvent
from PySide6.QtWidgets import QApplication

import zscaler_api_client as client
from zcc_profile_services import zcc_profile_records, zcc_forwarding_links, zcc_forwarding_sections


class ProfileInterpretationTests(unittest.TestCase):
    def test_explicit_id_matches_preserve_both_snapshots_and_all_actions(self):
        embedded = {"id": "42", "name": "Embedded", "forwardingProfileActions": [{"networkType": "A", "customSetting": {"enabled": False}}, {"networkType": "B"}], "forwardingProfileZpaActions": [{"networkType": "C"}]}
        inventory = {**embedded, "id": 42, "name": "Renamed", "forwardingProfileActions": [{"networkType": "X"}]}
        links = zcc_forwarding_links({"onNetPolicy": embedded}, [inventory])
        self.assertEqual("matched", links[0]["state"])
        self.assertTrue(links[0]["settings_differ"])
        sections = zcc_forwarding_sections(links[0]["embedded"])
        self.assertEqual(2, len(sections["zia"]))
        self.assertIs(False, sections["zia"][0]["customSetting"]["enabled"])
        self.assertEqual("C", sections["zpa"][0]["networkType"])
        links[0]["embedded"]["name"] = "Changed locally"
        self.assertEqual("Embedded", embedded["name"])

    def test_names_never_establish_associations_and_conflicting_ids_are_explicit(self):
        self.assertEqual([], zcc_forwarding_links({"name": "Same"}, [{"id": 1, "name": "Same"}]))
        links = zcc_forwarding_links({"onNetPolicy": {"id": 1}, "forwardingProfileId": 2}, [{"id": 2}])
        self.assertEqual(["conflict", "conflict"], [link["state"] for link in links])

    def test_duplicate_inventory_ids_and_missing_action_fields_are_not_guessed(self):
        links = zcc_forwarding_links({"forwardingProfileId": 1}, [{"id": 1}, {"id": "1"}])
        self.assertEqual("ambiguous", links[0]["state"])
        self.assertIsNone(links[0]["inventory"])
        self.assertIsNone(zcc_forwarding_sections({})["zia"])
        self.assertEqual([], zcc_forwarding_sections({"forwardingProfileActions": []})["zia"])

    def test_collection_envelopes_do_not_silently_accept_unrecognized_responses(self):
        self.assertEqual([{"id": 1}], zcc_profile_records({"policies": [{"id": 1}], "_status_code": 200}, "apps"))
        self.assertEqual([], zcc_profile_records({"_payload": []}, "forwarding"))
        with self.assertRaises(ValueError):
            zcc_profile_records({"message": "denied"}, "apps")


class ProfileViewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.window = client.MainWindow()
        self.window.oneapi_token = "test-oneapi-token"
        self.dialog = client.ZccProfilesDialog(self.window)
        self.dialog.connection.setCurrentIndex(0)
        self.dialog.show()
        self.app.processEvents()

    def tearDown(self):
        self.dialog.close()
        self.window.close()
        self.window.deleteLater()
        QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
        self.app.processEvents()

    def deliver(self, responses):
        self.dialog._request_context = self.dialog._context()
        self.dialog._data_context = self.dialog._context()
        self.dialog._receive_profiles({"results": responses})

    def test_loading_is_opt_in_get_only_with_the_correct_oneapi_token(self):
        with patch.object(client, "ApiWorker") as worker_type:
            worker_type.return_value.isRunning.return_value = False
            self.dialog._load_profiles()
            requests = worker_type.call_args.args[0]
            self.assertEqual(2, len(requests))
            for request in requests:
                self.assertEqual("GET", request["method"])
                self.assertEqual("Bearer test-oneapi-token", request["headers"]["Authorization"])
                self.assertIn("/zcc/papi/public/v1/", request["url"])
                self.assertNotIn("page=", request["url"])
            self.dialog._settle_worker()

    def test_native_worker_delivers_both_pages_and_is_released_after_finishing(self):
        import time
        responses = [{"policies": [{"id": 1, "onNetPolicy": {"id": 42}}]}, {"_payload": [{"id": 42, "forwardingProfileActions": [], "forwardingProfileZpaActions": []}]}]
        with patch.object(client.ApiWorker, "_make_request", side_effect=responses):
            self.dialog._load_profiles()
            deadline = time.monotonic() + 5
            while self.dialog.worker is not None and time.monotonic() < deadline:
                self.app.processEvents()
                time.sleep(0.005)
        self.assertIsNone(self.dialog.worker)
        self.assertEqual(1, len(self.dialog.apps))
        self.assertEqual(2, self.dialog.configuration_source.count())
        self.assertTrue(self.dialog.refresh_button.isEnabled())

    def test_legacy_requests_use_auth_token_and_explicit_page_zero(self):
        settings = self.dialog.settings
        previous = settings.value("zcc/cloud", None)
        try:
            settings.setValue("zcc/cloud", "mobile.example.test")
            self.window.zcc_token = "test-zcc-token"
            self.dialog.connection.setCurrentIndex(1)
            self.dialog.app_page_enabled.setChecked(True)
            with patch.object(client, "ApiWorker") as worker_type:
                worker_type.return_value.isRunning.return_value = False
                self.dialog._load_profiles()
                request = worker_type.call_args.args[0][0]
                self.assertTrue(request["url"].startswith("https://mobile.example.test/papi/"))
                self.assertIn("page=0", request["url"])
                self.assertEqual("test-zcc-token", request["headers"]["auth-token"])
                self.assertNotIn("Authorization", request["headers"])
                self.dialog._settle_worker()
        finally:
            settings.remove("zcc/cloud") if previous is None else settings.setValue("zcc/cloud", previous)

    def test_view_selects_profile_and_preserves_every_zia_and_zpa_action(self):
        profile = {"id": 11, "name": "Remote", "onNetPolicy": {"id": 42, "name": "Forward", "forwardingProfileActions": [{"networkType": "TRUSTED", "customPac": "function FindProxyForURL() {}"}, {"networkType": "OTHER", "customFlag": False}], "forwardingProfileZpaActions": [{"networkType": "VPN", "partnerInfo": {"primaryTransport": "DTLS"}}]}}
        self.deliver([{"success": True, "request": {"_zcc_resource": "apps"}, "data": {"policies": [profile]}}])
        self.assertEqual(1, self.dialog.app_choice.count())
        self.assertEqual(2, self.dialog.trees["zia"].topLevelItemCount())
        self.assertEqual(1, self.dialog.trees["zpa"].topLevelItemCount())
        self.assertIn("Embedded", self.dialog.association.text())
        self.window._clear_sessions(record_audit=False)
        self.assertEqual(0, self.dialog.app_choice.count())
        self.assertEqual([], self.dialog.apps)
        self.assertEqual(0, self.dialog.trees["zia"].topLevelItemCount())

    def test_late_response_after_context_invalidation_is_discarded(self):
        context = self.dialog._context()
        self.dialog._invalidate_context()
        self.dialog._receive_profiles({"results": [{"success": True, "request": {"_zcc_resource": "apps"}, "data": {"policies": [{"id": "other-tenant"}]}}]})
        self.assertIsNone(self.dialog._data_context)
        self.assertEqual([], self.dialog.apps)
        self.assertNotEqual(context, self.dialog._request_context)

    def test_missing_authentication_never_starts_a_worker(self):
        self.window.oneapi_token = None
        with patch.object(client, "ApiWorker") as worker:
            self.dialog._load_profiles()
        worker.assert_not_called()
        self.assertIn("Authenticate", self.dialog.status.text())

    def test_inventory_and_embedded_sources_remain_separately_selectable(self):
        embedded = {"id": 42, "forwardingProfileActions": [{"networkType": "EMBEDDED"}]}
        inventory = {"id": "42", "forwardingProfileActions": [{"networkType": "INVENTORY"}]}
        self.deliver([
            {"success": True, "request": {"_zcc_resource": "apps"}, "data": {"policies": [{"id": 1, "onNetPolicy": embedded}]}},
            {"success": True, "request": {"_zcc_resource": "forwarding"}, "data": {"_payload": [inventory]}},
        ])
        self.assertEqual(2, self.dialog.configuration_source.count())
        self.assertIn("differ", self.dialog.association.text())
        self.dialog.configuration_source.setCurrentIndex(1)
        self.assertEqual('"INVENTORY"', self.dialog.trees["zia"].topLevelItem(0).child(0).text(1))

    def test_sensitive_settings_are_masked_in_every_tree(self):
        tree = self.dialog.trees["zia"]
        self.dialog._populate_tree(tree, [{"password": "never-display", "client_secret": "never-display", "customSetting": False}])
        text = " ".join(tree.topLevelItem(0).child(index).text(1) for index in range(tree.topLevelItem(0).childCount()))
        self.assertNotIn("never-display", text)
        self.assertIn("false", text)

    def test_closing_an_active_view_requests_cancellation_without_destroying_worker(self):
        from unittest.mock import MagicMock
        worker = MagicMock()
        worker.isRunning.return_value = True
        self.dialog.worker = worker
        self.dialog.close()
        worker.requestInterruption.assert_called()
        self.assertIs(worker, self.dialog.worker)
        worker.isRunning.return_value = False
        self.dialog._settle_worker()

    def test_english_is_the_initial_language_and_explicit_locale_is_preserved(self):
        self.assertEqual("en", client.resolve_startup_language(None, "sv_SE"))
        self.assertEqual("sv", client.resolve_startup_language("sv", "en_US"))
        self.assertEqual("sv", client.resolve_startup_language("system", "sv_SE"))

    def test_setting_details_clear_when_session_changes(self):
        item = client.QTreeWidgetItem(["hostname", '"private.example.test"'])
        def while_open():
            dialog = self.dialog._setting_dialog
            self.window._clear_sessions(record_audit=False)
            self.assertEqual("", dialog.findChild(client.QPlainTextEdit).toPlainText())
        with patch.object(client.QDialog, "exec", side_effect=while_open):
            self.dialog._show_setting(item, 1)
        self.assertIsNone(self.dialog._setting_dialog)

    def test_detail_copy_applies_clipboard_privacy(self):
        settings = self.dialog.settings
        previous = settings.value("privacy/mode", None)
        try:
            settings.setValue("privacy/mode", "external")
            editor = client.ProfileSettingTextEdit("hostname", settings, self.dialog)
            editor.setPlainText("private.example.test")
            editor.selectAll()
            with patch.object(client.QApplication, "clipboard") as clipboard, patch.object(client, "privacy_salt", return_value="a" * 64):
                editor.copy()
            self.assertNotIn("private.example.test", clipboard.return_value.setText.call_args.args[0])
        finally:
            settings.remove("privacy/mode") if previous is None else settings.setValue("privacy/mode", previous)

    def test_token_change_discards_retained_data_even_without_a_signal(self):
        self.dialog.apps = [{"id": "previous-session"}]
        self.dialog._data_context = self.dialog._context()
        self.window.oneapi_token = "replacement-token"
        self.dialog._check_context()
        self.assertEqual([], self.dialog.apps)
        self.assertIsNone(self.dialog._data_context)


if __name__ == "__main__":
    unittest.main()
