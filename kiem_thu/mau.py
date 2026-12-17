"""Dữ liệu dùng chung cho các bài kiểm thử (giả lập, không phải người thật)."""
import csv
import io
import shutil
import tempfile
from pathlib import Path

from loi import csdl, nhap_ds

T_BAT_DAU = '2026-12-14 08:00:00'

# ma_ho, chu_ho, sdt, sdt_phu, dia_chi, thon, so_nguoi, nguoi_gia, tre_nho, ba_bau,
# liet_giuong, song_mot_minh, loai_vung, muc_vung, phuong_xa
HO = (
    ('H001', 'Bà A', '0120000101', '', 'Số 5 hẻm 2', 'Thôn Bến Cũ', 1, 1, 0, 0, 0, 1, 'vùng trũng', 3,
     'Phường Bắc Nha Trang'),
    ('H002', 'Ông B', '0120000102', '', '12 Lê Lợi', 'Thôn Đồng Cát', 4, 0, 1, 0, 0, 0, 'ven sông', 2,
     'Phường Tây Nha Trang'),
    ('H003', 'Chị C', '0120000103', '0120000199', '', 'Thôn Gò Sạn', 3, 0, 0, 1, 0, 0, 'chân đồi', 1,
     'Phường Tây Nha Trang'),
    ('H004', 'Anh D', '0120000104', '', 'Cạnh trạm y tế', 'Tổ 7', 2, 1, 0, 0, 1, 0, 'vùng trũng', 2,
     'Phường Nam Nha Trang'),
    ('H005', 'Anh E', '0120000105', '', '', 'Tổ 7', 2, 0, 0, 0, 0, 0, '', 1, ''),
)


def thu_muc_tam(bai_kiem_thu):
    """Thư mục tạm, tự xoá khi bài kiểm thử xong. Lỗi khi xoá được bỏ qua: trên Windows, phần mềm
    diệt virus có thể còn giữ tệp vừa ghi một lúc, không phải lỗi của phần mềm."""
    duong_dan = tempfile.mkdtemp()
    bai_kiem_thu.addCleanup(shutil.rmtree, duong_dan, True)
    return duong_dan


def doc_bang(duong_dan):
    """Đọc một tệp bảng (tệp mẫu, tệp xuất) thành danh sách hàng: giải mã như khi nhập (UTF-16, UTF-8 hay
    Windows-1258); dấu ngăn là dấu xuất hiện nhiều nhất ở dòng đầu (tab, phẩy hay chấm phẩy)."""
    van_ban = nhap_ds.giai_ma(Path(duong_dan).read_bytes())
    dong_dau = van_ban.split('\n', 1)[0]
    return list(csv.reader(io.StringIO(van_ban), delimiter=max(('\t', ',', ';'), key=dong_dau.count)))


def csdl_mau(bai_kiem_thu):
    """CSDL trong bộ nhớ: đợt lũ bắt đầu lúc 08:00, có 5 hộ, tất cả 'Chưa có tin'.
    Kết nối tự đóng khi bài kiểm thử xong."""
    cn = csdl.mo(':memory:', T_BAT_DAU)
    bai_kiem_thu.addCleanup(cn.close)
    csdl.bat_dau_dot_lu(cn, T_BAT_DAU)
    csdl.nhap_ho(cn, HO)
    return cn


def trang_thai_cua(cn, ma_ho):
    return cn.execute('SELECT trang_thai FROM ho WHERE ma_ho = ?', (ma_ho,)).fetchone()[0]
