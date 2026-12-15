import pytest
from backend.runtime import workspace, keychain


def test_missing(monkeypatch, tmp_path):
    monkeypatch.setattr(workspace, "MOUNT", tmp_path)
    with pytest.raises(PermissionError):
        workspace.verify()


def test_denied(monkeypatch, tmp_path):
    monkeypatch.setattr(keychain, "HOME", tmp_path)
    (tmp_path / "volume.id").write_text("test")
    monkeypatch.setattr(keychain, "MOUNT", tmp_path)

    def deny(*a, **k):
        raise PermissionError

    monkeypatch.setattr(keychain.subprocess, "run", deny)
    with pytest.raises(PermissionError):
        keychain.unlock()


def test_mounted_image_encryption(monkeypatch, tmp_path):
    import plistlib

    monkeypatch.setattr(workspace, "HOME", tmp_path)
    monkeypatch.setattr(workspace, "MOUNT", tmp_path / "mount")
    image = str(tmp_path / "workspace.sparseimage")

    def inventory(encrypted):
        return plistlib.dumps(
            {
                "images": [
                    {
                        "image-path": image,
                        "image-encrypted": encrypted,
                        "system-entities": [{"mount-point": str(tmp_path / "mount")}],
                    }
                ]
            }
        )

    monkeypatch.setattr(workspace.subprocess, "check_output", lambda *a, **k: inventory(True))
    assert workspace.image_encrypted()
    monkeypatch.setattr(workspace.subprocess, "check_output", lambda *a, **k: inventory(False))
    assert not workspace.image_encrypted()
