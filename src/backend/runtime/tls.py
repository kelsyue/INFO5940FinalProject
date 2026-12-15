from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID, ExtendedKeyUsageOID
from datetime import datetime, timezone, timedelta
import subprocess, os
from .settings import DATA


def issue(root):
    root.mkdir(mode=0o700, exist_ok=False)
    key = ec.generate_private_key(ec.SECP256R1())
    now = datetime.now(timezone.utc)
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "localhost")])
    cert = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(name)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - timedelta(minutes=5))
        .not_valid_after(now + timedelta(days=90))
        .add_extension(x509.SubjectAlternativeName([x509.DNSName("localhost")]), False)
        .add_extension(x509.BasicConstraints(ca=False, path_length=None), True)
        .add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH]), False)
        .sign(key, hashes.SHA256())
    )
    (root / "server.key").write_bytes(
        key.private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption(),
        )
    )
    (root / "server.key").chmod(0o600)
    (root / "cert.pem").write_bytes(cert.public_bytes(serialization.Encoding.PEM))
    return inspect(root)


def inspect(root):
    path = root / "server.key"
    if path.is_symlink() or path.stat().st_mode & 0o077 or path.stat().st_uid != os.getuid():
        raise PermissionError()
    key = serialization.load_pem_private_key(path.read_bytes(), None)
    cert = x509.load_pem_x509_certificate((root / "cert.pem").read_bytes())
    if (
        cert.public_key() != key.public_key()
        or not cert.not_valid_before_utc <= datetime.now(timezone.utc) < cert.not_valid_after_utc
        or cert.extensions.get_extension_for_class(
            x509.SubjectAlternativeName
        ).value.get_values_for_type(x509.DNSName)
        != ["localhost"]
    ):
        raise ValueError()
    return cert.fingerprint(hashes.SHA256()).hex(), cert.not_valid_after_utc


def trust(root, remove=False):
    inspect(root)
    args = (
        ["remove-trusted-cert"]
        if remove
        else ["add-trusted-cert", "-r", "trustRoot", "-p", "ssl", "-s", "localhost"]
    )
    subprocess.run(["/usr/bin/security", *args, str(root / "cert.pem")], check=True)


def active():
    root = DATA / "tls"
    label = (root / "active").read_text().strip()
    if label not in ("a", "b"):
        raise ValueError()
    inspect(root / label)
    return root / label
