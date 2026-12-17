# Security Policy

Chính sách bảo mật và bảo vệ dữ liệu cá nhân cho dự án **Không Bỏ Sót** (phiên bản dự thi `v1.1.0` — Khoa Công nghệ Thông tin, Trường Đại học Nha Trang).

## Supported Versions

| Version | Supported | Status |
| --- | :---: | --- |
| `1.1.x` | Yes | Current competition release (audited 2026-12-17) |
| `1.0.x` | No | Superseded by `1.1.0`; please upgrade |
| `< 1.0.0` | No | Early prototype, unsupported |

## Reporting a Vulnerability

Vui lòng **không tạo GitHub Issue công khai** đối với lỗ hổng bảo mật, lỗi có thể gây bỏ sót hộ dân nghiêm trọng (lỗi an toàn vận hành), hoặc rủi ro lộ lọt dữ liệu cá nhân.

Hãy báo cáo riêng qua một trong các kênh sau:
1. **GitHub Security Advisories** (khuyến nghị): mở tab **Security → Advisories → Report a vulnerability** trên kho mã nguồn.
2. **Liên hệ trực tiếp tác giả:** `duy.nn.67khmt@ntu.edu.vn`.

Vui lòng kèm theo trong báo cáo:
- Phiên bản phần mềm và hệ điều hành / phiên bản Python (hoặc Docker image).
- Các bước tái hiện tối thiểu (chỉ sử dụng dữ liệu giả lập trong `du_lieu_mau/`, **không gửi dữ liệu thật**).
- Tác động dự kiến (bảo mật, rò rỉ dữ liệu, hay nguy cơ ảnh hưởng đến an toàn người dân).

Thời gian phản hồi mục tiêu trong thời gian chấm thi:
- Xác nhận tiếp nhận: trong vòng **24 giờ**.
- Đánh giá mức độ và kế hoạch khắc phục: trong vòng **72 giờ**.

## Security Architecture & Threat Model

**Không Bỏ Sót** áp dụng thiết kế giảm thiểu bề mặt tấn công (*minimal attack surface*):

- **Offline-first / Zero Network:** không gọi HTTP/API, không tích hợp telemetry, không gửi dữ liệu ra ngoài. Khi chạy bằng `docker-compose.yml`, container được cô lập hoàn toàn bằng `network_mode: "none"`.
- **Zero External Python Dependencies:** `requirements.txt` để trống có chủ ý; không cài thư viện từ PyPI, loại bỏ rủi ro tấn công chuỗi cung ứng (*supply-chain attacks*) ở tầng gói Python.
- **No Dynamic Evaluation / AST Policy Enforcement:** toàn bộ **41 tệp Python** trong dự án được quét tự động bằng bộ phân tích AST (`quet_quy_tac.py`) để ngăn `eval`, `exec`, `hashlib`, `dict`/`set`, `json` và các cách lách quy tắc (`builtins.dict`…).
- **Human-in-the-Loop Safety:** phần mềm không tự động liên lạc hay ẩn hộ dân đang cần xử lý; các thao tác nhạy cảm có hộp thoại xác nhận với nút mặc định là **Không**.

## Implemented Security & Safety Controls

Các cơ chế đã được tích hợp và kiểm chứng tính đến bản `v1.1.0`:

| Nhóm kiểm soát | Cơ chế bảo vệ cụ thể |
| --- | --- |
| **CSV Formula Injection** | Các ô dữ liệu xuất ra bắt đầu bằng `=` được vô hiệu hóa để ngăn Excel tự thực thi công thức độc hại. |
| **Input & Phone Sanitization** | Cột không thuộc danh sách cho phép (như CCCD, ngày sinh) bị bỏ qua hoàn toàn. Ô SĐT loại bỏ chuỗi số không hợp lệ (ví dụ CCCD 12 chữ số). Tin nhắn rất dài được xử lý an toàn, tránh treo ứng dụng. |
| **Header-Based CSV Validation** | Tự từ chối tệp không có dòng tiêu đề hợp lệ (thay vì đoán cột theo vị trí). Báo cáo mọi bất thường ở hộp thoại **CHÚ Ý**. |
| **Unicode & Keyword Hardening** | Hỗ trợ chuẩn hóa tiếng Việt không dấu và chữ tổ hợp Unicode (`"nuoc toi co"`, `"ngat"`, `"1m8"`) để không bỏ lọt dấu hiệu nguy cấp. |
| **False-Safe Prevention** | Tin có dấu hiệu nguy hiểm khi sắp ghi *Kẹt/An toàn*, tin khớp SĐT phụ/hàng xóm, tin báo an toàn kèm dấu hiệu mất liên lạc, thao tác gắn tin hoặc bỏ qua tin đều yêu cầu xác nhận rõ ràng (mặc định **Không**). |
| **Time Integrity Safeguard** | Tính toán thời gian bằng số giây nguyên. Nếu đồng hồ máy bị chỉnh lùi (giờ tin > giờ máy), hệ thống hiển thị `0` giờ và đánh dấu cần hỏi lại ngay thay vì âm thầm ẩn hộ. |
| **Duplicate Identity Protection** | Trùng mã hộ trong CSV sẽ tách định danh riêng theo SĐT/tên (`H002#0120000201`), tránh ghi đè trạng thái từ hộ này sang hộ khác. |
| **Audit Trail** | Toàn bộ chuyển đổi trạng thái được ghi lại tại tab **Nhật ký** trong SQLite cục bộ. |
| **Container Hardening** | `Dockerfile` chạy bằng người dùng không đặc quyền (`appuser`, UID `1000`), tách stage `test`/`runtime`, cô lập mạng (`network_mode: "none"`), `no-new-privileges:true`, `cap_drop: ["ALL"]` và chặn `du_lieu/` qua `.dockerignore`. |

## Personal Data Protection & Legal Compliance

- **Luật Bảo vệ dữ liệu cá nhân 2025 (`91/2025/QH15`, hiệu lực 01/01/2026):** áp dụng nguyên tắc tối thiểu hóa dữ liệu — **không thu thập số CCCD**, chỉ lưu thông tin cần thiết cho cứu hộ.
- **Nghị định `356/2025/NĐ-CP`:** số định danh cá nhân và SĐT là dữ liệu cá nhân cơ bản; tình trạng sức khỏe là dữ liệu nhạy cảm. Phần mềm chỉ lưu **số lượng người** liệt/khuyết tật/bệnh nặng hoặc bà bầu trong mỗi hộ, **không lưu tên bệnh hay bệnh án**.
- **Bảo vệ kho mã nguồn và gói nộp thi:** thư mục `du_lieu/` (chứa `khong_bo_sot.db`) bị chặn cứng bởi cả `.gitignore` và `.dockerignore`. Toàn bộ dữ liệu trong `du_lieu_mau/` là giả lập (`0120…`, `0129…`).
- *Lưu ý: các mục trên là biện pháp kỹ thuật hỗ trợ tuân thủ, không thay thế ý kiến pháp lý. Khi triển khai thực tế tại địa phương, đơn vị vận hành cần cán bộ pháp chế thẩm định cơ sở pháp lý và quy trình lưu trữ/xóa dữ liệu sau đợt lũ.*

## Known Security Limitations & Deployment Hardening

Để minh bạch khi dự thi và triển khai thực tế, người dùng cần nắm các giới hạn hiện tại:

1. **Cơ sở dữ liệu SQLite chưa mã hóa ở mức tệp (at-rest encryption):** `du_lieu/khong_bo_sot.db` chưa dùng SQLCipher. **Khuyến nghị:** bật mã hóa toàn ổ đĩa ở mức hệ điều hành (BitLocker trên Windows, FileVault trên macOS, LUKS trên Linux) và phân quyền tài khoản máy bàn trực riêng biệt.
2. **Chưa có cơ chế đăng nhập / phân quyền nội bộ (RBAC):** phần mềm giả định đặt tại máy tính bàn trực có kiểm soát vật lý. **Khuyến nghị:** khóa màn hình khi rời bàn trực và chỉ cho phép cán bộ trực tiếp nhận quyền truy cập.
3. **Báo cáo Zalo chứa thông tin cá nhân (PII):** nội dung sao chép gồm họ tên, địa chỉ, SĐT và lý do ưu tiên. Chỉ dán vào nhóm Zalo điều hành kín, có thẩm quyền; thu hồi/xóa tin nhắn sau khi kết thúc đợt lũ theo quy định địa phương.
4. **Rà soát trước khi nộp bài hoặc đẩy tag công khai:**
   - Kiểm tra không có tệp `du_lieu/*.db`, CSV thật hay ảnh chụp màn hình dữ liệu thật trong lịch sử Git.
   - Kiểm tra gói `KhongBoSot-v1.1.0.zip` và Docker image chỉ chứa dữ liệu mẫu trong `du_lieu_mau/`.
   - Sao lưu định kỳ tệp `khong_bo_sot.db` ra thiết bị lưu trữ ngoài được mã hóa trong mùa mưa bão.

## Automated Security & Quality Checks

Trước mỗi bản phát hành hoặc bài nộp, chạy lệnh kiểm tra đầy đủ:

```bash
python kiem_tra.py
```

Hoặc kiểm tra riêng bộ quét quy tắc mã nguồn và toàn bộ 275 bài test:

```bash
python quet_quy_tac.py
python -m unittest -v
```

Trên GitHub Actions, workflow `.github/workflows/kiem-thu.yml` tự động chạy lại các bước trên qua Windows (Python 3.8–3.14), Linux và macOS (Python 3.10–3.14).