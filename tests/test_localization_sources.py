from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import xml.etree.ElementTree as ET
from unittest.mock import patch

from scripts.sync_translation_sources import dynamic_sources, supplement_catalog
from scripts.update_translations import protect, restore, translate_fragments, validate_translation


class LocalizationSourceTests(unittest.TestCase):
    def test_nested_json_examples_keep_every_key_and_value_unchanged(self):
        source = 'Rules JSON: [{"name":"Allow staff","conditions":{"group":"staff"},"action":"allow"}]'
        masked, tokens = protect(source)
        self.assertIn('[{"name":"Allow staff","conditions":{"group":"staff"},"action":"allow"}]', tokens)
        translated = restore(masked.replace("Rules", "Regler"), tokens)
        validate_translation(source, translated)
        with self.assertRaises(RuntimeError):
            validate_translation(source, translated.replace('"action"', '"åtgärd"'))

    def test_protected_html_format_fields_urls_and_api_names_survive_translation(self):
        source = '<p>Load <b>ZCC</b> profiles for {name} via https://example.test/api.</p>'
        masked, tokens = protect(source)
        self.assertNotIn("<p>", masked)
        translated = restore(masked.replace("profiles for", "profiler för"), tokens)
        validate_translation(source, translated)
        self.assertIn("{name}", translated)
        self.assertIn("<b>ZCC</b>", translated)
        with self.assertRaises(RuntimeError):
            restore(masked.replace("__ZS_PROTECTED_0000__", ""), tokens)

    def test_fragment_fallback_keeps_markup_and_placeholders_outside_provider_text(self):
        source = "<p>Hello {name}.</p>"
        with patch("scripts.update_translations.translate_batch", return_value=["Hej"]) as provider:
            value = translate_fragments(source, "sv")
        self.assertEqual("<p>Hej {name}.</p>", value)
        self.assertEqual(["Hello"], provider.call_args.args[0])

    def test_api_names_can_have_non_latin_grammatical_suffixes(self):
        validate_translation("JSON field", "JSON필드")
        with self.assertRaises(RuntimeError):
            validate_translation("Field {name}", "Fält")

    def test_all_catalogs_include_dynamic_presets_and_correct_callback_contexts(self):
        root = Path(__file__).resolve().parents[1]
        for path in (root / "translations").glob("*.ts"):
            tree = ET.parse(path)
            contexts = {context.findtext("name"): {message.findtext("source"): message for message in context.findall("message")} for context in tree.findall("context")}
            for name, sources in dynamic_sources().items():
                self.assertTrue(sources <= contexts[name].keys(), (path, name))
            self.assertNotIn("owner", contexts)
            self.assertNotIn("window", contexts)
            self.assertIn("ZCC App Profiles", contexts["ZccProfilesDialog"])
            self.assertIn("Load app profiles", contexts["ZccProfilesDialog"])
            for messages in contexts.values():
                for source, message in messages.items():
                    translation = message.find("translation")
                    self.assertIsNotNone(translation, (path, source))
                    self.assertNotEqual("unfinished", translation.get("type"), (path, source))
                    validate_translation(source, "".join(translation.itertext()))

    def test_supplementing_a_catalog_preserves_existing_dynamic_translations(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "zscaler_api_client_sv.ts"
            path.write_text('<TS><context><name>MainWindow</name><message><source>ZIA · Create user</source><translation>ZIA · Skapa användare</translation></message></context></TS>')
            supplement_catalog(path)
            tree = ET.parse(path)
            before = deepcopy(tree.getroot())
            supplement_catalog(path)
            self.assertEqual(ET.tostring(before), ET.tostring(ET.parse(path).getroot()))


if __name__ == "__main__":
    unittest.main()
