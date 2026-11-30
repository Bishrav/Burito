import http.client
from http.server import ThreadingHTTPServer
import json
import os
import queue
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch
from urllib.parse import urlsplit

from burito import desktop, doctor, memory, web
from burito.windows import WindowBridgeError


class DesktopAdapterTests(unittest.TestCase):
    def test_hyprland_active_window_and_approved_focus(self):
        row = {"mapped": True, "stableId": "42", "class": "synthetic",
               "title": "Demo", "workspace": {"name": "2", "id": 2}}

        def reply(*args):
            if args[0] == "eval":
                self.assertIn('window = "stableid:42"', args[1])
                return "ok\n"
            return json.dumps({"clients": [row], "activewindow": row,
                               "activeworkspace": row["workspace"]}[args[1]])

        with patch("burito.desktop.provider", return_value="hyprland"), \
             patch("burito.desktop._hyprctl", side_effect=reply) as ipc:
            snapshot = desktop.list_windows()
            self.assertEqual(snapshot["provider"], "hyprland")
            window = snapshot["windows"][0]
            self.assertTrue(window["active"])
            self.assertTrue(window["onCurrentDesktop"])
            self.assertIsNone(window["minimized"])
            self.assertEqual(desktop.focus_window("hyprland:42")["window"], window)
            calls = ipc.call_count
            with self.assertRaises(WindowBridgeError):
                desktop.focus_window('hyprland:42"); fake("')
            self.assertEqual(ipc.call_count, calls)

    def test_kwin_fallback_keeps_existing_window_contract(self):
        expected = {"windows": [{"internalId": "a" * 36}]}
        with patch("burito.desktop.provider", return_value="kwin"), \
             patch("burito.windows.list_windows", return_value=expected), \
             patch("burito.windows.focus_window", return_value={"status": "focused"}) as focus:
            self.assertEqual(desktop.list_windows(), {**expected, "provider": "kwin"})
            self.assertEqual(desktop.focus_window("a" * 36), {"status": "focused"})
            focus.assert_called_once_with("a" * 36)


class BrainMountTests(unittest.TestCase):
    def test_brain_status_rejects_symlink_mount_path(self):
        with tempfile.TemporaryDirectory() as temporary:
            actual = Path(temporary) / "actual"
            actual.mkdir()
            alias = Path(temporary) / "alias"
            alias.symlink_to(actual, target_is_directory=True)
            with patch.object(memory, "BRAIN_MOUNT", alias), patch.object(memory, "BRAIN_UUID", "expected"):
                self.assertEqual(memory.brain_status(), "invalid_mount_path")

    def test_portable_brain_accepts_explicit_mount_and_expected_uuid(self):
        environment = {**os.environ, "BURITO_BRAIN_MOUNT": "/synthetic/portable-brain",
                       "BURITO_BRAIN_UUID": "synthetic-volume"}
        environment.pop("BURITO_DATA_DIR", None)
        result = subprocess.run(
            [sys.executable, "-c", "from burito.memory import BRAIN_MOUNT,BRAIN_UUID; print(f'{BRAIN_MOUNT}|{BRAIN_UUID}')"],
            cwd=Path(__file__).resolve().parents[1], env=environment,
            capture_output=True, text=True, check=True,
        )
        self.assertEqual(result.stdout.strip(), "/synthetic/portable-brain|synthetic-volume")

    def test_custom_portable_mount_without_expected_uuid_fails_closed(self):
        environment = {**os.environ, "BURITO_BRAIN_MOUNT": "/synthetic/portable-brain"}
        environment.pop("BURITO_BRAIN_UUID", None)
        result = subprocess.run(
            [sys.executable, "-c", "from burito.memory import brain_status; print(brain_status())"],
            cwd=Path(__file__).resolve().parents[1], env=environment,
            capture_output=True, text=True, check=True,
        )
        self.assertEqual(result.stdout.strip(), "identity_not_configured")

    def test_web_cli_passes_only_explicit_cognitive_scopes(self):
        with patch("burito.web.serve") as serve:
            from burito.__main__ import main
            self.assertEqual(main(["web", "--model", "synthetic-model", "--context-tokens", "8192",
                                   "--temporary-data", "--include-project", "--include-experiences",
                                   "--include-academy"]), 0)
        options = serve.call_args.kwargs
        self.assertTrue(options["include_project"])
        self.assertTrue(options["include_experiences"])
        self.assertTrue(options["include_academy"])
        self.assertFalse(options["include_personal"])
        self.assertEqual(options["storage_mode"], "portable")

    def test_standalone_web_mode_does_not_require_the_external_brain(self):
        class ReachedMemory(Exception):
            pass

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "checkout"
            eve = root / "runtime/node_modules/.bin/eve"
            eve.parent.mkdir(parents=True)
            eve.touch()
            transcripts = Path(temporary) / "transcripts"
            data = Path(temporary) / "xdg-data"

            def memory_path(path):
                self.assertEqual(path, data / "burito")
                raise ReachedMemory

            with patch.dict(os.environ, {"XDG_DATA_HOME": str(data)}, clear=True), \
                    patch.object(web, "ROOT", root), patch.object(web, "brain_available", return_value=False), \
                    patch.object(web.shutil, "which", return_value="/usr/bin/node"), \
                    patch.object(web, "acquire_runtime_lock", return_value=os.open("/dev/null", os.O_RDONLY)), \
                    patch.object(web, "Memory", side_effect=memory_path):
                with self.assertRaises(ReachedMemory):
                    web.serve("synthetic-model", 8192, storage_mode="standalone",
                              conversation_dir=str(transcripts))

    def test_web_opens_the_verified_memory_directory_not_a_parallel_database(self):
        class ReachedMemory(Exception):
            pass

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "checkout"
            eve = root / "runtime/node_modules/.bin/eve"
            eve.parent.mkdir(parents=True)
            eve.touch()
            transcripts = Path(temporary) / "transcripts"
            def memory_path(path):
                self.assertEqual(path, web.BRAIN_DATA)
                raise ReachedMemory

            with patch.object(web, "ROOT", root), \
                 patch.object(web, "brain_available", return_value=True), \
                 patch.object(web.shutil, "which", return_value="/usr/bin/node"), \
                 patch.object(web, "acquire_runtime_lock", return_value=os.open("/dev/null", os.O_RDONLY)), \
                 patch.object(web, "Memory", side_effect=memory_path):
                with self.assertRaises(ReachedMemory):
                    web.serve("synthetic-model", 8192, conversation_dir=str(transcripts))

    def test_web_storage_requires_verified_ext4_uuid(self):
        from burito import memory

        with tempfile.TemporaryDirectory() as temporary:
            mount = Path(temporary) / "brain"
            data = mount / "data"
            data.mkdir(parents=True)
            with patch.object(memory, "BRAIN_MOUNT", mount), patch.object(memory, "BRAIN_DATA", data), \
                 patch.object(memory, "BRAIN_UUID", "expected"), patch.object(memory.subprocess, "run") as probe:
                probe.return_value.stdout = "different-volume ext4 rw,noatime\n"
                self.assertFalse(web.brain_available())
                probe.return_value.stdout = "expected ext4 rw,noatime\n"
                self.assertTrue(web.brain_available())


class DefaultBrainSafetyTests(unittest.TestCase):
    def test_missing_or_wrong_brain_never_creates_placeholder_database(self):
        from burito import memory

        with tempfile.TemporaryDirectory() as temporary:
            mount = Path(temporary) / "brain"
            data = mount / "data"
            env = {"PATH": os.environ["PATH"]}
            with patch.dict(os.environ, env, clear=True), \
                 patch.object(memory, "BRAIN_MOUNT", mount), patch.object(memory, "BRAIN_DATA", data), \
                 patch.object(memory.subprocess, "run", side_effect=FileNotFoundError):
                self.assertEqual(memory.data_directory(), data)
                with self.assertRaisesRegex(ValueError, "no fallback database"):
                    memory.Memory().list()
                self.assertFalse(mount.exists())

    def test_approved_launch_is_blocked_without_auditable_brain(self):
        from burito import memory

        with tempfile.TemporaryDirectory() as temporary:
            mount = Path(temporary) / "brain"
            with patch.dict(os.environ, {"BURITO_APPROVED_APP_LAUNCH": "1"}, clear=True), \
                 patch.object(memory, "BRAIN_MOUNT", mount), patch.object(memory, "BRAIN_DATA", mount / "data"), \
                 patch.object(memory, "brain_available", return_value=False), \
                 patch("burito.access.launch_application") as launch:
                with self.assertRaisesRegex(ValueError, "no fallback database"):
                    from burito.access import dispatch
                    dispatch({"action": "launch", "app_id": "test:app.desktop", "sha256": "a" * 64})
            launch.assert_not_called()
            self.assertFalse(mount.exists())

    def test_doctor_does_not_report_internal_free_space_as_brain_capacity(self):
        with patch.dict(os.environ, {"PATH": os.environ["PATH"]}, clear=True), \
             patch("burito.doctor.brain_status", return_value="unavailable"), \
             patch("burito.doctor.probe", return_value={"ok": False, "detail": "not found"}), \
             patch("burito.doctor.shutil.disk_usage") as disk_usage:
            result = doctor.report()
        self.assertIs(result["brain_available"], False)
        self.assertIsNone(result["storage_free_gib"])
        self.assertIsNone(result["storage_total_gib"])
        disk_usage.assert_not_called()

    def test_read_only_brain_is_reported_and_rejected_before_database_creation(self):
        from burito import memory

        with tempfile.TemporaryDirectory() as temporary:
            mount = Path(temporary) / "brain"
            data = mount / "memory"
            data.mkdir(parents=True)
            result = type("Result", (), {"stdout": "expected ext4 ro,nosuid,noatime"})()
            with patch.object(memory, "BRAIN_MOUNT", mount), patch.object(memory, "BRAIN_DATA", data), \
                 patch.object(memory, "BRAIN_UUID", "expected"), \
                 patch.object(memory.subprocess, "run", return_value=result):
                self.assertEqual(memory.brain_status(), "read_only")
                with self.assertRaisesRegex(ValueError, "no fallback database"):
                    memory.Memory().initialize()
            self.assertFalse((data / "memory.sqlite3").exists())

    def test_full_brain_is_rejected_before_database_creation(self):
        from burito import memory

        with tempfile.TemporaryDirectory() as temporary:
            mount = Path(temporary) / "brain"
            data = mount / "memory"
            data.mkdir(parents=True)
            result = type("Result", (), {"stdout": "expected ext4 rw,noatime"})()
            no_space = type("Usage", (), {"free": 0})()
            with patch.object(memory, "BRAIN_MOUNT", mount), patch.object(memory, "BRAIN_DATA", data), \
                 patch.object(memory, "BRAIN_UUID", "expected"), \
                 patch.object(memory.subprocess, "run", return_value=result), \
                 patch.object(memory.shutil, "disk_usage", return_value=no_space):
                self.assertEqual(memory.brain_status(), "full")
                with self.assertRaisesRegex(ValueError, "no fallback database"):
                    memory.Memory().initialize()
            self.assertFalse((data / "memory.sqlite3").exists())


class WebIntegrationTests(unittest.TestCase):
    def setUp(self):
        try:
            server = ThreadingHTTPServer(("127.0.0.1", 0), web.BuritoHandler)
        except PermissionError:
            self.skipTest("Loopback listener unavailable")
        self.server = server
        server.endpoint = urlsplit("http://127.0.0.1:11434/v1")
        server.model, server.token, server.notify = "test-model", "test-token", True
        server.conversations = type("Store", (), {
            "verify_protected_identity": lambda self: {"ok": True},
        })()
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.port = server.server_port

    def request(self, method, path, body=None, headers=None):
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=3)
        try:
            connection.request(method, path, body, headers or {})
            response = connection.getresponse()
            return response.status, json.loads(response.read())
        finally:
            connection.close()

    def test_exited_owned_eve_is_unready_even_when_health_endpoint_answers(self):
        from unittest.mock import Mock
        with patch("burito.web.runtime_request", return_value=(200, {"status": "ready", "models": []})) as request:
            result = web.local_status(urlsplit("http://127.0.0.1:11434/v1"), "demo", "test-token",
                                      eve_port=23456, eve_process=Mock(poll=Mock(return_value=1)))
        self.assertFalse(result["eve"])
        self.assertTrue(all(call.args[0] != 23456 for call in request.call_args_list))

    def test_static_frontend_assets_are_revalidated_after_runtime_updates(self):
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=3)
        try:
            connection.request("GET", "/speech.mjs")
            response = connection.getresponse()
            body = response.read()
            self.assertEqual(response.status, 200)
            self.assertEqual(response.getheader("Cache-Control"), "no-cache")
            self.assertIn(b"class SpeechPlayer", body)
        finally:
            connection.close()

    def test_readiness_requires_installed_model_and_both_runtime_processes(self):
        def runtime(port, path, **kwargs):
            if path == "/api/tags":
                return 200, {"models": [{"name": "test-model:latest"}]}
            return 200, {"status": "ready"}

        with patch("burito.web.runtime_request", side_effect=runtime):
            status, data = self.request("GET", "/api/status")
            self.assertEqual((status, data["status"]), (200, "ready"))
            self.assertEqual(data["identityIntegrity"], {"ok": True})
            self.assertEqual(data["runtimeVersion"], "0.1.0")
            self.assertRegex(data["sourceBuildId"], r"^[0-9a-f]{16}$")
        with patch("burito.web.runtime_request", return_value=(200, {"status": "ready", "models": []})):
            status, data = self.request("GET", "/api/status")
            self.assertEqual((status, data["modelInstalled"]), (503, False))

    def test_source_build_id_tracks_backend_runtime_and_frontend_sources(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for relative in ("burito/web.py", "runtime/agent/instructions.md",
                             "runtime/lib/stream-turn.mjs", "ui/app.js"):
                path = root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("initial")
            with patch.object(web, "ROOT", root):
                before = web.source_build_id()
                (root / "runtime/lib/stream-turn.mjs").write_text("updated")
                self.assertNotEqual(before, web.source_build_id())

    def test_status_reports_identity_integrity_failure_without_using_stored_identity(self):
        self.server.conversations.verify_protected_identity = lambda: {
            "ok": False, "error": "Stored project identity does not match the canonical application identity.",
        }
        with patch("burito.web.runtime_request", side_effect=lambda port, path, **kwargs: (
                (200, {"models": [{"name": "test-model:latest"}]}) if path == "/api/tags"
                else (200, {"status": "ready"}))):
            status, data = self.request("GET", "/api/status")
        self.assertEqual((status, data["status"]), (200, "ready"))
        self.assertFalse(data["identityIntegrity"]["ok"])

    def test_tui_private_inspection_uses_the_runtime_storage_and_project_scope(self):
        from burito.memory import Memory
        from burito.projects import Projects

        with tempfile.TemporaryDirectory() as directory:
            memory = Memory(Path(directory) / "memory")
            memory.initialize()
            memory.remember("Synthetic TUI memory", source="test", verification="independently_verified")
            project = Projects(memory).create("Synthetic TUI project", "Verify shared project context")
            self.server.memory = memory
            self.server.project_context = False
            status, data = self.request("GET", "/api/memory")
            self.assertEqual(status, 200)
            self.assertEqual(data["records"][0]["content"], "Synthetic TUI memory")
            self.assertEqual(self.request("GET", "/api/projects")[0], 403)
            self.server.project_context = True
            status, data = self.request("GET", "/api/projects")
            self.assertEqual(status, 200)
            self.assertEqual(data["projects"][0]["id"], project["id"])

    def test_readiness_reports_asr_and_tts_available_together(self):
        from burito import web
        def runtime(port, path, **kwargs):
            if path == "/api/tags":
                return 200, {"models": [{"name": "test-model:latest"}]}
            return 200, {"status": "ready"}

        with patch("burito.web.runtime_request", side_effect=runtime), \
                patch("burito.web.speech_available", return_value=True), \
                patch("burito.web.synthesis_available", return_value=True):
            data = web.local_status(urlsplit("http://127.0.0.1:11434/v1"), "test-model", "token")
        self.assertEqual(data["status"], "ready")
        self.assertTrue(data["transcriptionAvailable"])
        self.assertTrue(data["synthesisAvailable"])

    def test_chat_rejects_external_origin_and_forwards_only_chat(self):
        received = queue.SimpleQueue()

        def runtime(port, path, **kwargs):
            received.put((port, path, json.loads(kwargs["body"]), kwargs["token"]))
            return 200, {"status": "completed", "reply": "ready"}

        body = '{"message":"ready"}'
        headers = {"Content-Type": "application/json"}
        with patch("burito.web.runtime_request", side_effect=runtime), \
             patch("burito.web.notify_chat_complete", return_value=True):
            self.assertEqual(self.request("POST", "/api/chat", body, {
                **headers, "Origin": "https://external.example",
            })[0], 403)
            self.assertEqual(self.request("POST", "/api/chat", body, {
                **headers, "Host": "external.example",
            })[0], 403)
            self.assertEqual(self.request("POST", "/eve/v1/session", body, headers)[0], 404)
            self.assertEqual(self.request("POST", "/api/chat", "x" * 20_001, headers)[0], 413)
            status, reply = self.request("POST", "/api/chat", body, headers)
        self.assertEqual((status, reply["reply"], reply["notificationAccepted"]), (200, "ready", True))
        self.assertEqual(received.get_nowait(), (web.BRIDGE_PORT, "/chat", {"message": "ready"}, "test-token"))
        self.assertTrue(received.empty())

    def test_transcription_is_same_origin_bounded_and_returns_an_editable_transcript(self):
        audio = b"synthetic encoded audio"
        headers = {"Content-Type": "audio/webm;codecs=opus"}
        with patch("burito.web.transcribe", return_value="synthetic words") as transcribe:
            self.assertEqual(self.request("POST", "/api/transcribe?language=en", audio, {
                **headers, "Origin": "https://external.example",
            })[0], 403)
            self.assertEqual(self.request("POST", "/api/transcribe?language=en", audio, {
                "Content-Type": "text/plain",
            })[0], 415)
            status, result = self.request("POST", "/api/transcribe?language=en", audio, headers)
        self.assertEqual((status, result), (200, {"text": "synthetic words", "language": "en"}))
        transcribe.assert_called_once_with(audio, "audio/webm", "en")

    def test_transcription_rejects_oversize_and_invalid_language(self):
        with patch("burito.web.transcribe") as transcribe:
            status, result = self.request("POST", "/api/transcribe?language=fr", b"audio",
                                          {"Content-Type": "audio/webm"})
            self.assertEqual((status, result), (400, {"error": "Choose English, Nepali, Hindi, or automatic language detection."}))
            connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=3)
            try:
                connection.putrequest("POST", "/api/transcribe")
                connection.putheader("Content-Type", "audio/webm")
                connection.putheader("Content-Length", str(8 * 1024 * 1024 + 1))
                connection.endheaders()
                response = connection.getresponse()
                status, result = response.status, json.loads(response.read())
            finally:
                connection.close()
            self.assertEqual(status, 413)
            transcribe.assert_not_called()

    def test_synthesis_route_is_loopback_scoped_and_reports_engine_failure(self):
        body = json.dumps({"text": "Hello there."})
        with patch("burito.web.synthesize", return_value=b"RIFFsynthetic-wav") as synthesize:
            self.assertEqual(self.request("POST", "/api/synthesize", body, {
                "Content-Type": "application/json", "Origin": "https://external.example",
            })[0], 403)
            connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=3)
            try:
                connection.request("POST", "/api/synthesize", body, {"Content-Type": "application/json"})
                response = connection.getresponse()
                self.assertEqual((response.status, response.getheader("Content-Type"), response.read()),
                                 (200, "audio/wav", b"RIFFsynthetic-wav"))
            finally:
                connection.close()
        synthesize.assert_called_once_with("Hello there.")
        with patch("burito.web.synthesize") as synthesize:
            self.assertEqual(self.request("POST", "/api/synthesize", json.dumps({"text": "Hi.", "voice": "other"}),
                                          {"Content-Type": "application/json"}),
                             (400, {"error": "Unsupported speech synthesis option."}))
            synthesize.assert_not_called()
        with patch("burito.web.synthesize", side_effect=web.SynthesisUnavailable("voice unavailable")):
            self.assertEqual(self.request("POST", "/api/synthesize", body,
                                          {"Content-Type": "application/json"}),
                             (503, {"error": "voice unavailable"}))
        with patch("burito.web.synthesize", side_effect=ValueError(
                "Provide a non-empty sentence of at most 2,400 UTF-8 bytes.")) as synthesize:
            self.assertEqual(self.request("POST", "/api/synthesize", json.dumps({"text": ""}),
                                          {"Content-Type": "application/json"}),
                             (400, {"error": "Provide a non-empty sentence of at most 2,400 UTF-8 bytes."}))
            synthesize.assert_called_once_with("")
