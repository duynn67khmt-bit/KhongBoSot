# Không Bỏ Sót — Phần Mềm Trực Lũ Cho Xã/Phường

[🇻🇳 Tiếng Việt](README.md) | [🇬🇧 English](README.en.md)

![Version](https://img.shields.io/badge/version-1.1.0-0A66C2)
![Python](https://img.shields.io/badge/python-3.8%2B-3776AB)
![Dependencies](https://img.shields.io/badge/dependencies-zero%20(stdlib%20only)-2EA043)
![Mode](https://img.shields.io/badge/mode-100%25%20offline-555555)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS%20%7C%20Docker-6E5494)
![License](https://img.shields.io/badge/license-PolyForm--Noncommercial--1.0.0-D97706)

> Bài dự thi cuộc thi **"Thiết kế phần mềm ứng dụng thực tế năm 2026"** — Khoa Công nghệ Thông tin, Trường Đại học Nha Trang.

## Overview

**Không Bỏ Sót** là phần mềm chạy ngoại tuyến (offline) tại máy tính bàn trực của xã/phường để theo dõi từng hộ dân trong vùng nguy cơ ngập lụt, tiếp nhận tin cầu cứu, điều phối đội cứu hộ theo khu vực và ghi nhận phân phát đồ cứu trợ công bằng.

Người dân **không phải cài đặt bất kỳ ứng dụng nào**. Toàn bộ dữ liệu nằm cục bộ trên máy tính của xã/phường và vận hành bình thường khi mất điện lưới hoặc mất kết nối Internet.

## Problem Statement & Context

Khi lũ lớn, những người nguy hiểm nhất thường **không thể tự gửi tin cầu cứu**: điện thoại hết pin, mất sóng, hoặc người cao tuổi sống một mình. Các bản đồ cứu hộ tự phát chủ yếu gom tin từ mạng xã hội nên dễ bỏ sót đúng nhóm dễ tổn thương này.

Theo phương án phòng chống thiên tai, chính quyền cơ sở đã lập sẵn **danh sách từng hộ** trong vùng nguy hiểm. **Không Bỏ Sót** tận dụng trực tiếp danh sách đó:

1. **Trước mùa lũ:** xã nhập danh sách hộ (CSV xuất từ Excel, có cột phường/xã theo bản đồ hành chính mới từ 01/07/2025) và danh sách đội cứu hộ, mỗi thứ một lần.
2. **Khi có lũ:** mỗi tin cầu cứu, cuộc gọi xác minh, hoặc báo cáo "hộ này an toàn" từ đội cứu hộ đều được gắn vào đúng hộ.
3. **Ưu tiên theo sự im lặng:** hộ lâu không có tin tự nổi lên đầu danh sách, xếp theo mức độ dễ tổn thương để làm thứ tự đi gõ cửa kiểm tra.
4. **Cơ chế hết hạn xác nhận (1,5 giờ):** hộ ở trạng thái *"Kẹt, tạm an toàn"* (đã xác nhận an toàn tại thời điểm hỏi, chưa di dời được) có thời hạn 1,5 giờ; quá hạn chưa hỏi lại sẽ tự quay lên đầu nhóm *"Chưa có tin"*. Hộ *"Đã giao đội"* quá 1,5 giờ chưa có tin cập nhật cũng tự nổi lên để người trực kiểm tra lại với đội.
5. **Điều phối đội trực quan:** chọn đội bằng thao tác bấm chọn; đội phụ trách khu vực của hộ (hoặc vùng đang lọc) đứng đầu, đội đang giữ ít hộ hơn xếp trước.
6. **Cứu trợ công bằng:** ghi nhận theo từng hộ (món, số lượng, giờ, đội phát). Hộ kẹt được phát trước, tiếp theo là hộ chờ lâu nhất, tránh bỏ sót hộ khó tiếp cận trong khi hộ gần đường nhận lặp lại nhiều lần.

Bối cảnh thực tế tại Khánh Hòa:
- Lũ tháng 11/2025, công an tỉnh tiếp nhận hơn 3.000 cuộc gọi SOS: https://vietnamnet.vn/en/police-in-khanh-hoa-received-over-3-000-sos-calls-during-flood-crisis-2465486.html
- Sáng 20/11/2025, người dân Nam Nha Trang phải gõ mái tôn để kêu cứu: https://vnexpress.net/nguoi-vung-lu-mong-duoc-cuu-4969194.html
- Phương án sơ tán của tỉnh yêu cầu chính quyền cơ sở lập danh sách từng hộ, phân công hỗ trợ người già, trẻ em, người khuyết tật: https://www.vietnamplus.vn/khanh-hoa-san-sang-so-tan-dan-truoc-nguy-co-lu-vuot-bao-dong-iii-post1136453.vnp

## Core Principles

**Tính mạng con người là quan trọng nhất trong mọi hoàn cảnh.** Thứ tự ưu tiên của phần mềm chỉ là lớp đệm giúp cân bằng việc phân chia nhân lực, đội cứu hộ và nhu yếu phẩm; phần mềm không thay thế phán đoán của con người. Người trực luôn là người quyết định cuối cùng và phần mềm **không bao giờ giấu** một hộ đang cần xử lý.

## Key Features

- Chạy **100% offline**, không cần Internet, không phụ thuộc thư viện ngoài (`requirements.txt` để trống có chủ ý).
- Tách thông tin tất định (số điện thoại, số người, dấu hiệu dễ tổn thương và nguy cấp) từ tin nhắn tiếng Việt có dấu hoặc không dấu mà không dùng LLM hay gọi API.
- Quản lý trạng thái hộ với cơ chế nhắc hỏi lại sau **1,5 giờ** (*Kẹt, tạm an toàn*, *Đã giao đội*) và **6 giờ** (*An toàn*).
- Lọc theo vùng không dấu, khớp chính xác số tổ/thôn (`to 3` không lẫn `Tổ 30`), hỗ trợ tìm theo tên phường/xã cũ nếu ghi trong ô địa chỉ.
- Cảnh báo xác nhận an toàn cho người trực (nút mặc định là **Không**) khi tin nguy cấp sắp bị gắn là *An toàn/Kẹt*, khi khớp số phụ/số hàng xóm, khi gắn tin lạ hoặc bỏ qua tin.
- Xuất báo cáo dán Zalo theo đúng vùng đang lọc và xuất CSV định dạng UTF-16 có BOM (ngăn tab) mở chuẩn tiếng Việt trong Excel, kèm chặn công thức CSV injection (`=`).
- Đóng gói sẵn `Dockerfile` đa tầng (chạy không cần quyền `root`, cô lập mạng `network_mode: "none"` trong Docker Compose, hỗ trợ chạy kiểm thử giao diện headless qua `xvfb`).

## Installation

### Native Installation (Recommended for Windows)

1. Cài đặt **Python 3.8 trở lên** (khuyến nghị **Python 3.11+**, đã kiểm chứng tới **Python 3.14.3**) từ https://www.python.org/downloads/.
   Khi cài trên Windows, tích chọn **"Add python.exe to PATH"**. Bộ cài chuẩn đã bao gồm sẵn `tkinter` và `SQLite`.
2. Không cần cài thêm thư viện ngoài (`pip`), không cần Internet.
3. Giải nén và chép toàn bộ thư mục dự án (thư mục chứa `chay.py`) vào vị trí có quyền ghi (ví dụ `Documents` hoặc `Desktop`). **Không chạy trực tiếp từ bên trong tệp ZIP.**

### Running with Docker

Yêu cầu: đã cài Docker (và Docker Compose nếu dùng `docker-compose.yml`). Ảnh nền dùng `debian:bookworm-slim` với Python 3.11, `python3-tk`, phông tiếng Việt (`fonts-dejavu-core`) và múi giờ `Asia/Ho_Chi_Minh`.

**Chạy bộ kiểm thử tự động trong container (headless, không cần màn hình):**

```bash
docker build --target test -t khongbosot:1.1.0-test .
docker run --rm --network none khongbosot:1.1.0-test
```

**Chạy giao diện desktop trên Linux (X11 forwarding) và lưu dữ liệu bền vững:**

```bash
docker build --target runtime -t khongbosot:1.1.0 .
xhost +local:docker   # cho phép container kết nối X11 cục bộ
docker run --rm \
  --network none \
  --security-opt no-new-privileges:true \
  -e DISPLAY="$DISPLAY" \
  -v /tmp/.X11-unix:/tmp/.X11-unix:ro \
  -v "$(pwd)/du_lieu:/app/du_lieu" \
  khongbosot:1.1.0
```

Hoặc dùng Docker Compose:

```bash
# Chạy kiểm thử đầy đủ (gồm giao diện thật qua xvfb)
docker compose --profile test run --rm test

# Chạy ứng dụng desktop (Linux X11 / WSLg)
docker compose up --build app
```

> Lưu ý: đảm bảo thư mục `./du_lieu` trên máy chủ có quyền ghi cho UID `1000` (`appuser`). Trên Windows không dùng WSLg, nên chạy trực tiếp bằng `Chay_KhongBoSot.bat` thay vì Docker X11.

## Usage

- **Windows:** nhấp đúp `Chay_KhongBoSot.bat` (tự ưu tiên lệnh `py` nếu có, chạy được ngay cả khi quên tích "Add python.exe to PATH"), **hoặc**
- **Dòng lệnh (Windows/Linux/macOS):** mở cửa sổ lệnh tại thư mục gốc chứa `chay.py` và chạy:

```bash
python chay.py
# hoặc trên Windows nếu python chưa có trong PATH:
py chay.py
```

Dữ liệu cục bộ được lưu tại `du_lieu/khong_bo_sot.db` (tự khởi tạo trong lần chạy đầu tiên).

## Quick Start (5-Minute Demo)

Bố cục màn hình chính: bên trái là ô **Nhận tin mới**, ô **Tìm vùng** và **Danh sách ưu tiên**; bên phải là thông tin **hộ đang chọn** và ô chọn đội. Hàng thẻ màu phía trên thống kê số hộ theo từng trạng thái. Các tab gồm: **Danh sách ưu tiên**, **Tin chưa khớp**, **Cứu trợ**, **Đội cứu hộ**, **Nhật ký**. Các thao tác ít dùng nằm trong menu **Tệp**; xem nhanh hướng dẫn tại **Trợ giúp → Cách dùng**.

Dữ liệu mẫu gồm **40 hộ giả lập** thuộc 4 phường mới của Nha Trang (Nha Trang, Bắc Nha Trang, Tây Nha Trang, Nam Nha Trang) và **6 đội cứu hộ giả lập**:

1. **Tệp → Bắt đầu đợt lũ mới…** → chọn **Có** (Yes). Không cần gõ tên xã/phường vì thông tin đã nằm trong địa chỉ từng hộ.
2. **Tệp → Nhập danh sách hộ (CSV)…** → chọn `du_lieu_mau/ho_mau.csv` → 40 hộ hiển thị trên danh sách.
3. **Tệp → Nhập danh sách đội cứu hộ (CSV)…** → chọn `du_lieu_mau/doi_cuu_ho_mau.csv` → tab **Đội cứu hộ (6)**.
4. Tại ô **Nhận tin mới**, dán một tin trong `du_lieu_mau/tin_mau.txt` → bấm **Ghi: CẦN CỨU**. Hộ có số điện thoại khớp nhảy lên đầu danh sách với nền đỏ.
5. Gọi xác minh, nếu hộ báo *"kẹt trên gác, tạm ổn"*: dán ghi chép cuộc gọi (có hai mẫu ở cuối `du_lieu_mau/tin_mau.txt`) → bấm **Ghi: KẸT, TẠM AN TOÀN**. Hộ chuyển nền cam, ghi lý do `"kẹt, hỏi lại trước HH:MM"`.
   - Tin có dấu hiệu nguy hiểm tức thời (nước tới cổ, bất tỉnh…) nhưng người trực bấm *KẸT* hoặc *AN TOÀN* sẽ bật hộp thoại hỏi lại (mặc định **Không**).
   - Tin báo *An toàn/Kẹt* chỉ tự cập nhật khi khớp đúng **một hộ** qua **số chính**; nếu khớp số phụ, nhắc số hàng xóm hoặc chứa dấu hiệu kẹt/mất liên lạc (*"nhà bên cạnh 0120… không gọi được"*), phần mềm hỏi từng hộ (mặc định **Không**).
   - Tin *Cần cứu* cập nhật toàn bộ hộ khớp số.
6. Chọn một hộ để xem chi tiết ở khung bên phải (tên, địa chỉ kèm phường, SĐT, tin mới nhất rút gọn, lý do ưu tiên, tình trạng). **Bấm đúp** vào hộ để đọc toàn bộ lịch sử tin nhắn. Có thể giữ `Ctrl` để chọn nhiều hộ và bấm **Cần cứu**, **Kẹt, tạm an toàn**, **An toàn**, **Đã cứu**.
   - Trên màn hình thấp (`1280×720` hoặc phóng chữ `150%`), dòng lý do và tình trạng ở khung phải có thể bị cắt bớt; thông tin đầy đủ luôn xem được ở hàng bảng và hộp thoại bấm đúp.
7. Giao đội: ô chọn đội bên dưới đã gợi ý sẵn một đội; bấm chọn đội khác (không cần gõ tên) rồi bấm **Giao cho đội này**. Nhãn *"cùng khu vực"* chỉ đội phụ trách phường/tổ của hộ đang chọn.
8. Tin từ số lạ (`0129…`) chuyển vào tab **Tin chưa khớp**: gắn vào hộ đang chọn (có hỏi xác nhận), tạo hộ mới (nhiều tin cùng một số chỉ tạo một hộ), hoặc bỏ qua (hỏi xác nhận và cảnh báo nếu có tin **NGUY CẤP**).
9. Lọc vùng ngập: gõ tên vùng vào ô **Tìm vùng** (ví dụ `tay nha trang`, `ben cu`, hoặc tên cũ `vinh ngoc`; hỗ trợ không dấu) → danh sách chỉ còn hộ vùng đó, đánh lại thứ tự từ 1 và ưu tiên đội phụ trách vùng đó. Số tổ khớp nguyên số (`to 3` không ra `Tổ 30`); nhiều điều kiện ngăn bằng dấu phẩy (ví dụ `nam nha trang, to 7`). Bấm **Xoá** để xem lại toàn bộ.
10. Tab **Cứu trợ**: hộ kẹt đứng đầu, sau đó là hộ chờ lâu nhất. Chọn hộ, món hàng, số lượng, đội → **Ghi đã phát**. Xuất toàn bộ qua **Tệp → Xuất nhật ký cứu trợ (CSV)…**.
11. Bấm **Copy báo cáo (dán Zalo)** ở góc trên phải để dán vào nhóm điều hành, hoặc **Tệp → Xuất danh sách đang hiện (CSV)…** để gửi đội cứu hộ. Cả hai đều tôn trọng bộ lọc hiện tại; cuối báo cáo Zalo có dòng tổng hợp cứu trợ.

Danh sách tự làm mới mỗi phút để cập nhật số giờ im lặng và giữ nguyên lựa chọn đội, món, số lượng đang chọn. Cửa sổ tự co giãn cho màn hình máy chiếu `1024×768`, laptop `1366×768` hoặc mức phóng chữ `150%`.

## Data Formats (CSV)

### Household List CSV

Có thể xuất trực tiếp từ Excel bằng **Lưu thành → CSV UTF-8** (dấu phẩy hoặc chấm phẩy đều được; định dạng *"Unicode Text"* / *"Text (Tab delimited)"* cũng được hỗ trợ). Nếu lỡ lưu *"CSV (Comma delimited)"* trên Windows tiếng Việt, phần mềm vẫn đọc đúng bảng mã Windows-1258; tuy nhiên trên Windows tiếng Anh kiểu này làm mất dấu ngay khi lưu, do đó luôn ưu tiên **CSV UTF-8**.

Phần mềm nhận diện cột **theo tên ở dòng tiêu đề** (không phân biệt dấu hay thứ tự) trong 10 dòng đầu tiên, vì vậy tệp có dòng tiêu đề bảng (*"DANH SÁCH HỘ…"*) ở trên vẫn đọc chính xác. Xem mẫu: `du_lieu_mau/ho_mau.csv`.

**Tương thích Excel:** ba tệp mẫu (`ho_mau.csv`, `doi_cuu_ho_mau.csv`, `tin_mau_co_nhan.csv`) và toàn bộ tệp CSV xuất ra được lưu dạng **UTF-16 có BOM, ngăn cột bằng tab**. Khi nhấp đúp mở bằng Excel trên Windows (kể cả định dạng vùng tiếng Việt dùng dấu chấm phẩy hay tiếng Anh dùng dấu phẩy), dữ liệu hiển thị đúng tiếng Việt và tách cột chuẩn.

| Trường thông tin | Tên cột được nhận diện |
| --- | --- |
| Mã hộ | Mã hộ, Mã số hộ (thiếu mã sẽ sinh `TU-` + SĐT hoặc tên không dấu; trùng mã sẽ gắn hậu tố `#<SĐT/tên>` để giữ nguyên danh tính khi nhập lại) |
| Họ tên chủ hộ | Họ tên, Họ và tên, Họ tên chủ hộ, Chủ hộ |
| Số điện thoại | Số điện thoại, SĐT, Điện thoại |
| SĐT phụ (con cháu, hàng xóm) | SĐT phụ, Số điện thoại phụ, SĐT người thân |
| Địa chỉ | Địa chỉ, Số nhà, Nơi ở |
| Thôn/Tổ | Thôn/Tổ, Thôn, Tổ, Tổ dân phố, Khu phố, Xóm |
| Phường/Xã | Phường/Xã, Phường, Xã, Xã/Phường, Phường/Xã mới (theo bản đồ từ 01/07/2025; nên ghi tên cũ trong Địa chỉ, ví dụ `"Số 12 đường Ven Sông (Vĩnh Ngọc cũ)"`) |
| Số nhân khẩu | Số nhân khẩu, Số người, Nhân khẩu |
| Người già | Người già, Người cao tuổi (số người) |
| Trẻ nhỏ | Trẻ nhỏ, Trẻ em (số người) |
| Bà bầu | Bà bầu, Phụ nữ mang thai (số người) |
| Liệt / khuyết tật / bệnh nặng | Liệt/khuyết tật/bệnh nặng, Khuyết tật, Bệnh nặng, Liệt (số người) |
| Ở một mình | Ở một mình, Neo đơn (`1`, `x`, hoặc `Có`) |
| Loại vùng | Loại vùng, Vùng, Khu vực (vùng trũng, ven sông, chân đồi…) |
| Mức nguy cơ của vùng | Mức nguy cơ (1-3), Mức vùng (`1`, `2`, `3`, hoặc thấp / trung bình / cao) |

Quy tắc kiểm tra an toàn khi nhập:
- Cột không thuộc bảng trên (như số CCCD, ngày sinh, giới tính) bị **bỏ qua và không nạp vào phần mềm**.
- Ô SĐT chỉ giữ số hợp lệ (chuỗi 12 chữ số như CCCD bị để trống; số mất `0` đầu do Excel như `905123456` được tự khôi phục; ô có hai số thì số thứ hai chuyển thành SĐT phụ).
- Tệp không có dòng tiêu đề sẽ đọc theo thứ tự cột của bảng (riêng Phường/Xã đọc ở cột 15 để tương thích tệp 14 cột cũ). Nếu dòng đầu không chứa chữ số (giống một tiêu đề không nhận diện được), phần mềm **từ chối tệp** và báo rõ lý do.
- Dấu tách cột (phẩy, chấm phẩy, tab) được chọn theo dấu khớp dòng tiêu đề, tránh lỗi khi địa chỉ chứa nhiều dấu phẩy.
- Sau khi nhập, hộp thoại **CHÚ Ý** liệt kê mọi bất thường (dòng bỏ qua, SĐT không hợp lệ, ô số lỗi, mã hộ trùng). Nhập lại giữa đợt lũ chỉ cập nhật thông tin hộ, không xóa trạng thái đang trực.

### Administrative Boundaries Update (Nha Trang, Effective July 1, 2025)

Theo Nghị quyết `1667/NQ-UBTVQH15` ngày 16/06/2025, TP Nha Trang cũ được sắp xếp thành 4 phường mới từ ngày 01/07/2025:

| Phường mới | Gồm các phường, xã cũ |
| --- | --- |
| Phường Nha Trang | Vạn Thạnh, Lộc Thọ, Vĩnh Nguyên, Tân Tiến, Phước Hòa |
| Phường Bắc Nha Trang | Vĩnh Hòa, Vĩnh Hải, Vĩnh Phước, Vĩnh Thọ, xã Vĩnh Lương, xã Vĩnh Phương |
| Phường Tây Nha Trang | Ngọc Hiệp, Phương Sài, xã Vĩnh Ngọc, Vĩnh Thạnh, Vĩnh Hiệp, Vĩnh Trung |
| Phường Nam Nha Trang | Phước Hải, Phước Long, Vĩnh Trường, xã Vĩnh Thái, Phước Đồng |

### Rescue Team CSV

Xem mẫu: `du_lieu_mau/doi_cuu_ho_mau.csv`. Nhập lại tệp sẽ thay thế danh sách đội cũ nhưng các hộ đã giao vẫn giữ tên đội đã gán. Bổ sung đội tăng cường giữa đợt bằng **Tệp → Thêm một đội…**.

| Trường thông tin | Tên cột được nhận diện |
| --- | --- |
| Tên đội (bắt buộc) | Tên đội, Đội, Đội cứu hộ |
| Số điện thoại | Số điện thoại, SĐT, Số điện thoại đội trưởng |
| Phương tiện | Phương tiện, Thiết bị |
| Phụ trách | Phụ trách, Phụ trách (phường/xã), Khu vực, Địa bàn (nhiều nơi cách nhau bởi `;` hoặc `,`) |
| Ghi chú | Ghi chú |

So khớp khu vực bỏ qua tiền tố `"Phường"`, `"Xã"`, `"P."` và so nguyên tên (không so chuỗi con), nhờ đó `"Phường Nha Trang"` không bị khớp nhầm với `"Phường Bắc Nha Trang"`. Hiện nên nhập tên khu vực phụ trách **có dấu**.

## Data Privacy & Legal Compliance

- **Không thu thập số CCCD:** tuân thủ nguyên tắc tối thiểu hóa dữ liệu theo **Luật Bảo vệ dữ liệu cá nhân 2025** (số `91/2025/QH15`, hiệu lực 01/01/2026). Nếu tệp gốc của xã chứa cột CCCD, phần mềm tự bỏ qua.
- **Bảo vệ dữ liệu nhạy cảm:** theo **Nghị định 356/2025/NĐ-CP**, số định danh cá nhân và số điện thoại là dữ liệu cá nhân cơ bản, còn tình trạng sức khỏe là dữ liệu nhạy cảm. Phần mềm chỉ lưu *số người* liệt/khuyết tật/bệnh nặng hoặc bà bầu trong hộ để xếp ưu tiên, tuyệt đối không lưu tên bệnh.
- **Lưu trữ cô lập:** `du_lieu/` bị loại khỏi Git (`.gitignore`) và khỏi ảnh Docker (`.dockerignore`). Không đưa dữ liệu thật lên kho mã nguồn công khai hay gói nộp dự thi.
- **Lưu ý vận hành:** báo cáo dán Zalo chứa tên, địa chỉ, SĐT và lý do ưu tiên — chỉ chia sẻ trong nhóm điều hành có thẩm quyền. Ghi chú này mang tính kỹ thuật, không phải ý kiến pháp lý; khi triển khai thực tế cần xác nhận của cán bộ pháp chế địa phương.

Chi tiết chính sách bảo mật và hướng dẫn báo cáo lỗ hổng xem tại [`SECURITY.md`](SECURITY.md).

## Prioritization Algorithm & Rules

### Priority Ranking

Thứ tự luôn **tất định** (cùng dữ liệu và thời điểm luôn cho một kết quả duy nhất):

1. **Theo trạng thái:** `Cần cứu` → `Chưa có tin` → `Kẹt, tạm an toàn` → `Đã giao đội` → `An toàn` (quá 6 giờ im lặng).
   - Hộ `Kẹt, tạm an toàn` quá **1,5 giờ** chưa hỏi lại tự chuyển lên đầu nhóm `Chưa có tin` (*"kẹt, quá 1,5 giờ chưa hỏi lại"*). Nếu nhận tin cầu cứu sẽ lập tức sang `Cần cứu`.
   - Hộ `Đã giao đội` quá **1,5 giờ** chưa có tin cũng lên đầu nhóm `Chưa có tin` (*"đã giao đội, quá 1,5 giờ chưa có tin: hỏi lại đội"*, vẫn giữ tên đội). Bấm lại **Giao cho đội này** để đặt lại hạn 1,5 giờ.
2. **Tin báo nguy cấp:** hộ có tin báo nguy cấp trong đợt lũ hiện tại (ngập mái, cô lập, bất tỉnh…) đứng trước trong cùng nhóm.
3. **Điểm dễ tổn thương:** cao hơn xếp trước. Dấu hiệu trích xuất từ tin gắn vào hộ được cộng gộp với hồ sơ CSV mà không tính trùng hai lần.
4. **Thời gian im lặng:** chờ lâu hơn xếp trước.
5. **Mã hộ:** tiêu chí phân định cuối cùng.

Thời gian được tính bằng **số giây nguyên** để so sánh chính xác mốc `1,5 giờ` và hiển thị đồng nhất (làm tròn `0,1 giờ`). Nếu đồng hồ máy bị chỉnh lùi (giờ tin muộn hơn giờ máy), phần mềm hiện `0` giờ và yêu cầu hỏi lại ngay. Hạn hỏi lại sang ngày hôm sau hiển thị kèm ngày (ví dụ `"hỏi lại trước 01:00 15/12"`).

### Team Assignment Suggestion

Đội phụ trách khu vực đang khoanh (các hộ đang chọn, hoặc danh sách theo ô **Tìm vùng** nếu chưa chọn hộ) xếp đầu (khớp nhiều hộ hơn đứng trước) → đội đang giữ ít hộ `Đã giao đội` hơn → tên đội.

### Relief Distribution Order

Tại tab **Cứu trợ**: hộ **kẹt** lên đầu → hộ **chờ lâu nhất** kể từ lần nhận gần nhất (chưa nhận tính từ lúc bắt đầu đợt lũ) → điểm dễ tổn thương → mã hộ. Hộ đã cứu không nằm trong danh sách phát tại nhà. Thứ tự này chỉ phục vụ chia đồ công bằng, không làm thay đổi thứ tự cứu người.

### Vulnerability Scoring Weights

Cấu hình tại `loi/trong_so.py`:

| Dấu hiệu | Điểm |
| --- | --- |
| Người già | 2 |
| Trẻ nhỏ | 2 |
| Bà bầu / sản phụ | 2 |
| Có người liệt / khuyết tật / bệnh nặng | 2 |
| Người già ở một mình (cộng thêm) | 3 |
| Mức nguy cơ vùng (1–3) | × 1 |

Bốn nhóm dễ tổn thương đầu tiên có trọng số ngang nhau (chốt ngày 17/12/2026). Tin cầu cứu chưa khớp hộ được cộng thêm: dấu hiệu nguy cấp `+4`, tin từ 5 người trở lên `+1`.

### Allowed Status Transitions

Quy định tại bảng `DUOC_CHUYEN` trong `loi/trang_thai.py` (mọi thay đổi đều ghi vào tab **Nhật ký**):

| Từ \ Sang | An toàn | Cần cứu | Kẹt, tạm an toàn | Đã giao đội | Đã cứu |
| --- | :---: | :---: | :---: | :---: | :---: |
| Chưa có tin | ✓ | ✓ | ✓ | ✓ | ✓ |
| An toàn | ✓ | ✓ | ✓ | ✓ | |
| Cần cứu | ✓ | ✓ | ✓ | ✓ | ✓ |
| Kẹt, tạm an toàn | ✓ | ✓ | ✓ (xác nhận lại) | ✓ | ✓ |
| Đã giao đội | ✓ | ✓ | ✓ | ✓ | ✓ |
| Đã cứu | ✓ | ✓ | ✓ | | |

Quay về `Chưa có tin` chỉ thực hiện qua chức năng **Bắt đầu đợt lũ mới**.

## Testing & Verification

Dự án sử dụng `pyproject.toml` làm tệp cấu hình chuẩn (tương đương `Cargo.toml` của Rust): khai báo phiên bản, yêu cầu Python `3.8+`, không phụ thuộc gói ngoài, cấu hình `pytest` và các lệnh kiểm tra. Có thể chạy trực tiếp bằng PowerShell hoặc terminal tại thư mục gốc chứa `kiem_tra.py` (thay `python` bằng `py` trên Windows nếu cần):

| Lệnh | Mục đích kiểm tra | Tương đương Rust |
| --- | --- | --- |
| `python -m unittest -v` | 275 bài kiểm thử (bao gồm đối chiếu đầu ra) | `cargo test` |
| `python -m kiem_thu.so_dau_ra` | So sánh từng byte 12 tệp đầu ra buổi trực giả lập với bản mẫu đã duyệt | Snapshot test |
| `python -m kiem_thu.do_toc_do` | Đo tốc độ 10 tác vụ với 3.000 hộ, 750 tin, 30 đội, 1.000 lần phát cứu trợ | `cargo bench` |
| `python quet_quy_tac.py` | Quét tuân thủ quy tắc lập trình AST trên 41 tệp Python (kỳ vọng 0 vi phạm) | `cargo clippy` |
| `python cong_cu/thu_giao_dien_that.py` | Mở cửa sổ thật, chạy 5 kịch bản thao tác kiểm tra nút/tab rồi tự đóng | GUI smoke test |
| `python kiem_tra.py` | Chạy trọn bộ 5 bước trên, in **ĐẠT/LỖI** từng bước | Full check |

Hỗ trợ chạy riêng từng bước: `python kiem_tra.py test`, `dau_ra`, `bench`, `quy_tac`, `giao_dien` (hoặc ghép nhiều bước). Cảnh báo của Python được tính là lỗi; mã thoát `0` = đạt hết, `1` = có bước lỗi, `2` = sai tên bước. Có thể chạy bằng `pytest` hoặc nhấp đúp `Kiem_tra_on_dinh.bat` trên Windows.

### Output Snapshot Testing

`kiem_thu/kich_ban.py` mô phỏng một buổi trực cố định giờ (40 hộ, 6 đội, 7 tin gồm tin *kẹt*, tạo hộ mới, giao đội gợi ý, phát cứu trợ, báo đã cứu) và đối chiếu từng byte **12 tệp đầu ra** trong `kiem_thu/dau_ra_mau/`. Khi cố ý thay đổi nghiệp vụ, chạy `python -m kiem_thu.so_dau_ra --ghi` và rà soát lại toàn bộ tệp khác biệt trước khi commit.

### Performance Benchmarks

Ngưỡng chấp nhận cho máy yếu với dữ liệu 3.000 hộ: làm mới danh sách ưu tiên / cứu trợ / tìm vùng / báo cáo `< 1s`; gợi ý đội `< 0,2s`; nhập 3.000 hộ / ghi 750 tin / ghi 1.000 lần phát đồ / xuất CSV `< 3s`; tách một tin `< 5ms`.

Kết quả đo kiểm chứng trên Windows 11 (Python `3.14.3`, SQLite `3.50.4`): đạt **10/10** tác vụ với trung vị từ `0,04 ms` (tách một tin) đến `219,92 ms` (nhập 3.000 hộ); 275 bài kiểm thử hoàn tất trong `4,15s` và 5 bài kiểm thử giao diện thật hoàn tất trong `2,98s`.

### CI/CD Workflows

Các workflow trong `.github/workflows/`:
- `kiem-thu.yml`: tự chạy toàn bộ kiểm thử khi đẩy mã trên Windows (Python 3.8–3.14), Linux và macOS (Python 3.10–3.14); kiểm tra giao diện thật trên Windows và Linux; quét quy tắc mã nguồn.
- `phat-hanh.yml`: khi đẩy thẻ phiên bản (ví dụ `git tag -a v1.1.0 -m "Release v1.1.0" && git push --atomic origin main v1.1.0`), hệ thống kiểm thử lại toàn bộ trước khi đóng gói `KhongBoSot-v1.1.0.zip` và đăng tại mục **Releases**.
- `tu-chay-lai.yml`: khi GitHub không cấp được runner (thường là macOS) và job bị hủy mà chưa chạy bước nào, tự chạy lại đúng các job đó, tối đa 5 lần; lỗi mã thật thì không chạy lại.
- `chan-doan-giao-dien-macos.yml`: công cụ chạy tay, chạy lặp bộ thử giao diện thật trên macOS (bản cũ so với bản hiện tại trên cùng một máy) để đo tần suất sập chập chờn của Tk.

## Evaluation & Parsing Accuracy

```bash
python -m kiem_thu.do_ti_le_dung
```

Kết quả đo trên `du_lieu_mau/tin_mau_co_nhan.csv` (36 tin):
- Nhận diện số điện thoại (`sdt`): **36/36 (100,0%)**
- Nhận diện các dấu hiệu (`gia`, `tre`, `bau`, `liet`, `mot_minh`, `nguy_cap`): **36/36 (100,0%)**
- Nhận diện số người (`so_nguoi`): **23/36 (63,9%)** (khi tin không nêu rõ, phần mềm không suy đoán)

**Lưu ý trung thực:** bộ 36 tin này do chính nhóm phát triển biên soạn cùng lúc với bộ luật tách tin nên số liệu mang tính lạc quan. Để đánh giá khách quan hơn, truyền tệp CSV do người khác biên soạn vào lệnh: `python -m kiem_thu.do_ti_le_dung duong_dan_toi_tep.csv`.

## Coding Constraints

Áp dụng cho mã nguồn dự án (được kiểm tra tự động bằng AST trên 41 tệp Python qua `quet_quy_tac.py`, 0 vi phạm):
- Không dùng `if` / `elif` / `else` (bao gồm biểu thức điều kiện ba ngôi, comprehension có `if`, `match`/`case`). Thay thế bằng tra bảng, lọc SQL, `itertools.compress`, hoặc chọn chỉ số tuple.
- Không dùng `dict` / `set` (bảng băm). Loại trùng bằng sắp xếp và so sánh hai phần tử kề nhau.
- Không dùng JSON, không gọi API/mạng, không dùng LLM → đảm bảo tách tin tất định.
- Phạm vi: chỉ áp dụng cho mã dự án (không áp dụng cho phần nội bộ của Python, SQLite hay mock GUI kiểm thử).

## Project Structure

```text
chay.py                     Điểm khởi chạy phần mềm
Chay_KhongBoSot.bat         Khởi chạy nhanh bằng nhấp đúp trên Windows
DOC_DE_HIEU.md              Tài liệu tóm tắt dễ đọc về ý tưởng và cách hoạt động
pyproject.toml              Cấu hình chuẩn Python (phiên bản, yêu cầu, kiểm thử)
requirements.txt            Để trống có chủ ý (chỉ dùng thư viện chuẩn)
kiem_tra.py                 Trình chạy kiểm tra tổng hợp (test, dau_ra, bench, quy_tac, giao_dien)
Kiem_tra_on_dinh.bat        Khởi chạy kiem_tra.py trên Windows
quet_quy_tac.py             Điểm gọi bộ quét quy tắc lập trình AST
Dockerfile                  Đóng gói container đa tầng (base, test, runtime)
.dockerignore               Loại dữ liệu nhạy cảm/tạm khỏi ảnh Docker
docker-compose.yml          Cấu hình chạy app offline và test headless
README.md                   Tài liệu chính (tiếng Việt, tiêu đề chuẩn tiếng Anh)
README.en.md                Tài liệu đầy đủ bằng tiếng Anh
LICENSE                     Giấy phép PolyForm Noncommercial License 1.0.0
NOTICE                      Thông báo bản quyền, phạm vi dự thi và liên hệ cấp phép thương mại
SECURITY.md                 Chính sách bảo mật và tuân thủ dữ liệu cá nhân
CHANGELOG.md                Lịch sử thay đổi theo phiên bản
RELEASE_NOTES_v1.1.0.md     Ghi chú phát hành GitHub Release v1.1.0
.github/workflows/          CI/CD: kiem-thu.yml, phat-hanh.yml
loi/                        Tầng nghiệp vụ lõi (không phụ thuộc GUI)
  tach_tin.py               Tách SĐT, số người, dấu hiệu từ tin cầu cứu
  csdl.py                   Lớp truy cập SQLite cục bộ
  trang_thai.py             Trạng thái hộ và bảng chuyển trạng thái DUOC_CHUYEN
  nhan_tin.py               Ghi nhận và gắn tin vào hộ
  xep_hang.py               Thuật toán xếp hạng ưu tiên và lọc vùng
  nhap_ds.py                Nhập danh sách hộ từ CSV
  doi_cuu_ho.py             Quản lý và gợi ý đội cứu hộ
  cuu_tro.py                Ghi nhận và xếp thứ tự phát cứu trợ
  bao_cao.py                Tạo báo cáo dán Zalo và xuất CSV
  trong_so.py               Trọng số ưu tiên và ngưỡng hạn hỏi lại
giao_dien/                  Giao diện đồ họa tkinter (tách mô-đun theo chức năng)
  cua_so.py                 Cửa sổ chính và điều phối các tab
  cua_so_tin.py             Khu vực nhận tin mới và xử lý tin chưa khớp
  cua_so_ho.py              Hiển thị chi tiết hộ và lịch sử tin nhắn
  cua_so_doi.py             Quản lý và gợi ý điều phối đội cứu hộ
  cua_so_cuu_tro.py         Tab ghi nhận và theo dõi phát đồ cứu trợ
  cua_so_xuat.py            Tạo báo cáo Zalo và xuất tệp CSV
cong_cu/                    Công cụ kiểm soát chất lượng
  quet_quy_tac.py           Bộ phân tích AST kiểm tra quy tắc lập trình
  thu_giao_dien_that.py     Kiểm thử tự động cửa sổ tkinter thật
kiem_thu/                   275 bài test, mock tkinter, đo độ chính xác & tốc độ
  kich_ban.py               Kịch bản buổi trực giả lập
  so_dau_ra.py              Đối chiếu snapshot (--ghi để cập nhật mẫu)
  dau_ra_mau/               12 tệp đầu ra mẫu đã duyệt
  do_toc_do.py              Đo hiệu năng quy mô xã 3.000 hộ
  do_ti_le_dung.py          Đo độ chính xác tách tin trên dữ liệu có nhãn
du_lieu_mau/                40 hộ, 6 đội, 36 tin giả lập (không phải dữ liệu thật)
tai_lieu/                   Tài liệu thiết kế chi tiết (01–06) và bản trình bày dự thi
du_lieu/                    Cơ sở dữ liệu SQLite cục bộ (bị loại khỏi Git & Docker)
```

## Known Limitations

- Không tự động liên lạc với người dân; chỉ bảo đảm không hộ nào **trong danh sách** bị lãng quên.
- Người ngoài danh sách (khách vãng lai, người trọ) chỉ xuất hiện khi có tin báo.
- Kết quả phụ thuộc độ chính xác và cập nhật của danh sách hộ đầu vào.
- Không tự thu thập tin từ Zalo/Facebook; người trực chủ động dán nội dung vào phần mềm.
- Bộ luật tách tin chưa bao quát mọi cách diễn đạt tiếng Việt; người trực cần rà soát trước khi điều đội.
- Phần mềm chỉ đề xuất và giải thích lý do; quyết định cuối cùng thuộc về con người.
- Trạng thái *"Kẹt, tạm an toàn"* chỉ phản ánh thời điểm xác nhận gần nhất; việc phát đồ cứu trợ không tự tính là đã hỏi lại tình hình an toàn.
- Gợi ý đội chưa tính đến vị trí GPS thời gian thực, đường ngập hay mực nước.
- Danh mục đồ cứu trợ cố định 7 món (`loi/cuu_tro.py`), chưa quản lý tồn kho.
- Hoạt động đơn máy (offline), chưa đồng bộ đa máy.
- Mới thử nghiệm trên dữ liệu giả lập, chưa kiểm chứng thực địa trong đợt lũ thật.
- Khu vực phụ trách của đội nhập không dấu (`Phuong Tay Nha Trang`) chưa được khớp cùng khu vực; nên nhập có dấu.
- Số giờ hiển thị dùng dấu chấm thập phân (`0.5 giờ`).
- Định dạng xuất UTF-16 ngăn tab được chọn theo chuẩn Excel; nên kiểm tra mở trực tiếp trên Excel Windows trước khi nộp.
- Màn hình thấp (`1280×720` hoặc phóng chữ `150%`) có thể cắt bớt dòng lý do/tình trạng ở khung phải; bấm đúp vào hộ để đọc đầy đủ.

## Release Notes (v1.1.0)

Phiên bản **`v1.1.0` (17/12/2026)** hoàn thiện rà soát lỗi chéo, bổ sung bảo vệ CSV/UTF-16, cân bằng trọng số dễ tổn thương, tự nâng cảnh báo hộ *Đã giao đội* quá 1,5 giờ và đóng gói đầy đủ hồ sơ dự thi (README song ngữ, `LICENSE` PolyForm Noncommercial 1.0.0, `NOTICE`, `SECURITY.md`, `Dockerfile`, `CHANGELOG.md`). Chi tiết đầy đủ xem tại [`CHANGELOG.md`](CHANGELOG.md) và [`RELEASE_NOTES_v1.1.0.md`](RELEASE_NOTES_v1.1.0.md).

## Security

Nếu phát hiện lỗ hổng bảo mật hoặc vấn đề liên quan đến dữ liệu cá nhân, vui lòng **không mở Issue công khai**. Đọc hướng dẫn báo cáo an toàn và mô hình mối đe dọa tại [`SECURITY.md`](SECURITY.md).

## License

Bản quyền © 2026 Nguyễn Ngọc Duy.

Phần mềm này được cấp phép theo **PolyForm Noncommercial License 1.0.0** (`SPDX: PolyForm-Noncommercial-1.0.0`) — xem toàn văn tại [`LICENSE`](LICENSE) và thông báo đi kèm tại [`NOTICE`](NOTICE).

- **Được phép (miễn phí):** xem mã nguồn, cài đặt, chạy kiểm thử phục vụ chấm thi, nghiên cứu học thuật, sử dụng cá nhân và triển khai phi lợi nhuận phục vụ phòng chống thiên tai, cứu hộ cộng đồng.
- **Không được phép:** bán, phân phối thu phí, tích hợp vào sản phẩm/dịch vụ thương mại hoặc khai thác vì mục đích lợi nhuận khi chưa có thỏa thuận cấp phép thương mại bằng văn bản từ tác giả.

## Technical Stack & References

- **Runtime & Standard Library:** phát triển hoàn toàn trên thư viện chuẩn của Python (`tkinter`, `sqlite3`, `csv`, `re`, `unicodedata`, `itertools`, `ast`, `unittest`, `datetime`, `pathlib`); tệp `requirements.txt` để trống có chủ ý nhằm bảo đảm khả năng vận hành ngoại tuyến 100% và loại bỏ rủi ro phụ thuộc gói bên thứ ba.
- **Dữ liệu mẫu (Synthetic Datasets):** toàn bộ tệp trong `du_lieu_mau/` (40 hộ, 6 đội cứu hộ, 36 tin nhắn có nhãn) được khởi tạo giả lập hoàn toàn để phục vụ kiểm thử và trình diễn; các dãy số điện thoại định dạng `0120…` và `0129…` không thuộc về bất kỳ cá nhân thực nào.
- **Căn cứ hành chính & quy chiếu kỹ thuật:**
  - Nghị quyết số `1667/NQ-UBTVQH15` ngày 16/06/2025 của Ủy ban Thường vụ Quốc hội về sắp xếp đơn vị hành chính cấp xã tại TP. Nha Trang (hiệu lực từ 01/07/2025).
  - Luật Bảo vệ dữ liệu cá nhân 2025 (số `91/2025/QH15`, hiệu lực từ 01/01/2026) và Nghị định `356/2025/NĐ-CP` (làm cơ sở tham chiếu kỹ thuật cho nguyên tắc tối thiểu hóa dữ liệu và bảo vệ dữ liệu sức khỏe nhạy cảm).
- **Tác giả & Dự thi:** **Nguyễn Ngọc Duy** — Khoa Công nghệ Thông tin, Trường Đại học Nha Trang; bài dự thi cuộc thi *"Thiết kế phần mềm ứng dụng thực tế năm 2026"*.