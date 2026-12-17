# Không Bỏ Sót v1.1.0 — Competition Release

**Release Date:** 2026-12-17
**Tag:** `v1.1.0`
**Target Competition:** *"Thiết kế phần mềm ứng dụng thực tế năm 2026"* — Faculty of Information Technology, Nha Trang University.

## Highlights

This release consolidates a **comprehensive security and reliability audit** (2026-12-17), upgrades Excel interoperability and prioritization fairness, and packages the repository with full competition governance, noncommercial IP protection, and offline containerization assets.

### What's New in v1.1.0
- **Bilingual Competition Docs:** `README.md` (Vietnamese content with standardized English headings) and `README.en.md` (full English version).
- **IP Protection & Governance:**
  - `LICENSE` using **PolyForm Noncommercial License 1.0.0** (`SPDX: PolyForm-Noncommercial-1.0.0`) — free for judging, academic research, and noncommercial disaster-relief use; strictly prohibits unauthorized commercial sale or paid redistribution.
  - `NOTICE` declaring copyright ownership (`Nguyễn Ngọc Duy`) and commercial licensing contact.
  - `SECURITY.md` (private vulnerability disclosure, threat model, Law `91/2025/QH15` & Decree `356/2025/NĐ-CP` alignment, operational hardening).
  - `CHANGELOG.md` documenting `v0.1.0` → `v1.0.0` → `v1.1.0`.
- **Docker Containerization (100% Offline Capable):**
  - Multi-stage `Dockerfile` (`base`, `test` with `xvfb`, `runtime` non-root UID `1000`, `Asia/Ho_Chi_Minh` timezone).
  - `.dockerignore` blocking `du_lieu/` and local databases.
  - `docker-compose.yml` enforcing `network_mode: "none"`, `cap_drop: ["ALL"]`, and `no-new-privileges:true`.
- **Assigned-Team Follow-Up Timer (1.5h):** households marked `Đã giao đội` without updates for over 1.5 hours escalate back to the top of `Chưa có tin` (preserving the assigned team name).
- **Equalized Vulnerability Weights:** elderly, young children, pregnant/postpartum, and disabled/bedridden/seriously ill each carry `2` points; message-extracted cues merge into household scoring without double-counting.
- **Message Preview & History:** right pane displays the latest attached message (fixed clipping at `1280×720`); double-clicking opens full history.
- **Excel UTF-16 BOM Tab Exports & Samples:** double-clicking opens cleanly in Excel across Vietnamese and English regional settings.
- **Updated Nha Trang Samples:** all 36 labeled messages updated to July 1, 2025 ward names.

### Security & Bug Fixes
- Fixed secondary/neighbor phone and unreachable-neighbor phrasing from auto-marking households *Safe* or *Trapped* (now prompts per household, default **No**).
- Fixed unaccented & decomposed Unicode danger cues (`"nuoc toi co"`, `"ngat"`, `"1m8"`).
- Lowered dangerous flood depth threshold from `2 m` to `1.6 m`.
- Added CSV formula-injection mitigation (neutralizes cells starting with `=`).
- Added header-row search (first 10 lines), leading-zero restoration, CCCD stripping, duplicate ID disambiguation, and long-message hang protection.
- Fixed `N…` ID collisions, relief qty `"2.5"` → `25`, `"tổ 3"` matching `"tổ 30"`, stale team labels, and timestamps without dates.
- Closed AST scanner bypasses (`hashlib`, `eval`, `builtins.dict`) in `quet_quy_tac.py`.

## Verification Summary

Verified on **Windows 11 (`10.0.26300`)**, **Python `3.14.3`**, **SQLite `3.50.4`**:

| Check | Command | Verified Result |
| --- | --- | --- |
| Unit + snapshot tests | `python -m unittest -v` | 275/275 passed (`4.154s`) |
| Golden output snapshots | `python -m kiem_thu.so_dau_ra` | 12/12 files byte-exact |
| Performance (3,000 households) | `python -m kiem_thu.do_toc_do` | 10/10 passed (`0.04 ms`–`219.92 ms` median) |
| AST rule scanner | `python quet_quy_tac.py` | 41 Python files scanned, `0` violations |
| Real GUI smoke tests | `python cong_cu/thu_giao_dien_that.py` | 5/5 passed (`2.980s`) |
| Parsing accuracy (36 synthetic msgs) | `python -m kiem_thu.do_ti_le_dung` | Phone `100%`, 6 Cues `100%`, Headcount `63.9%` |

## Quick Install

### Native (Windows / Linux / macOS)
1. Download and extract `KhongBoSot-v1.1.0.zip` to a writable folder (Desktop/Documents).
2. Ensure Python **3.8+** (**3.11+** recommended) is installed — zero `pip` packages needed.
3. Run `Chay_KhongBoSot.bat` (Windows) or `python chay.py`.

### Docker (Headless Verification)
```bash
docker build --target test -t khongbosot:1.1.0-test .
docker run --rm --network none khongbosot:1.1.0-test
```

## Pre-Release Checklist (Maintainer)
- [ ] Update `version = "1.1.0"` and `license = { file = "LICENSE" }` inside `pyproject.toml`.
- [ ] Replace `[TODO: điền email liên hệ dự thi trước khi nộp]` in `SECURITY.md` and `NOTICE`.
- [ ] Verify `.github/workflows/phat-hanh.yml` uses the tag name dynamically (`KhongBoSot-${{ github.ref_name }}.zip`).
- [ ] Confirm `git status` and archive contents contain **no** real data (`du_lieu/*.db`).
- [ ] Manually open sample/exported UTF-16 tab CSVs in Windows Excel.
- [ ] Run `python kiem_tra.py` cleanly before tagging (`exit code 0`).
- [ ] Create and push tag safely:
  ```powershell
  git add README.md README.en.md LICENSE NOTICE SECURITY.md Dockerfile .dockerignore docker-compose.yml CHANGELOG.md RELEASE_NOTES_v1.1.0.md pyproject.toml
  git commit -m "chore(release): prepare v1.1.0 competition package"
  git tag -a v1.1.0 -m "Release v1.1.0 - Competition submission package"
  git push --atomic origin main v1.1.0
  ```

## Known Limitations
See `README.md` (`Known Limitations`) — single-PC offline, SQLite file not encrypted at rest (use OS disk encryption), manual Zalo/Facebook paste, synthetic-only testing so far.

## Checksum Verification (After CI Builds Release Asset)
```powershell
# Windows PowerShell
Get-FileHash .\KhongBoSot-v1.1.0.zip -Algorithm SHA256
```

```bash
# Linux / macOS
sha256sum KhongBoSot-v1.1.0.zip
```

## License
Copyright © 2026 Nguyễn Ngọc Duy. Licensed under **PolyForm Noncommercial License 1.0.0** (`SPDX: PolyForm-Noncommercial-1.0.0`) — see `LICENSE` and `NOTICE`.