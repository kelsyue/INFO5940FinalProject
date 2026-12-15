import argparse, os, sys
from backend.runtime.provision import create, audit_instructions
from backend.runtime.workspace import verify
from backend.runtime.tls import issue, trust, inspect
from backend.runtime.release import exclusive


def main():
    p = argparse.ArgumentParser()
    p.add_argument(
        "action",
        nargs="?",
        default="inspect",
        choices=[
            "inspect",
            "create",
            "resume",
            "audit-instructions",
            "issue",
            "trust",
            "activate",
            "untrust",
        ],
    )
    p.add_argument("--slot", choices=["a", "b"], default="a")
    p.add_argument("--apply", action="store_true")
    a = p.parse_args()
    if os.getuid() == 0:
        raise PermissionError()
    if a.action == "audit-instructions":
        return audit_instructions()
    if not a.apply or a.action == "inspect":
        print(verify())
        return
    with exclusive():
        if a.action == "create":
            return create()
        if a.action == "resume":
            from backend.storage.repository import Store

            root = verify()
            paths = [
                root / "live/plans.sqlite",
                root / "control/ledger.sqlite",
                root / "recovery/latest.sqlite",
            ]
            if any(path.exists() for path in paths):
                raise FileExistsError("Existing data requires inspection")
            from backend.runtime.keychain import unlock

            unlock()  # Require access to the existing Keychain item.
            Store(root, "Verifier", True)
            print("Existing verified workspace initialized.")
            return
        root = verify() / "tls"
        dest = root / a.slot
        if a.action == "issue":
            print(issue(dest))
        if a.action == "trust":
            trust(dest)
        if a.action == "untrust":
            trust(dest, True)
        if a.action == "activate":
            print(inspect(dest))
            (root / "next").write_text(a.slot)
            os.replace(root / "next", root / "active")


if __name__ == "__main__":
    try:
        os.umask(0o077)
        main()
    except Exception:
        sys.exit(
            "Setup incomplete. Inspect existing workspace, Keychain and permissions before retrying."
        )
