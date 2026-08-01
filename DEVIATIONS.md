# Deviations

- The approved proof proposed pre-baked model assets. Current WanGP discovers and downloads dependent assets at runtime; this implementation keeps that behavior to avoid maintaining an incomplete hand-curated asset list. Cold-start cost is an explicit acceptance measurement.
- The pinned WanGP release downloads pose, audio, depth, and matting assets for every primary model load. This worker applies a narrow patch to skip those unrelated assets for its T2V-only contract.
