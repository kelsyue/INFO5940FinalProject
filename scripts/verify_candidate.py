from backend.runtime.settings import ROOT
import subprocess, sys


def run(*args):
    subprocess.run(args, cwd=ROOT, check=True)


if __name__ == "__main__":
    run("npm", "ci", "--ignore-scripts")
    run("npm", "audit")
    run("pip-audit", "--require-hashes", "-r", "requirements.lock")
    run("npm", "run", "build")
    run("npm", "test")
    run(sys.executable, "-m", "pytest", "-q", "--cov=backend.domain", "--cov-fail-under=80")
    for name in ("*.pem", "*.key", "*.sqlite*", "*.sparseimage", "*.jsonl", "*.zip"):
        if subprocess.check_output(["git", "ls-files", "--", name], cwd=ROOT):
            sys.exit("Check tracked private files")
