"""CLI-level tests for `maat file-drive`: gate holds without approval,
files with approval, and never files without one."""

from maat.cli import cli
from maat.filing.review_gate import FILED_MANIFEST, REVIEW_MANIFEST


class FakeDrive:
    def __init__(self):
        self.uploaded = []
        self.files = {}

    def upload(self, local_path, parent_id, name=None):
        n = name or local_path.name
        self.uploaded.append((n, parent_id))
        self.files[(parent_id, n)] = "id-" + n
        return "id-" + n

    def exists(self, parent_id, name):
        return (parent_id, name) in self.files


def _run(args, monkeypatch, drive):
    import maat.cli as cli_mod

    monkeypatch.setattr(cli_mod, "DriveUploader", lambda: drive)
    monkeypatch.setattr(
        cli_mod, "_matter_drive_ids",
        lambda matter: {"matter": "m", "packet": "p", "review": "rev", "filed": "fil", "certified": "c"},
    )
    return cli_mod.cli(args, standalone_mode=False)


def test_file_drive_pending_without_approval(tmp_path, monkeypatch):
    ev = tmp_path / "ev"
    ev.mkdir()
    (ev / "f.txt").write_text("bedbugs in unit\n")
    drive = FakeDrive()
    out = tmp_path / "packet"
    _run(
        ["file-drive", "--type", "motion-skeleton", "--evidence", str(ev),
         "--matter", "M", "--output", str(out)],
        monkeypatch, drive,
    )
    names = {n for n, _ in drive.uploaded}
    assert REVIEW_MANIFEST in names
    assert not any(p == "fil" for _, p in drive.uploaded)


def test_file_drive_filed_with_submit_flag(tmp_path, monkeypatch):
    ev = tmp_path / "ev"
    ev.mkdir()
    (ev / "f.txt").write_text("bedbugs in unit\n")
    drive = FakeDrive()
    out = tmp_path / "packet"
    _run(
        ["file-drive", "--type", "motion-skeleton", "--evidence", str(ev),
         "--matter", "M", "--output", str(out), "--submit"],
        monkeypatch, drive,
    )
    assert any(n == FILED_MANIFEST and p == "fil" for n, p in drive.uploaded)
