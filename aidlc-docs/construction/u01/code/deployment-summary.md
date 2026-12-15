# Operator entry points

## Current review · December 15, 2026

The release builder excludes nested .venv, venv and node_modules paths. Verification still checks files included in a legacy manifest. test_stage_omits_embedded_environments_and_checks_old_manifests exercises both behaviors. No production switch, restore or trust change was performed for this review.

## Earlier implementation record

Use docs/operator-guide.md. setup_macos.py separates image, audit instructions, certificate and trust operations. runtime/launcher.py reserves both loopbacks and starts a single API after preflight. runtime/release.py stages hashed source and assets and switches under an exclusive lock. Switches leave saved data in place. Tests in tests/integration/test_launch.py, test_release.py and test_faults.py use disposable targets. Benchmark cases require live local validation. No certificate installation, encryption provisioning, launch or switch on the demo system is implied.
