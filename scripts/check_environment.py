import shutil, sys, platform, subprocess

if __name__ == "__main__":
    print(platform.system(), platform.machine(), sys.version.split()[0])
    for name in ("node", "npm", "ollama", "hdiutil", "security"):
        print(name, shutil.which(name) or "missing")
    if shutil.which("node"):
        print(subprocess.check_output(["node", "-v"], text=True).strip())
