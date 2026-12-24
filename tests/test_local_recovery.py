import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "prototype"))
from local import LocalVersions, PrototypeError, find_folder, scan


class LocalRecoveryTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.source = Path(temporary.name).resolve() / "store"
        self.source.mkdir()
        (self.source / "title").write_text("original")
        self.info = find_folder(self.source)
        self.manager = LocalVersions(Path(self.info["state"]))

    def begin(self):
        return self.manager.begin(self.info, scan(self.source)["fingerprint"], "title", "fixture")

    def test_new_store_can_retry_after_failed_setup_and_will_not_remove_another_store(self):
        with patch.object(self.manager, "_extract", side_effect=OSError("disk full")):
            with self.assertRaisesRegex(OSError, "disk full"):
                self.begin()
        self.assertEqual(find_folder(self.source)["status"], "new")
        work = self.begin()
        with self.assertRaises(FileExistsError):
            self.begin()  # A second caller still has the initial inspection.
        self.assertEqual(find_folder(self.source)["tasks"][0]["id"], work["id"])

    def test_failed_restore_keeps_rescue_version_and_allows_retry(self):
        work = self.begin()
        info = find_folder(self.source)
        draft = Path(work["workspace"]) / "title"
        draft.write_text("later")

        def restore():
            return self.manager.save_or_restore(info, work["id"], work["attempt"], True,
                                                version_id=work["original"]["id"])

        with patch.object(self.manager, "_extract", side_effect=OSError("disk full")):
            with self.assertRaisesRegex(OSError, "disk full"):
                restore()
        recovery = self.manager.history(info, work["id"])
        self.assertEqual(recovery["workspace"], str(draft.parent))
        self.assertEqual(recovery["versions"][1]["kind"], "backup")
        self.assertEqual(recovery["draft_matches"], [recovery["versions"][1]["id"]])
        self.assertEqual((Path(restore()["workspace"]) / "title").read_text(), "original")
        self.assertEqual(draft.read_text(), "later")

    def test_before_edit_requires_a_durable_and_verified_version(self):
        work = self.begin()
        info = find_folder(self.source)
        draft = Path(work["workspace"]) / "title"
        draft.write_text("unsaved")
        fingerprint = scan(draft.parent)["fingerprint"]

        def protect():
            return self.manager.before_edit(info, work["id"], work["attempt"], True, fingerprint)

        with patch.object(self.manager, "_save", side_effect=OSError("disk full")):
            with self.assertRaisesRegex(OSError, "disk full"):
                protect()
        history = self.manager.history(info, work["id"])
        self.assertIsNone(history.get("before_edit"))
        self.assertEqual(history["draft_matches"], [])

        version = protect()["version"]
        self.manager._git("update-ref", "refs/prototype/local/" + version["id"], work["original"]["sha"])
        with self.assertRaises(PrototypeError) as failure:
            protect()
        self.assertEqual(failure.exception.code, "invalid_version")
        self.assertEqual(draft.read_text(), "unsaved")

    def test_missing_blob_cannot_protect_an_intact_draft(self):
        work = self.begin()
        info = find_folder(self.source)
        draft = Path(work["workspace"]) / "title"
        draft.write_text("only intact copy")
        saved = self.manager.save_or_restore(info, work["id"], work["attempt"], True, label="saved")
        version = saved["version"]
        oid = self.manager._git("rev-parse", version["sha"] + ":title")
        blob = self.manager.repo / "objects" / oid[:2] / oid[2:]
        blob.rename(self.source.parent / "missing-blob")
        self.assertEqual(self.manager._verified_commit(version), version["sha"])
        with self.assertRaises(PrototypeError):
            self.manager.before_edit(info, work["id"], work["attempt"], True, version["fingerprint"])
        self.assertIsNone(self.manager.history(info, work["id"])["before_edit"])
        self.assertEqual(draft.read_text(), "only intact copy")

    def test_local_preview_does_not_recover_or_modify_pending_team_operation(self):
        work = self.begin()
        file = self.manager.state / "state.json"
        data = json.loads(file.read_text())
        data["pending_accept"] = {"review_id": "pending"}
        file.write_text(json.dumps(data))
        info = find_folder(self.source)
        self.manager.history(info, work["id"], preview=True)
        with self.assertRaises(PrototypeError) as failure:
            self.manager.before_edit(info, work["id"], 1, True, work["original"]["fingerprint"])
        self.assertEqual(failure.exception.code, "acceptance_conflict")
        with self.assertRaises(PrototypeError) as failure:
            self.manager.save_or_restore(info, work["id"], 1, True, label="sample")
        self.assertEqual(failure.exception.code, "acceptance_conflict")
        self.assertEqual(json.loads(file.read_text()), data)

    def test_tampered_version_id_cannot_direct_preview_output(self):
        work = self.begin()
        file = self.manager.state / "state.json"
        data = json.loads(file.read_text())
        unrelated = self.source.parent / "do-not-create"
        data["works"][work["id"]]["versions"][0]["id"] = str(unrelated)
        file.write_text(json.dumps(data))
        with self.assertRaises(PrototypeError):
            self.manager.history(find_folder(self.source), work["id"], preview=True)
        self.assertFalse(unrelated.exists())
