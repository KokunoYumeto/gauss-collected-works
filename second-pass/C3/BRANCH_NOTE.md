# Branch second-pass-c3: Volume VI and the run's case files

This branch holds the work of the run GAUSS_STANDARD_CHECK_C3 (GPT-6 Astra in ChatGPT Pro mode) that is not yet released, as it
stood at the run's checkpoint 10 (13 December 2026, 23:37 UTC). It is kept here so that nothing of it is lost.

- **Volume VI, in progress.** These are the changed sources of `original-language/volume-VI/` and `translations/volume_VI/`: 771
  files, two of them new. They are merged three-way, like Volumes I-IV on `main`, and keep each file's line endings.
  - All 186 places of the volume are recorded, its notation change is applied and independently verified, and the final builds
    succeed (1,114 / 1,182 / 1,223 pages, no errors, no missing characters, no box more than 2 pt too wide).
  - Checkpoint 10 settled three more places:
    - A0021 (leaf 53, formula 19): a detached trace is kept, marked as uncertain in all three editions.
    - A0022 (leaf 228): the Ceres sign in the closing paragraph now faces the right way.
    - A0023 (leaf 246): the comma stands as it is.
  - The final reading of the rebuilt regions (180 contexts per edition) and the run's finish check are pending.
  - When the run releases the volume, these files go to `main`.
- **`second-pass/C3/knowledge/`:** the run's case files (the CHEATSHEET index, its inventories, decisions and receipts, 169 MB).
- **`second-pass/C3/runtime/fonts/`:** the FreeSerif files the Volume VI build uses, with their licence and credits.

The run's other records and the released Volumes I-IV are on `main`; see `second-pass/C3/README.md` there.
