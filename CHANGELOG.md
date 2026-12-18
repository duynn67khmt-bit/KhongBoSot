# Changelog

All notable changes to **Không Bỏ Sót** are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Fixed
- **Flaky speed benchmark gate:** `kiem_thu/do_toc_do.py` now gates on the median of the repeated runs instead of the slowest run, so a single scheduling outlier on a shared CI runner no longer fails the build (`kiem_thu/gioi_han.py`).
- **Intermittent macOS crash in the real-GUI test:** `cong_cu/thu_giao_dien_that.py` kept building and destroying one Tk root window per test inside a single process. Tk on macOS remembers only the interpreter of the first root window (`_eventInterp`) and never clears it, so after that window was destroyed the macOS menu scan could call into a deleted interpreter (SIGSEGV, or SIGABRT with `called Tcl_FindHashEntry on deleted table`). The test script now keeps one hidden root window alive for the whole run. The shipped application opens a single root window and was not affected. The crash could not be reproduced deterministically; the cause rests on the macOS crash reports and the Tk 8.6.18 source.

### Changed
- `kiem_tra.py` runs each check with `-X faulthandler` and prints why a failing step ended (for example `bị SIGSEGV giết (mã -11)`).

### Added
- `.github/workflows/tu-chay-lai.yml`: re-runs jobs that GitHub cancelled before any step ran because no macOS runner was available; real failures are never re-run.
- `.github/workflows/chan-doan-giao-dien-macos.yml`: manual workflow that loops the real-GUI test on macOS to measure crash frequency.

## [1.1.0] - 2026-12-17

### Added
- **Competition Submission & Governance Package:**
  - Bilingual documentation: `README.md` (Vietnamese body with standardized English Markdown headings) and `README.en.md` (full English version).
  - `LICENSE` adopting **PolyForm Noncommercial License 1.0.0** (`SPDX: PolyForm-Noncommercial-1.0.0`) and `NOTICE` defining authorship and noncommercial competition/disaster-relief scope.
  - `SECURITY.md` covering supported versions, private vulnerability reporting, threat model, technical defenses, legal alignment (Law `91/2025/QH15`, Decree `356/2025/NĐ-CP`), and operational hardening.
  - Multi-stage `Dockerfile` (`base`, `test` with `xvfb`, `runtime` non-root UID `1000`, `Asia/Ho_Chi_Minh` timezone), `.dockerignore` (blocks `du_lieu/` and `*.db`), and offline `docker-compose.yml` (`network_mode: "none"`).
  - `CHANGELOG.md` and `RELEASE_NOTES_v1.1.0.md`.
- **1.5-Hour Follow-up for Assigned Teams:** households in `Đã giao đội` exceeding 1.5 hours without updates escalate back to the top of `Chưa có tin` (preserving the assigned team name) so operators check back with the team.
- **Latest Message Preview & History Dialog:** right-hand panel shows the latest attached message; double-clicking a household opens full message history.
- **Excel-Safe Exports & Samples:** sample files and exported CSVs now use UTF-16 with BOM, tab-delimited format so Excel renders Vietnamese diacritics and separate columns properly across Vietnamese and English Windows locales.
- **CSV Title-Row & Format Handling:** detects header rows in the first 10 lines, reads UTF-16/tab files, supports `"x"`/`"Có"` vulnerability flags, restores stripped leading zeros on phone numbers, reports duplicate household IDs, and prevents CCCD values from entering phone fields.
- **Safety Confirmation Prompts:** confirms attaching unmatched messages and dismissing unmatched messages (warns on critical danger cues).

### Changed
- **Equalized Vulnerability Weights:** elderly, young children, pregnant/postpartum, and disabled/bedridden/severely ill each carry equal weight (`2` points); message-extracted indicators fold into household scoring without double-counting.
- **Dangerous Flood Depth Threshold:** lowered from `2 m` to `1.6 m`.
- **Sample Messages Updated:** all 36 synthetic messages in `du_lieu_mau/tin_mau_co_nhan.csv` updated to Nha Trang's post-July 1, 2025 ward names (parsing results unchanged).
- **Zalo Report Counter:** displays remaining unresolved household count.
- **Low-Resolution Layout:** repositioned latest-message row so it remains visible at `1280×720`.

### Fixed
- **False Auto-Safe/Trapped Prevention:** messages matching only secondary phone numbers, neighbor phone numbers, or containing unreachable/trapped phrasing now prompt the operator per household (default **No**) instead of auto-clearing households.
- **Unaccented & Decomposed Unicode Danger Cues:** catches phrases like `"nuoc toi co"`, `"ngat"`, `"1m8"`, and decomposed Unicode pasted text.
- **Household ID Collision (`N…`):** newly created households no longer collide with existing IDs.
- **Relief Quantity Parsing:** fixed `"2.5"` being interpreted as `25`.
- **Exact Group Number Filtering:** searching `"tổ 3"` no longer matches `"tổ 30"`.
- **Stale Team Name Cleanup:** clears stale team names appropriately after status changes.
- **Timestamp Without Date:** properly handles message times entered without dates.
- **Long Message Hang Protection:** prevents excessively long messages from freezing the parser/UI.

### Security
- **CSV Formula Injection Mitigation:** neutralizes exported cells beginning with `=` to prevent Excel formula execution.
- **AST Rule Scanner Hardening:** closed bypasses involving `hashlib`, `eval`, and `builtins.dict` in `quet_quy_tac.py` (41 Python files verified, 0 violations).
- **Container Data Isolation:** `.dockerignore` blocks local databases, `.env`, VCS history, and archives from entering Docker images.

## [1.0.0] - 2026-12-16

### Added
- `Kẹt, tạm an toàn` (*Trapped, temporarily safe*) status with 1.5-hour check-in expiry and critical-danger confirmation prompt (default **No**).
- Rescue team CSV import, mid-flood team addition, and area-aware team suggestion (prioritizing fewer active households).
- Relief supply tracking tab (`Cứu trợ`), fair delivery ordering (trapped → longest waiting), and CSV export.
- Ward/commune column and 40-household / 6-team synthetic sample data aligned with Resolution `1667/NQ-UBTVQH15` (effective July 1, 2025).
- `pyproject.toml`, 12 byte-exact golden output snapshots (`kiem_thu/dau_ra_mau/`), 3,000-household benchmark suite (`do_toc_do.py`), and selective `kiem_tra.py` sub-steps.
- Streamlined new-flood-event confirmation and timestamp-based Zalo report header.

### Fixed
- Duplicate auto-generated household IDs dropping records on CSV import.
- Critical SOS messages not promoted within the same status group.
- Distance expressions (e.g., `"cách 5m"`) misclassified as flood depth.
- AST scanner reporting incorrect line numbers.
- Python 3.8–3.9 `match`/`case` test skip, Windows-1258 CSV decoding, GUI error dialogs, UTF-8 redirected stdout, `py` launcher preference in `.bat`, and temp-file cleanup.
- Delimiter misdetection for semicolon CSVs containing multiple commas inside addresses.
- Floating-point rounding bugs in silent-hour display (`15 min` → `0.3h`) and exact `1.5h` comparison via integer-second math.
- Real GUI widget clipping detected at tight window dimensions (`thu_giao_dien_that.py`).
- Double parentheses around `"(chưa rõ)"` in generated reports.

## [0.1.0] - 2026-12-14

### Added
- Initial offline prototype for commune/ward flood watch and household tracking (`chay.py`, `loi/`, `giao_dien/`), rule-based Vietnamese SOS parser, SQLite local store, deterministic ranking, and AST coding-rule checker.