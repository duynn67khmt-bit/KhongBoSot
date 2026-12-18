# Không Bỏ Sót — Flood Watch & Rescue Triage Software

[🇻🇳 Tiếng Việt](README.md) | [🇬🇧 English](README.en.md)

![Version](https://img.shields.io/badge/version-1.1.0-0A66C2)
![Python](https://img.shields.io/badge/python-3.8%2B-3776AB)
![Dependencies](https://img.shields.io/badge/dependencies-zero%20(stdlib%20only)-2EA043)
![Mode](https://img.shields.io/badge/mode-100%25%20offline-555555)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS%20%7C%20Docker-6E5494)
![License](https://img.shields.io/badge/license-PolyForm--Noncommercial--1.0.0-D97706)

> Submission for **"Practical Application Software Design Competition 2026"** (*Thiết kế phần mềm ứng dụng thực tế năm 2026*) — Faculty of Information Technology, Nha Trang University.

## Overview

**Không Bỏ Sót** (*Leave No One Behind*) is an offline desktop application built for commune/ward emergency command desks to track households in flood-prone zones, log incoming SOS messages, dispatch rescue teams by area, and record fair relief distribution.

Residents **do not need to install any application**. All data stays strictly local on the commune/ward command desk computer, ensuring uninterrupted operation during power cuts and cellular or Internet outages.

## Problem Statement & Context

During severe floods, the people in greatest danger often **cannot send an SOS message**: dead phones, lost signal, or elderly residents living alone. Ad-hoc crowdsourced rescue maps mostly collect posts from social media and therefore miss these exact vulnerable residents.

Under local disaster response plans, communes and wards already maintain **household-level lists** for high-risk zones. **Không Bỏ Sót** operates directly on those lists:

1. **Before flood season:** import the household list (CSV exported from Excel, including ward/commune mapped to Vietnam's July 1, 2025 administrative reform) and the rescue team roster once.
2. **During floods:** attach every SOS message, callback verification, and team safety confirmation to the right household.
3. **Silence-driven priority:** households without updates longest automatically surface to the top, ordered by vulnerability score to guide door-to-door checks.
4. **1.5-hour confirmation expiry:** households marked *"Trapped, temporarily safe"* (*Kẹt, tạm an toàn*) remain valid for **1.5 hours**; if overdue without re-checking, they automatically return to the top of *"No update"* (*Chưa có tin*). Households marked *"Assigned to team"* (*Đã giao đội*) also escalate back after **1.5 hours** without updates so operators check back with the team.
5. **Click-to-assign dispatch:** teams covering the household's area (or currently filtered zone) appear first, sorted by fewer active assigned households.
6. **Fair relief tracking:** record every distribution per household (item, quantity, time, team). Trapped households receive first, then longest-waiting households, preventing roadside homes from receiving repeatedly while isolated homes go unserved.

Real-world context in Khánh Hòa Province:
- November 2025 floods: provincial police received over 3,000 SOS calls: https://vietnamnet.vn/en/police-in-khanh-hoa-received-over-3-000-sos-calls-during-flood-crisis-2465486.html
- Morning of November 20, 2025: residents in South Nha Trang banged on corrugated roofs for help: https://vnexpress.net/nguoi-vung-lu-mong-duoc-cuu-4969194.html
- Provincial evacuation plan mandating local household lists and assigned care for elderly, children, and people with disabilities: https://www.vietnamplus.vn/khanh-hoa-san-sang-so-tan-dan-truoc-nguy-co-lu-vuot-bao-dong-iii-post1136453.vnp

## Core Principles

**Human life comes first in every circumstance.** The software's priority order is only a structured buffer to balance human resources, rescue teams, and relief supplies; it never replaces human judgment. Operators always hold the final decision, and the software **never hides** a household that needs attention.

## Key Features

- **100% offline** with **zero third-party Python dependencies** (`requirements.txt` is intentionally empty).
- Deterministic rule-based Vietnamese message parsing (phone numbers, headcount, vulnerability and critical danger cues, accented and unaccented) without LLMs or network APIs.
- Explicit check-in timers: **1.5 hours** (*Trapped, temporarily safe* and *Assigned to team*) and **6 hours** (*Safe*).
- Accent-insensitive area filtering with exact hamlet/group matching (`to 3` does not match `Tổ 30`), supporting legacy ward names when included in the address field.
- Safety confirmation prompts defaulting to **No** (*Không*) when critical messages are about to be tagged *Safe/Trapped*, on secondary/neighbor phone matches, or when attaching/dismissing unmatched messages.
- Filtered Zalo-ready status report copy and Excel-safe UTF-16 BOM tab-delimited CSV exports with CSV formula-injection protection (`=`).
- Multi-stage `Dockerfile` (non-root user, `Asia/Ho_Chi_Minh` timezone, offline `network_mode: "none"` Compose setup, headless GUI testing via `xvfb`).

## Installation

### Native Installation (Recommended for Windows)

1. Install **Python 3.8 or later** (**Python 3.11+** recommended; verified up to **Python 3.14.3**) from https://www.python.org/downloads/.
   On Windows, check **"Add python.exe to PATH"**. The standard installer already includes `tkinter` and `SQLite`.
2. No `pip` packages and no Internet connection are needed.
3. Extract and copy the entire project folder (the directory containing `chay.py`) to a writable location (e.g., Documents or Desktop). **Do not run directly from inside the ZIP archive.**

### Running with Docker

Prerequisites: Docker (and Docker Compose if using `docker-compose.yml`). Built on `debian:bookworm-slim` with Python 3.11, `python3-tk`, Vietnamese font support (`fonts-dejavu-core`), and timezone `Asia/Ho_Chi_Minh`.

**Run the full automated test suite headless (no display required):**

```bash
docker build --target test -t khongbosot:1.1.0-test .
docker run --rm --network none khongbosot:1.1.0-test
```

**Run the desktop GUI on Linux (X11 forwarding) with persistent data volume:**

```bash
docker build --target runtime -t khongbosot:1.1.0 .
xhost +local:docker   # allow local container access to X11 session
docker run --rm \
  --network none \
  --security-opt no-new-privileges:true \
  -e DISPLAY="$DISPLAY" \
  -v /tmp/.X11-unix:/tmp/.X11-unix:ro \
  -v "$(pwd)/du_lieu:/app/du_lieu" \
  khongbosot:1.1.0
```

Or via Docker Compose:

```bash
# Run full test suite (including real tkinter GUI test under xvfb)
docker compose --profile test run --rm test

# Launch desktop application (Linux X11 / WSLg)
docker compose up --build app
```

> Note: Ensure `./du_lieu` on the host is writable by UID `1000` (`appuser`). On Windows without WSLg, run natively via `Chay_KhongBoSot.bat`.

## Usage

- **Windows:** double-click `Chay_KhongBoSot.bat` (auto-selects the `py` launcher if available, even if PATH was skipped during Python setup), **or**
- **Command line (Windows/Linux/macOS):** run inside the project directory containing `chay.py`:

```bash
python chay.py
# Windows fallback when python is not in PATH:
py chay.py
```

Local data is stored at `du_lieu/khong_bo_sot.db` (created automatically on first launch).

## Quick Start (5-Minute Demo)

Main window layout: on the left are the **New Message** input box, **Area Search** filter, and **Priority List**; on the right are the **Selected Household** panel and team selector. Color summary cards along the top count households by status. Tabs: **Priority List** (`Danh sách ưu tiên`), **Unmatched Messages** (`Tin chưa khớp`), **Relief** (`Cứu trợ`), **Rescue Teams** (`Đội cứu hộ`), and **Audit Log** (`Nhật ký`). Less frequent actions reside in the **File** (`Tệp`) menu; summary help is under **Help → How to Use** (`Trợ giúp → Cách dùng`).

Sample data includes **40 synthetic households** across Nha Trang's 4 new wards and **6 synthetic rescue teams**:

1. **Tệp → Bắt đầu đợt lũ mới…** → confirm **Yes** (`Có`). No manual ward input is needed because ward names reside inside household records.
2. **Tệp → Nhập danh sách hộ (CSV)…** → choose `du_lieu_mau/ho_mau.csv` → 40 households load.
3. **Tệp → Nhập danh sách đội cứu hộ (CSV)…** → choose `du_lieu_mau/doi_cuu_ho_mau.csv` → **Đội cứu hộ (6)** tab populates.
4. Paste a sample SOS from `du_lieu_mau/tin_mau.txt` into **Nhận tin mới** → click **Ghi: CẦN CỨU**. Matching households jump to the top in red.
5. After calling back and hearing *"trapped on attic, temporarily okay"*, paste the call note (two examples at the bottom of `du_lieu_mau/tin_mau.txt`) → click **Ghi: KẸT, TẠM AN TOÀN**. The row turns orange with `"kẹt, hỏi lại trước HH:MM"`.
   - Messages with immediate danger cues (water up to neck, unconscious, etc.) trigger a confirmation prompt (defaulting to **No**) before logging *Trapped* or *Safe*.
   - *Safe/Trapped* messages auto-update only when matching **exactly one household via primary phone**; secondary phones, neighbor phones, or safe texts mentioning unreachable neighbors trigger per-household confirmation defaulting to **No**.
   - *Need Rescue* (`Cần cứu`) updates every matched household.
6. Select a household to inspect details on the right (name, address + ward, phone, truncated latest message, priority reason, status). **Double-click** any row to view full message history. Hold `Ctrl` for multi-select and update status with **Cần cứu**, **Kẹt, tạm an toàn**, **An toàn**, or **Đã cứu**.
   - On compact displays (`1280×720` or `150%` DPI scaling), long reason/status lines in the right panel may clip; full text is always visible in the table row and double-click dialog.
7. Assign a team: the dropdown pre-suggests the best match (label *"cùng khu vực"* indicates matching ward/group). Pick another team if desired and click **Giao cho đội này**.
8. Messages from unknown numbers (`0129…`) appear in **Tin chưa khớp**: attach to the selected household (with confirmation), create a new household (multiple texts from one number create only one record), or dismiss (with confirmation and critical warning).
9. Filter flooded zones in **Tìm vùng** (e.g., `tay nha trang`, `ben cu`, or legacy name `vinh ngoc`; accents optional). Ranking resets from 1 and team suggestions prioritize that zone. Group numbers match whole numbers (`to 3` excludes `Tổ 30`); combine filters with commas (e.g., `nam nha trang, to 7`). Click **Xoá** to clear.
10. Open **Cứu trợ**: trapped households appear first, then longest waiting. Select household, item, quantity, and team → **Ghi đã phát**. Export via **Tệp → Xuất nhật ký cứu trợ (CSV)…**.
11. Click **Copy báo cáo (dán Zalo)** (top right) or **Tệp → Xuất danh sách đang hiện (CSV)…**. Both follow the active filter and the Zalo summary ends with relief progress.

The list auto-refreshes every minute to keep silent-hour counts accurate while keeping the operator's selected team, item, and quantity intact. The window adapts gracefully to `1024×768` projectors, `1366×768` laptops, and `150%` scaling.

## Data Formats (CSV)

### Household List CSV

Export from Excel as **CSV UTF-8** (comma or semicolon; *"Unicode Text"* / *"Text (Tab delimited)"* are also supported). On Vietnamese Windows, accidental *"CSV (Comma delimited)"* is decoded safely via Windows-1258, but on English Windows it strips Vietnamese diacritics during export — always prefer **CSV UTF-8**.

Columns are detected **by header name** (accent-insensitive, any order) within the first 10 rows, so banner titles above the table are handled seamlessly. Sample: `du_lieu_mau/ho_mau.csv`.

**Excel Compatibility:** all three sample files (`ho_mau.csv`, `doi_cuu_ho_mau.csv`, `tin_mau_co_nhan.csv`) and all exported CSV files use **UTF-16 with BOM, tab-delimited** encoding, so double-clicking opens properly accented, cleanly split columns in Excel across both Vietnamese and English regional settings.

| Field | Accepted Column Headers |
| --- | --- |
| Household ID | `Mã hộ`, `Mã số hộ` (missing IDs auto-generate `TU-<phone/name>`; duplicate IDs append `#<phone/name>` to preserve identity across re-imports) |
| Head of Household | `Họ tên`, `Họ và tên`, `Họ tên chủ hộ`, `Chủ hộ` |
| Primary Phone | `Số điện thoại`, `SĐT`, `Điện thoại` |
| Secondary Phone | `SĐT phụ`, `Số điện thoại phụ`, `SĐT người thân` |
| Address | `Địa chỉ`, `Số nhà`, `Nơi ở` |
| Hamlet / Group | `Thôn/Tổ`, `Thôn`, `Tổ`, `Tổ dân phố`, `Khu phố`, `Xóm` |
| Ward / Commune | `Phường/Xã`, `Phường`, `Xã`, `Xã/Phường`, `Phường/Xã mới` (July 1, 2025 boundaries; keep old names inside Address for legacy search) |
| Household Size | `Số nhân khẩu`, `Số người`, `Nhân khẩu` |
| Elderly | `Người già`, `Người cao tuổi` (count) |
| Young Children | `Trẻ nhỏ`, `Trẻ em` (count) |
| Pregnant Women | `Bà bầu`, `Phụ nữ mang thai` (count) |
| Disabled / Bedridden / Seriously Ill | `Liệt/khuyết tật/bệnh nặng`, `Khuyết tật`, `Bệnh nặng`, `Liệt` (count) |
| Living Alone | `Ở một mình`, `Neo đơn` (`1`, `x`, or `Có`) |
| Zone Type | `Loại vùng`, `Vùng`, `Khu vực` (low-lying, riverbank, hillside, etc.) |
| Zone Risk Level | `Mức nguy cơ (1-3)`, `Mức vùng` (`1`–`3` or low/medium/high) |

Import safeguards:
- Unrecognized columns (national ID/CCCD, date of birth, gender) are **ignored and never ingested**.
- Phone fields retain valid phone numbers only (12-digit CCCD values are cleared; missing leading `0` such as `905123456` is restored; a second number in the same cell moves to secondary phone).
- Headerless files map by table position (ward/commune at column 15 for legacy 14-column compatibility). Unrecognized non-numeric header rows are explicitly rejected rather than guessed.
- Delimiters (comma, semicolon, tab) are chosen based on which yields valid headers, preventing breakage when addresses contain commas.
- After import, a **CHÚ Ý** dialog lists all anomalies. Re-importing mid-flood updates household metadata without wiping live statuses.

### Administrative Boundaries Update (Nha Trang, Effective July 1, 2025)

Under Resolution `1667/NQ-UBTVQH15` (June 16, 2025), the former Nha Trang City was reorganized into 4 wards effective July 1, 2025:

| New Ward | Merged Former Wards / Communes |
| --- | --- |
| Phường Nha Trang | Vạn Thạnh, Lộc Thọ, Vĩnh Nguyên, Tân Tiến, Phước Hòa |
| Phường Bắc Nha Trang | Vĩnh Hòa, Vĩnh Hải, Vĩnh Phước, Vĩnh Thọ, Vĩnh Lương, Vĩnh Phương |
| Phường Tây Nha Trang | Ngọc Hiệp, Phương Sài, Vĩnh Ngọc, Vĩnh Thạnh, Vĩnh Hiệp, Vĩnh Trung |
| Phường Nam Nha Trang | Phước Hải, Phước Long, Vĩnh Trường, Vĩnh Thái, Phước Đồng |

### Rescue Team CSV

Sample: `du_lieu_mau/doi_cuu_ho_mau.csv`. Re-importing replaces the team roster while keeping previously assigned team names on households. Add reinforcement teams mid-flood via **Tệp → Thêm một đội…**.

| Field | Accepted Column Headers |
| --- | --- |
| Team Name (required) | `Tên đội`, `Đội`, `Đội cứu hộ` |
| Phone | `Số điện thoại`, `SĐT`, `Số điện thoại đội trưởng` |
| Equipment / Vehicles | `Phương tiện`, `Thiết bị` |
| Coverage Area | `Phụ trách`, `Phụ trách (phường/xã)`, `Khu vực`, `Địa bàn` (separate multiple entries with `;` or `,`) |
| Notes | `Ghi chú` |

Area matching strips prefixes (`Phường`, `Xã`, `P.`) and compares whole names rather than substrings so `"Phường Nha Trang"` does not falsely match `"Phường Bắc Nha Trang"`. Enter coverage area names **with Vietnamese diacritics**.

## Data Privacy & Legal Compliance

- **No National ID (CCCD) Collection:** aligns with data minimization under Vietnam's **Personal Data Protection Law 2025** (`91/2025/QH15`, effective January 1, 2026). Any CCCD column present in source spreadsheets is ignored.
- **Sensitive Data Handling:** under **Decree `356/2025/NĐ-CP`**, national IDs and phone numbers are basic personal data, while health status is sensitive data. The application stores only **counts** of disabled/severely ill/pregnant residents per household — never diagnoses.
- **Strict Local Isolation:** `du_lieu/` is excluded from both Git (`.gitignore`) and Docker images (`.dockerignore`). Never publish real household records in public repositories or competition submissions.
- **Operational Caution:** copied Zalo reports contain names, addresses, phone numbers, and priority reasons — share only inside authorized command groups. These notes are technical guidance, not legal advice; real-world deployment requires local legal confirmation.

See [`SECURITY.md`](SECURITY.md) for full threat model, technical controls, and vulnerability disclosure guidelines.

## Prioritization Algorithm & Rules

### Priority Ranking

Sorting is **100% deterministic** (identical inputs and timestamps always yield the exact same order):

1. **Status group:** `Need Rescue` (`Cần cứu`) → `No Update` (`Chưa có tin`) → `Trapped, Temporarily Safe` (`Kẹt, tạm an toàn`) → `Assigned to Team` (`Đã giao đội`) → `Safe` (`An toàn`, only after >6h silence).
   - `Kẹt, tạm an toàn` older than **1.5 hours** escalates to the top of `Chưa có tin` (*"kẹt, quá 1,5 giờ chưa hỏi lại"*). Any incoming SOS moves it immediately to `Cần cứu`.
   - `Đã giao đội` older than **1.5 hours** without updates also escalates to the top of `Chưa có tin` (preserving the team name). Re-click **Giao cho đội này** after checking in to reset the 1.5h timer.
2. **Critical SOS flag:** households with an emergency-level message in the active flood event rank higher within the same group.
3. **Vulnerability score:** higher scores rank first. Flags parsed from attached messages combine with CSV fields without double-counting.
4. **Silence duration:** longer time since last contact ranks higher.
5. **Household ID:** final deterministic tie-breaker.

Time math uses **integer seconds** for exact 1.5h comparisons and consistent `0.1h` display rounding. If a message timestamp is in the future (clock rollback), it displays `0h` and demands immediate re-check. Next-day deadlines display the date (e.g., `"hỏi lại trước 01:00 15/12"`).

### Team Assignment Suggestion

Teams covering the active scope (selected households, or filtered rows in **Tìm vùng** if none selected) appear first (more matched households higher) → fewer active `Đã giao đội` households → team name.

### Relief Distribution Order

In the **Cứu trợ** tab: **trapped** households first → **longest wait** since last receipt (or flood start) → vulnerability score → household ID. Rescued households are excluded from home delivery. This ordering ensures fair supply allocation without altering rescue order.

### Vulnerability Scoring Weights

Defined in `loi/trong_so.py`:

| Factor | Weight |
| --- | :---: |
| Elderly | 2 |
| Young children | 2 |
| Pregnant / postpartum | 2 |
| Disabled / bedridden / seriously ill | 2 |
| Elderly living alone (bonus) | +3 |
| Zone risk level (1–3) | × 1 |

The first four vulnerability groups carry equal weight (decided December 17, 2026). Unmatched SOS messages receive bonus scoring: critical cue `+4`, group of 5+ people `+1`.

### Allowed Status Transitions

Enforced by `DUOC_CHUYEN` in `loi/trang_thai.py` (all transitions recorded in **Nhật ký**):

| From \ To | Safe | Need Rescue | Trapped (Temp. Safe) | Assigned | Rescued |
| --- | :---: | :---: | :---: | :---: | :---: |
| No update | ✓ | ✓ | ✓ | ✓ | ✓ |
| Safe | ✓ | ✓ | ✓ | ✓ | |
| Need Rescue | ✓ | ✓ | ✓ | ✓ | ✓ |
| Trapped (Temp. Safe) | ✓ | ✓ | ✓ (re-confirm) | ✓ | ✓ |
| Assigned | ✓ | ✓ | ✓ | ✓ | ✓ |
| Rescued | ✓ | ✓ | ✓ | | |

Returning to `No update` (`Chưa có tin`) is only possible via **Start New Flood Event** (`Bắt đầu đợt lũ mới`).

## Testing & Verification

Project metadata, Python requirement (`>=3.8`), empty dependency declaration, `pytest` configuration, and verification commands live in `pyproject.toml` (analogous to Rust's `Cargo.toml`). Run from the project root containing `kiem_tra.py` (substitute `py` on Windows if needed):

| Command | Purpose | Rust Equivalent |
| --- | --- | --- |
| `python -m unittest -v` | 275 unit tests (including snapshot validation) | `cargo test` |
| `python -m kiem_thu.so_dau_ra` | Byte-for-byte comparison against 12 approved shift snapshots | Snapshot test |
| `python -m kiem_thu.do_toc_do` | Benchmarks across 10 ops: 3,000 households, 750 msgs, 30 teams, 1,000 relief logs | `cargo bench` |
| `python quet_quy_tac.py` | AST coding-rule scanner across 41 Python files (0 violations expected) | `cargo clippy` |
| `python cong_cu/thu_giao_dien_that.py` | Opens real GUI, executes 5 end-to-end UI tests, closes cleanly | GUI smoke test |
| `python kiem_tra.py` | Runs all 5 checks above, reports **ĐẠT/LỖI** per step | Full suite |

Run individual steps via `python kiem_tra.py test`, `dau_ra`, `bench`, `quy_tac`, `giao_dien` (combinable). Python warnings are treated as errors; exit codes: `0` pass, `1` failure, `2` unknown step. Both `pytest` and Windows `Kiem_tra_on_dinh.bat` work out of the box.

### Output Snapshot Testing

`kiem_thu/kich_ban.py` replays a fixed-timestamp shift (40 households, 6 teams, 7 messages including a trapped note, 1 new household, team dispatch, relief delivery, rescue completion) and compares **12 golden files** byte-by-byte in `kiem_thu/dau_ra_mau/`. Run `python -m kiem_thu.so_dau_ra --ghi` only after intentional behavior changes, reviewing every diff before committing.

### Performance Benchmarks

Target limits on modest hardware for 3,000 households: list refresh / relief list / region search / report `< 1s`; team suggestion `< 0.2s`; 3,000-household import / 750 message logs / 1,000 relief logs / CSV export `< 3s`; single-message parsing `< 5ms`.

Verified results on Windows 11 (Python `3.14.3`, SQLite `3.50.4`): **10/10** operations pass with medians from `0.04 ms` (single-message parse) to `219.92 ms` (3,000-household CSV import); 275 unit tests complete in `4.15s` and 5 real GUI tests complete in `2.98s`.

### CI/CD Workflows

Under `.github/workflows/`:
- `kiem-thu.yml`: runs full core tests on Windows (Python `3.8–3.14`), Linux, and macOS (Python `3.10–3.14`); real GUI smoke tests across all 3 operating systems (Windows, Ubuntu Xvfb, macOS); AST rule & security audit (zero-dependency check, no leaked `.db`/`.env`, TOML & submission file checks); and offline non-root Docker image verification (`--network none`, `--cap-drop ALL`).
- `phat-hanh.yml`: pushing a SemVer tag (e.g., `git tag -a v1.1.0 -m "Release v1.1.0" && git push --atomic origin main v1.1.0`) re-runs the entire CI pipeline, validates tag-to-`pyproject.toml` version parity, audits the archive, generates `KhongBoSot-v1.1.0.zip` plus `.sha256` checksum, and publishes the GitHub Release automatically.
- `tu-chay-lai.yml`: when GitHub cannot provide a runner (typically macOS) and a job is cancelled before running any step, re-runs exactly those jobs, up to 5 times; real code failures are never re-run.
- `chan-doan-giao-dien-macos.yml`: manual measuring tool that loops the real-GUI smoke test on macOS (old version vs. current version on the same machine) to measure how often Tk crashes intermittently.

## Evaluation & Parsing Accuracy

```bash
python -m kiem_thu.do_ti_le_dung
```

Current benchmark on `du_lieu_mau/tin_mau_co_nhan.csv` (36 messages):
- Phone numbers (`sdt`): **36/36 (100.0%)**
- Vulnerability & critical indicators (`gia`, `tre`, `bau`, `liet`, `mot_minh`, `nguy_cap`): **36/36 (100.0%)**
- People count (`so_nguoi`): **23/36 (63.9%)** (intentionally does not guess when omitted)

**Honest caveat:** these 36 messages were authored alongside the parsing rules, so results are optimistic. Evaluate independently by passing an external CSV: `python -m kiem_thu.do_ti_le_dung path/to/file.csv`.

## Coding Constraints

Enforced via AST scanning across all 41 project Python files in `quet_quy_tac.py` (0 violations):
- No `if` / `elif` / `else` (including ternaries, comprehension filters, `match`/`case`). Uses lookup tables, SQL filters, `itertools.compress`, and 2-tuple indexing.
- No `dict` / `set` (hash tables). Deduplication uses sorting plus adjacent comparison.
- No JSON, no external APIs/networking, no LLMs → fully deterministic parsing.
- Scope applies to project source code (not Python/SQLite internals or tkinter mock keyword args).

## Project Structure

```text
chay.py                     Application entry point
Chay_KhongBoSot.bat         Windows double-click launcher
DOC_DE_HIEU.md              Plain-language architecture and concept overview
pyproject.toml              Standard Python project metadata & tool config
requirements.txt            Intentionally empty (stdlib only)
kiem_tra.py                 Unified verification runner (test, dau_ra, bench, quy_tac, giao_dien)
Kiem_tra_on_dinh.bat        Windows double-click verification runner
quet_quy_tac.py             Entry point for AST coding-rule scanner
Dockerfile                  Multi-stage container definition (base, test, runtime)
.dockerignore               Excludes local databases and temp files from Docker builds
docker-compose.yml          Offline app and headless test service definitions
README.md                   Vietnamese documentation (standard English headings)
README.en.md                Full English documentation
LICENSE                     PolyForm Noncommercial License 1.0.0
NOTICE                      Copyright notice, competition scope, and commercial contact
SECURITY.md                 Security policy and legal privacy compliance
CHANGELOG.md                Version history
RELEASE_NOTES_v1.1.0.md     GitHub Release notes for v1.1.0
.github/workflows/          CI/CD: kiem-thu.yml, phat-hanh.yml
loi/                        Core business logic (no GUI dependencies)
  tach_tin.py               Phone, headcount, and vulnerability message parser
  csdl.py                   Local SQLite persistence layer
  trang_thai.py             Statuses and DUOC_CHUYEN transition matrix
  nhan_tin.py               Message ingestion and household matching
  xep_hang.py               Deterministic ranking and region filtering
  nhap_ds.py                Header-aware CSV household importer
  doi_cuu_ho.py             Rescue team management and area-aware suggestions
  cuu_tro.py                Relief logging and fair delivery ordering
  bao_cao.py                Zalo report builder and CSV exporter
  trong_so.py               Vulnerability weights and expiry thresholds
giao_dien/                  Modular Tkinter desktop UI
  cua_so.py                 Main window and tab coordinator
  cua_so_tin.py             Incoming message intake and unmatched-message tab
  cua_so_ho.py              Household details pane and full message history dialog
  cua_so_doi.py             Rescue team roster and area-aware dispatch controls
  cua_so_cuu_tro.py         Relief distribution tab and delivery log
  cua_so_xuat.py            Zalo report copy and CSV export handlers
cong_cu/                    Quality assurance utilities
  quet_quy_tac.py           AST analyzer enforcing project coding constraints
  thu_giao_dien_that.py     Automated end-to-end real Tkinter GUI test runner
kiem_thu/                   275 unit tests, tkinter mock, accuracy & speed benchmarks
  kich_ban.py               Deterministic mock shift scenario
  so_dau_ra.py              Snapshot verifier (--ghi updates approved snapshots)
  dau_ra_mau/               12 approved golden output files
  do_toc_do.py              3,000-household performance benchmark
  do_ti_le_dung.py          Labeled-message parsing accuracy evaluator
du_lieu_mau/                40 households, 6 teams, 36 synthetic messages
tai_lieu/                   Detailed technical specifications (01–06) and presentation deck
du_lieu/                    Local SQLite runtime database (excluded from Git & Docker)
```

## Known Limitations

- Does not actively contact residents; only prevents listed households from being forgotten.
- Unlisted residents (tourists, renters) appear only after an incoming report mentions them.
- Output quality depends on the accuracy and freshness of the imported household list.
- Does not auto-scrape Zalo/Facebook; operators paste messages manually (no APIs).
- Rule-based parsing cannot understand every Vietnamese phrasing; operators must review before dispatch.
- Decisions remain human-owned; rankings only explain suggestions.
- *"Trapped, temporarily safe"* reflects only the last confirmed call; relief delivery does not count as a safety check-in.
- Team suggestion ignores real-time GPS, road accessibility, and flood depth.
- Relief catalog is fixed to 7 items (`loi/cuu_tro.py`) with no inventory tracking.
- Single-machine offline operation; no multi-device synchronization yet.
- Evaluated on synthetic datasets only; not yet field-tested in live flood response.
- Team coverage areas typed without diacritics (`Phuong Tay Nha Trang`) are not currently matched; use Vietnamese accents.
- Decimal hours display with a dot separator (`0.5 giờ`).
- UTF-16 tab-delimited Excel format should be verified on Windows Excel prior to submission.
- On low-height screens (`1280×720` or `150%` scaling), long reason/status lines in the right pane may truncate; double-click to inspect in full.

## Release Notes (v1.1.0)

**Version `v1.1.0` (December 17, 2026)** consolidates the comprehensive security and reliability audit, adds UTF-16 BOM Excel compatibility, equalizes vulnerability weights, introduces 1.5-hour follow-up escalation for assigned teams, updates Nha Trang ward samples, and packages the complete competition release (`README.md`, `README.en.md`, `LICENSE` PolyForm Noncommercial 1.0.0, `NOTICE`, `SECURITY.md`, `Dockerfile`, `CHANGELOG.md`, 3-OS CI/CD). See [`CHANGELOG.md`](CHANGELOG.md) and [`RELEASE_NOTES_v1.1.0.md`](RELEASE_NOTES_v1.1.0.md).

## Security

Please **do not open public GitHub Issues** for security vulnerabilities or personal data concerns. Follow the private reporting process and review our security architecture in [`SECURITY.md`](SECURITY.md).

## License

Copyright © 2026 Nguyễn Ngọc Duy.

This software is licensed under the **PolyForm Noncommercial License 1.0.0** (`SPDX: PolyForm-Noncommercial-1.0.0`) — see [`LICENSE`](LICENSE) for the full legal text and [`NOTICE`](NOTICE) for additional copyright information.

- **Permitted (free of charge):** source inspection, installation, competition judging, academic research, personal use, and noncommercial deployment for disaster preparedness and community rescue.
- **Prohibited without written commercial license:** commercial sale, paid redistribution, commercial service hosting, or any other commercial exploitation without prior written agreement from the author.

## Technical Stack & References

- **Runtime & Standard Library:** built exclusively on the Python standard library (`tkinter`, `sqlite3`, `csv`, `re`, `unicodedata`, `itertools`, `ast`, `unittest`, `datetime`, `pathlib`); `requirements.txt` is intentionally empty to guarantee 100% offline operation and eliminate third-party supply-chain risk.
- **Synthetic Datasets:** all files in `du_lieu_mau/` (40 households, 6 rescue teams, 36 labeled messages) are fully synthetic for testing and demonstration; phone numbers beginning with `0120…` or `0129…` do not correspond to real individuals.
- **Administrative & Regulatory References:**
  - National Assembly Standing Committee Resolution `1667/NQ-UBTVQH15` (June 16, 2025) on ward-level administrative reorganization in Nha Trang (effective July 1, 2025).
  - Vietnam's Personal Data Protection Law 2025 (`91/2025/QH15`, effective January 1, 2026) and Decree `356/2025/NĐ-CP` (referenced for data-minimization and sensitive health data handling design).
- **Author & Competition:** **Nguyễn Ngọc Duy** — Faculty of Information Technology, Nha Trang University; submitted to the *"Practical Application Software Design Competition 2026"*.