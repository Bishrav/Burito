import unittest
import json
import io
import importlib.util
from pathlib import Path
import tempfile
from urllib.error import HTTPError
from unittest.mock import patch

if importlib.util.find_spec("textual"):
    from burito.tui import Backend, BuritoTUI, COMMANDS, speech_chunks
else:
    Backend = BuritoTUI = None
    COMMANDS = ()
    speech_chunks = None


if BuritoTUI is not None:
    class TuiTestApp(BuritoTUI):
        def on_mount(self):
            self.start_runtime = False
            super().on_mount()


@unittest.skipIf(BuritoTUI is None, "install optional Textual dependencies from requirements/tui.lock")
class TuiTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.config_dir = tempfile.TemporaryDirectory(prefix="burito-tui-test-")

    def tearDown(self):
        self.config_dir.cleanup()

    def make_app(self):
        app = TuiTestApp("http://127.0.0.1:8765", "burito-local:latest", 8192)
        app.start_runtime = False
        app.settings_path = Path(self.config_dir.name) / "terminal.json"
        return app

    async def test_backend_closes_error_response_body(self):
        body = io.BytesIO(b'{"error":"synthetic failure"}')
        error = HTTPError("http://127.0.0.1/", 503, "Unavailable", {}, body)
        with patch("burito.tui.urlopen", side_effect=error):
            with self.assertRaises(RuntimeError):
                Backend("http://127.0.0.1:8765").request("/synthetic")
        self.assertTrue(body.closed)

    async def test_terminal_layout_resizes_and_commands_do_not_delete_history(self):
        app = self.make_app()
        async with app.run_test(size=(80, 24)) as pilot:
            await pilot.pause()
            self.assertIsNotNone(app.query_one("#composer"))
            await pilot.resize_terminal(54, 16)
            self.assertIsNotNone(app.query_one("#nav-projects"))
            self.assertIsNotNone(app.query_one("#nav-memory"))
            self.assertIsNotNone(app.query_one("#nav-settings"))
            app._command("/help")
            await pilot.pause()
            self.assertTrue(any(command == "/resume" for command in COMMANDS))
            self.assertTrue(app.query("#messages .message-row"))
            app._command("/clear")
            await pilot.pause()
            self.assertEqual(len(app.query("#messages .message-row")), 0)

    async def test_old_backend_status_is_reported_as_restart_needed(self):
        app = self.make_app()
        async with app.run_test(size=(100, 30)) as pilot:
            app._update_status_widgets("READY", "burito-local:latest", "ready", "ready", "identity verified", None)
            self.assertIn("RESTART NEEDED", str(app.query_one("#status").render()))

    async def test_runtime_storage_mode_is_visible_in_diagnostics(self):
        app = self.make_app()
        async with app.run_test(size=(100, 30)) as pilot:
            app.runtime_status = {"storageMode": "standalone"}
            app._update_status_widgets("READY", "burito-local:latest", "ready", "ready",
                                       "identity verified", "not applicable")
            self.assertIn("standalone", str(app.query_one("#status").render()))
            self.assertIn("standalone", app.query_one("#diag-memory").content)

    async def test_preview_status_and_session_controls_never_read_personal_records(self):
        app = self.make_app()
        requests = []

        class Backend:
            def request(self, path, *args, **kwargs):
                requests.append(path)
                return {"conversations": [{"id": "private-session"}]}

        app.backend = Backend()
        async with app.run_test() as pilot:
            app._apply_runtime_status({"status": "ready", "model": "synthetic-model",
                                       "identity": {"core_identity": {"original_creator": "Bishrav Shiwakoti"}},
                                       "identityIntegrity": {"ok": True},
                                       "transcriptionAvailable": True, "synthesisAvailable": True})
            app._load_sessions()
            app._new_conversation()
            app.conversation = "private-session"
            app.query_one("#composer").text = "synthetic preview turn"
            app.action_send()
            await pilot.pause()
            self.assertEqual(requests, [])
            self.assertNotIn("private-session", str(app.query("#messages .message-row")))

    async def test_enter_sends_shift_enter_and_ctrl_j_add_newlines(self):
        app = self.make_app()
        app.allow_personal_records = True  # This test supplies a synthetic backend/session ID.
        app.conversation = "a" * 32
        app.sent = []
        app._send_worker = lambda *args: app.sent.append(args)
        async with app.run_test(size=(100, 30)) as pilot:
            await pilot.click("#composer")
            await pilot.press(*"first")
            await pilot.press("shift+enter")
            await pilot.press(*"second")
            self.assertEqual(app.query_one("#composer").text, "first\nsecond")
            self.assertEqual(app.sent, [])
            await pilot.press("ctrl+j")
            await pilot.press(*"third")
            self.assertEqual(app.query_one("#composer").text, "first\nsecond\nthird")
            await pilot.press("enter")
            await pilot.pause()
            self.assertEqual(len(app.sent), 1)
            self.assertEqual(app.sent[0][2], "first\nsecond\nthird")
            await pilot.press("enter")
            self.assertEqual(len(app.sent), 1)

    async def test_empty_enter_does_not_submit(self):
        app = self.make_app()
        app.allow_personal_records = True
        app.conversation = "a" * 32
        app.sent = []
        async with app.run_test() as pilot:
            await pilot.click("#composer")
            await pilot.press("enter")
            self.assertEqual(app.sent, [])

    async def test_density_toggle_collapses_and_expands_messages(self):
        app = self.make_app()
        async with app.run_test(size=(120, 32)) as pilot:
            app._add_message("BURITO", "A long answer that should be compactable.", "assistant")
            await pilot.click("#density-toggle")
            self.assertTrue(app.query_one(".message-row").has_class("compact"))
            await pilot.pause(0.4)
            await pilot.click("#density-toggle")
            self.assertFalse(app.query_one(".message-row").has_class("compact"))

    async def test_direct_creator_response_is_rendered_without_stream_delta(self):
        app = self.make_app()
        async with app.run_test() as pilot:
            await pilot.pause()
            app._complete_turn({"type": "done", "status": "completed",
                                "reply": "I was created by Bishrav Shiwakoti."})
            await pilot.pause()
            self.assertIn("Bishrav Shiwakoti", app.last_reply)
            self.assertIsNone(app.request_id)

    async def test_voice_toggle_is_visible_persisted_and_controls_automatic_speech(self):
        app = self.make_app()
        spoken = []
        async with app.run_test(size=(100, 30)) as pilot:
            self.assertIn("off", str(app.query_one("#voice-toggle").label).lower())
            await pilot.click("#voice-toggle")
            self.assertTrue(app.speech_enabled)
            self.assertIn("on", str(app.query_one("#voice-toggle").label).lower())
            self.assertTrue(json.loads(app.settings_path.read_text())["speak_responses"])
            app._start_speech = spoken.append
            app.request_id = "voice-turn"
            app._complete_turn({"type": "done", "status": "completed", "reply": "A grounded answer."},
                               "voice-turn")
            await pilot.pause()
            self.assertEqual(spoken, ["A grounded answer."])
            spoken.clear()
            await pilot.pause(0.2)
            await pilot.click("#voice-toggle")
            await pilot.pause()
            self.assertFalse(app.speech_enabled)
            app.request_id = "text-turn"
            app._complete_turn({"type": "done", "status": "completed", "reply": "Text only."}, "text-turn")
            self.assertEqual(spoken, [])

    async def test_voice_preference_restores_in_fresh_tui(self):
        app = self.make_app()
        async with app.run_test() as pilot:
            await pilot.click("#voice-toggle")
            self.assertTrue(app.speech_enabled)
        restored = self.make_app()
        async with restored.run_test() as pilot:
            await pilot.pause()
            self.assertTrue(restored.speech_enabled)
            self.assertIn("on", str(restored.query_one("#voice-toggle").label).lower())

    async def test_streaming_completion_attaches_controls_without_mount_lifecycle_error(self):
        app = self.make_app()
        async with app.run_test() as pilot:
            app.request_id, app.turn_busy = "request-1", True
            app._update_stream("A **streamed** reply", "request-1")
            await pilot.pause()
            app._complete_turn({"type": "done", "status": "completed",
                                "reply": "A **completed** reply"}, "request-1")
            await pilot.pause()
            row = app.query_one("#messages .message-row.assistant")
            self.assertEqual(row.query_one(".message-body").content.markup, "A **completed** reply")
            self.assertEqual(len(row.query(".reply-play")), 1)
            self.assertEqual(len(row.query(".reply-stop")), 1)
            self.assertEqual(len(row.query(".reply-copy")), 1)
            self.assertEqual(row.query_one(".reply-play").tooltip, "A **completed** reply")
            self.assertTrue(row.query_one(".message-actions").display)

    async def test_backend_stream_events_complete_a_message_once(self):
        app = self.make_app()
        app.allow_personal_records = True  # Backend events and session ID are synthetic.
        app.conversation = "a" * 32

        def stream(conversation, request_id, message, on_event, retry=None):
            on_event({"type": "start", "turnId": "turn-1"})
            on_event({"type": "delta", "text": "Grounded **reply**."})
            completed = {"type": "done", "status": "completed", "reply": "Grounded **reply**."}
            on_event(completed)
            on_event(completed)

        app.backend.stream = stream
        async with app.run_test() as pilot:
            app.query_one("#composer").text = "synthetic request"
            app.action_send()
            for _ in range(30):
                await pilot.pause(0.05)
                if not app.turn_busy:
                    break
            await pilot.pause()
            rows = app.query("#messages .message-row.assistant")
            self.assertEqual(len(rows), 1)
            self.assertEqual(app.last_reply, "Grounded **reply**.")
            self.assertEqual(rows[0].query_one(".message-body").content.markup, "Grounded **reply**.")
            self.assertEqual(len(rows[0].query(".reply-play")), 1)
            self.assertEqual(len(rows[0].query(".reply-stop")), 1)
            self.assertEqual(len(rows[0].query(".reply-copy")), 1)
            self.assertEqual(rows[0].query_one(".reply-copy").tooltip, "Grounded **reply**.")

    async def test_multiple_turns_duplicate_completion_and_conversation_switch(self):
        app = self.make_app()
        async with app.run_test() as pilot:
            for request_id, reply in (("request-1", "First answer"), ("request-2", "Second answer")):
                app.request_id, app.turn_busy = request_id, True
                app._update_stream(reply, request_id)
                app._complete_turn({"type": "done", "status": "completed", "reply": reply}, request_id)
                await pilot.pause()
            app.request_id = "request-3"
            app._complete_turn({"type": "done", "status": "completed", "reply": "Stale duplicate"}, "request-2")
            await pilot.pause()
            rows = app.query("#messages .message-row.assistant")
            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[0].query_one(".reply-play").tooltip, "First answer")
            self.assertEqual(rows[1].query_one(".reply-play").tooltip, "Second answer")
            app.request_id = None
            app.turn_busy = False
            app._resume("b" * 32, {"title": "Other session", "turns": []})
            await pilot.pause()
            self.assertEqual(app.conversation, "b" * 32)
            self.assertEqual(len(app.query("#messages .message-row")), 0)

    async def test_late_stream_and_completion_after_cancellation_are_ignored(self):
        app = self.make_app()
        app.allow_personal_records = True
        async with app.run_test() as pilot:
            app.request_id, app.turn_busy = "cancel-me", True
            app._update_stream("Partial response", "cancel-me")
            await pilot.pause()
            app._stop_worker = lambda *args: None
            app.action_cancel_operation()
            app._update_stream("Late private text", "cancel-me")
            app._complete_turn({"type": "done", "status": "completed",
                                "reply": "Late private text"}, "cancel-me")
            await pilot.pause()
            self.assertEqual(len(app.query("#messages .message-row.assistant")), 1)
            row = app.query_one("#messages .message-row.assistant")
            self.assertFalse(row.query_one(".message-actions").display)
            self.assertIsNone(app.request_id)
            self.assertFalse(app.turn_busy)
            app.conversation = "c" * 32
            app.query_one("#composer").text = "Next turn"
            sent = []
            app._send_worker = lambda *args: sent.append(args)
            app.action_send()
            self.assertTrue(app.turn_busy)
            self.assertEqual(sent[0][2], "Next turn")
            app._complete_turn({"type": "done", "status": "completed", "reply": "Next reply"},
                               sent[0][1])
            await pilot.pause()
            self.assertEqual(len(app.query("#messages .message-row.assistant")), 2)

    async def test_error_completion_has_no_reply_controls_or_traceback(self):
        app = self.make_app()
        async with app.run_test() as pilot:
            app.request_id, app.turn_busy = "error-turn", True
            app.last_user_message = "Try again"
            app._update_stream("Partial answer", "error-turn")
            app._complete_turn({"type": "done", "status": "failed", "reply": "Partial answer",
                                "detail": "Private backend detail"}, "error-turn")
            await pilot.pause()
            self.assertFalse(app.query_one("#messages .message-row.assistant .message-actions").display)
            self.assertNotIn("Private backend detail", str(app.query_one("#status").render()))
            self.assertNotIn("Traceback", str(app.query_one("#status").render()))
            self.assertTrue(app.query_one("#retry-turn").display)

    async def test_ctrl_q_shuts_down_without_a_traceback(self):
        app = self.make_app()
        async with app.run_test() as pilot:
            await pilot.press("ctrl+q")
            await pilot.pause()
            self.assertFalse(app.is_running)

    def test_terminal_client_rejects_non_loopback_runtime(self):
        with self.assertRaises(ValueError):
            Backend("http://example.com:8765")

    def test_native_speech_chunks_fit_the_synthesis_api_byte_limit(self):
        chunks = speech_chunks(("hello world " * 400) + "नमस्ते")
        self.assertGreater(len(chunks), 1)
        self.assertTrue(all(len(chunk.encode("utf-8")) <= 2200 for chunk in chunks))


if __name__ == "__main__":
    unittest.main()
