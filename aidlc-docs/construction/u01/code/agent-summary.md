# Local interpretation

## Current model behavior

The earlier generator note below predates live Qwen trials. Gateway.interpret_addition offers the no-argument attractions tool. Registry prioritizes a named venue and exposes up to 12 records. Planning checks the returned ID before revision and validates the draft. New-trip output can change only pace, ranking and interests with review. Tests in tests/backend/orchestration/test_grounded_revision.py cover an invented ID, an absent call and the High Line outside the default twelve. The live architecture fixture produced a validated preview. Its scope and timing are in [Build and Test](../../build-and-test/build-and-test-summary.md).

## Original generation notes

model/gateway.py uses loopback only. tools/registry.py limits six attempts. The synthetic test_repair requests attractions, repairs invalid JSON once and returns a typed trip for confirmation. test_outage leaves the text request pending until structured resubmission. test_swap protects day two and reports the $5 shortfall on a $50 target. test_expanded_scope requires a separate preview and bound confirmation before recomputing wider changes. jobs/coordinator.py runs one worker, checks lineage at publication and poll and discards expired results. A blocked HTTP call can occupy the worker until its timeout. Real Qwen behavior had not yet been exercised at this stage.
