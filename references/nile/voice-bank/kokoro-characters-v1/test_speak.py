import contextlib
import importlib.util
import io
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch


SPEC = importlib.util.spec_from_file_location("character_speak", Path(__file__).with_name("speak.py"))
speak = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(speak)


class CharacterSpeakTests(unittest.TestCase):
    def invoke(self, arguments):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            speak.main(arguments)
        return json.loads(output.getvalue())

    @patch.object(speak.subprocess, "check_output")
    def test_list_does_not_invoke_adapter(self, execute):
        profiles = self.invoke(["--list"])
        self.assertEqual(len(profiles), 8)
        self.assertIn("narator_hangat", [profile["id"] for profile in profiles])
        execute.assert_not_called()

    @patch.object(speak.subprocess, "check_output")
    def test_indonesian_rejected_before_adapter(self, execute):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error:
            speak.main(["--language", "id"])
        self.assertEqual(error.exception.code, 2)
        execute.assert_not_called()

    @patch.object(speak.subprocess, "check_output")
    def test_unknown_profile_rejected_before_adapter(self, execute):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error:
            speak.main(["--profile", "missing", "--language", "en", "--project", "film", "--input-file", "line.txt"])
        self.assertEqual(error.exception.code, 2)
        execute.assert_not_called()

    @patch.object(speak.subprocess, "check_output", return_value='{"cache_hit": true, "words": []}')
    def test_profile_delegates_to_checked_adapter(self, execute):
        cue = self.invoke(["--profile", "narator_hangat", "--language", "en", "--project", "film", "--input-file", "line.txt", "--start", "2.25", "--speaker", "host"])
        command = execute.call_args.args[0]
        self.assertEqual(command[:2], [sys.executable, str(speak.ROOT / "scripts/kokoro_narration.py")])
        for flag, expected in [("--voice", "af_heart"), ("--speed", "0.98"), ("--start", "2.25"), ("--speaker", "host"), ("--cue-id", "line")]:
            self.assertEqual(command[command.index(flag) + 1], expected)
        self.assertTrue(execute.call_args.kwargs["text"])
        self.assertTrue(cue["cache_hit"])
        self.assertEqual(cue["language"], "en")
        self.assertFalse(cue["human_clone"])

    @patch.object(speak.subprocess, "check_output")
    def test_language_required_for_generation(self, execute):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            speak.main(["--profile", "narator_hangat", "--project", "film", "--input-file", "line.txt"])
        execute.assert_not_called()

    @patch.object(speak.subprocess, "check_output")
    def test_changed_voice_asset_rejected_before_adapter(self, execute):
        with patch.object(speak.hashlib, "sha256") as digest:
            digest.return_value.hexdigest.return_value = "changed"
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                speak.main(["--profile", "narator_hangat", "--language", "en", "--project", "film", "--input-file", "line.txt"])
        execute.assert_not_called()


if __name__ == "__main__":
    unittest.main()
