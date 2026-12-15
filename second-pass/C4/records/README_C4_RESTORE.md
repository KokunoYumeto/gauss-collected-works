# C4 restoration record

Restored at 2026-12-14T05:07:47.943495+00:00.

All eight attached archives were streamed into this working directory in the following overlay order. The C3 checkpoint 10 archive and C4 archive were applied last. The manifests were read before extraction; every supplied manifest entry for an attached archive was checked by byte count and SHA-256, and ZIP CRC verification was performed by reading each complete member.

| Archive | Files | Bytes unpacked | Manifest entries checked | Overwritten paths |
| --- | ---: | ---: | ---: | ---: |
| GAUSS_STANDARD_CHECK_C3.zip | 74 | 1812882 | 73 | 0 |
| GAUSS_STANDARD_CHECK_C2_edition_files.zip | 3045 | 452618943 | 3045 | 0 |
| GAUSS_STANDARD_CHECK_C2.zip | 12433 | 164790651 | 12432 | 0 |
| GAUSS_STANDARD_CHECK_C2_D_XI2.zip | 659 | 99088372 | 659 | 0 |
| GAUSS_STANDARD_CHECK_C2_D_XII.zip | 449 | 86607793 | 449 | 0 |
| GAUSS_HEXAGON_FORM.zip | 209 | 58348765 | 0 | 0 |
| GAUSS_STANDARD_CHECK_C3_checkpoint_10.zip | 11133 | 379653173 | 0 | 52 |
| GAUSS_STANDARD_CHECK_C4.zip | 4 | 859272 | 3 | 2 |

The restored overlay contains 27952 files. Manifest mismatches: 0. Missing attached-archive manifest entries: 0. The unattached checkpoint 09 archive has a manifest entry, but was intentionally not required or compared: the continuation prompt says its material is carried by the C2 edition package.

Before extraction: 2026-12-14T05:07:47.943495+00:00; free disk 19127242752 bytes of 20957446144; MemAvailable 9507912 kB of MemTotal 10206448 kB; /sys/fs/cgroup/memory.max not present.

No textual readings, builds or edition records were altered during restoration. The restored C3 checkpoint 10 note is `out/GAUSS_STANDARD_CHECK_C3_checkpoint_10_out.md`. Unmodified inherited files remain supplied by their attached archives and are excluded from C4 output ZIPs. A temporary hash baseline for selecting changed files is held outside `out/`; it contains hashes, not copied source contents.
