# Local plans
storage/migrations/001_initial.sql holds versioned documents, owner receipts and backup state. storage/ledger.py binds one installation owner. lifecycle/plans.py serializes publication. An interrupted snapshot leaves a committed pending receipt. The permanent ledger fences reset epochs and deleted IDs before cleanup, which invalidates retries and replaces recovery data. lifecycle/recovery.py stages and filters on restore. Recovery requires the same volume and a working ledger. There is no off-device backup.

See tests/backend/storage/test_recovery.py and lifecycle/test_state_machine.py. Failure injection in temporary directories does not establish power-loss durability or secure erasure on APFS. Run the operator drill separately.
