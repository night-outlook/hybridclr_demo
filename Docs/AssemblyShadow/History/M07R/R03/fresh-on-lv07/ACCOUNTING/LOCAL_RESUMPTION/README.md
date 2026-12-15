# LV07-R03 local resumption · 14 December 2026

The owner restored local PI, LV and IR coordination and authorized a bounded inventory of the two occupied R02 paths. The historical web instructions and both spent releases remain unchanged. No new generation release is implied.

The reviewed mainline demo was 3717ee257f77edad1c5576eb2d2205db89657b7c. Sibling pins were hybridclr 44dac41db5a110623f9cac7754eb2d3969628023, hybridclr_unity 948c0e3b4f8891481301770115e8ba4945eea6de and il2cpp_plus ba2dd0d2ed0e4ebb24a6f1935ca0ec14579c5fbe. Local receipt IDs resolve under the coordination RESULTS directory. Raw inventory and local transcripts stay outside Git.

## Custody

IR ed87a6cc-83c3-41db-9d92-1d7fe2c19539 confirmed the required records. LV f56cdeb8-7961-4dea-bdd4-fc86ed57c35a captured 170 entries, 126027 regular-file bytes and stable before/after metadata. Inventory SHA-256 is dc0f9214d9b2ca077bae3be989baa5be3d160e7c0744525ca7f67316120f94b7. Run `python3 -B check_copies.py /absolute/path/to/f56cdeb8-7961-4dea-bdd4-fc86ed57c35a.inventory.json` here for offline comparison and nine mutation checks. This reads the pinned inventory and committed copies only.

| Location | Command files | Allocated bytes |
|---|---:|---:|
| Audit | 56 | 196608 |
| External | 70 | 241664 |
| Archived lock | 21 | 106496 including seven ancillary files |

PI and IR 3d2e3523-4312-4260-8605-820c2d39fef5 matched 14 commands at 21 placements, all 147 required files and 12 committed copies. The preflight copies agree on distinct inodes. The spent trial and three proposed paths were absent at sampling. PI checked LV task history. The exclusive lock was acquired before inventory and its ownership checked before release. The inventory script did not perform an open-file census. Three separate lsof samples followed under that lock and returned 1 with empty output, as reported by LV. This does not establish continuous absence of writers.

Preserve all seven ancillary files. Six digests can be reconstructed from owner, sibling revisions and command records as reported by IR. The demo log has no independent historical authentication. Its contents do not establish source identity. The sealed WORKSPACE record binds the R02 revision. No mandatory command seal is missing. Accept this snapshot for successor source preparation only.

## Next decision

Keep the original 74 rows and R02 audit as 75 protected roots. Preserve the external transcript and archived lock separately. Retain the fixed 897024-byte conservative charge and zero cleanup credit. The cause of the allocation change is unknown. Ordinary cap remains 16 GiB. Require a distinct successor, independent source review, separate release and locked live admission before generation. Revalidate current custody and path absence at the relevant samples. Both High findings remain open. H2 is pending. M08A and D5B/P01 execution stay closed.

## Separate Mac regression

PI ran the corrected focused runner with the actual contract and its declared integration stand-ins. All 15 cases passed in normal and optimized mode. LV bdbf7059-cd7d-46cc-9c2f-7e005ab2b066 separately used the committed 58-module roster with checkout imports on the Mac. PI verified the two argument lists, all four counts, exits and output hashes. No skips. The 14 observer tests overlap the 558 and include mocked identity and mapping cases. No live Player ran. The previous failed run remains recorded. These checks cover the reviewed checkout only. Any successor needs its own source-bound validation.

| Suite | Passed | Local command receipt SHA-256 |
|---|---:|---|
| normal | 558 | 2276873f3a7159084a879c038df3c08298f365579e4d3cba6894fb9cd6a834aa |
| optimized | 558 | a019f3936cb99f2f61f3c39752c5098e5ae2141a3c781443b36503338d3395d6 |
| policy | 4 | a8a2d2f50bd1afeb3940365f09c0b78ac09bb783bdc4a249415958baf011f006 |
| observer | 14 | 28f413da7cd117ddd3286850924905f7ea08cad21bc6c7d02832cbcb4b1d18b9 |
