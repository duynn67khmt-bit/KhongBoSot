"""Cơ sở dữ liệu SQLite: một tệp duy nhất nằm trên máy của xã, không lên mạng."""
import sqlite3
from itertools import compress

from loi import cuu_tro
from loi import trang_thai as tt

LUOC_DO = """
-- Đúng một dòng: lúc bắt đầu đợt lũ hiện tại. (Tệp .db của bản 1.0 còn cột ten_xa; cột đó không dùng nữa.)
CREATE TABLE IF NOT EXISTS dot_lu (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    bat_dau TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS ho (
    ma_ho TEXT PRIMARY KEY,
    chu_ho TEXT NOT NULL DEFAULT '',
    sdt TEXT NOT NULL DEFAULT '',
    sdt_phu TEXT NOT NULL DEFAULT '',
    dia_chi TEXT NOT NULL DEFAULT '',
    thon TEXT NOT NULL DEFAULT '',
    so_nguoi INTEGER NOT NULL DEFAULT 0,
    nguoi_gia INTEGER NOT NULL DEFAULT 0,
    tre_nho INTEGER NOT NULL DEFAULT 0,
    ba_bau INTEGER NOT NULL DEFAULT 0,
    liet_giuong INTEGER NOT NULL DEFAULT 0,
    song_mot_minh INTEGER NOT NULL DEFAULT 0,
    loai_vung TEXT NOT NULL DEFAULT '',
    muc_vung INTEGER NOT NULL DEFAULT 1,
    trang_thai INTEGER NOT NULL DEFAULT 0,
    lan_cuoi TEXT NOT NULL,
    doi TEXT NOT NULL DEFAULT '',
    phuong_xa TEXT NOT NULL DEFAULT ''
);
CREATE INDEX IF NOT EXISTS ho_theo_sdt ON ho (sdt);
CREATE INDEX IF NOT EXISTS ho_theo_sdt_phu ON ho (sdt_phu);
CREATE TABLE IF NOT EXISTS trang_thai (
    ma INTEGER PRIMARY KEY,
    ten TEXT NOT NULL,
    thu_tu INTEGER NOT NULL,
    hien INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS chuyen_trang_thai (
    tu INTEGER NOT NULL,
    den INTEGER NOT NULL,
    PRIMARY KEY (tu, den)
);
CREATE TABLE IF NOT EXISTS tin_nhan (
    ma_tin INTEGER PRIMARY KEY AUTOINCREMENT,
    thoi_diem TEXT NOT NULL,
    loai INTEGER NOT NULL,
    noi_dung TEXT NOT NULL,
    sdt TEXT NOT NULL,
    so_nguoi INTEGER NOT NULL,
    gia INTEGER NOT NULL,
    tre INTEGER NOT NULL,
    bau INTEGER NOT NULL,
    liet INTEGER NOT NULL,
    mot_minh INTEGER NOT NULL,
    nguy_cap INTEGER NOT NULL,
    diem INTEGER NOT NULL,
    da_xu_ly INTEGER NOT NULL DEFAULT 0,
    ghi_chu TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS tin_ho (
    ma_tin INTEGER NOT NULL,
    ma_ho TEXT NOT NULL,
    PRIMARY KEY (ma_tin, ma_ho)
);
CREATE INDEX IF NOT EXISTS tin_ho_theo_ho ON tin_ho (ma_ho);
-- Đội cứu hộ: nhập từ tệp CSV của xã/phường (xem loi/doi_cuu_ho.py). Hộ giữ tên đội ở cột ho.doi.
CREATE TABLE IF NOT EXISTS doi (
    ten TEXT PRIMARY KEY,
    sdt TEXT NOT NULL DEFAULT '',
    phuong_tien TEXT NOT NULL DEFAULT '',
    ghi_chu TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS doi_phu_trach (
    ten_doi TEXT NOT NULL,
    khu_vuc TEXT NOT NULL,
    PRIMARY KEY (ten_doi, khu_vuc)
);
-- Đồ cứu trợ: danh mục chép từ mã nguồn (loi/cuu_tro.py) mỗi lần mở; mỗi lần phát cho một hộ là một dòng.
CREATE TABLE IF NOT EXISTS mon_cuu_tro (
    ma INTEGER PRIMARY KEY,
    ten TEXT NOT NULL,
    don_vi TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS cuu_tro (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    thoi_diem TEXT NOT NULL,
    ma_ho TEXT NOT NULL,
    mon INTEGER NOT NULL,
    so_luong INTEGER NOT NULL CHECK (so_luong > 0),
    doi TEXT NOT NULL DEFAULT ''
);
CREATE INDEX IF NOT EXISTS cuu_tro_theo_ho ON cuu_tro (ma_ho);
CREATE TABLE IF NOT EXISTS nhat_ky (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    thoi_diem TEXT NOT NULL,
    ma_ho TEXT NOT NULL,
    tu INTEGER NOT NULL,
    den INTEGER NOT NULL,
    ghi_chu TEXT NOT NULL
);
"""


# Cột thêm vào sau bản đầu tiên: (tên cột, lệnh thêm). CSDL tạo từ bản cũ sẽ được thêm cột còn thiếu.
COT_THEM_SAU = (
    ('dia_chi', "ALTER TABLE ho ADD COLUMN dia_chi TEXT NOT NULL DEFAULT ''"),
    ('phuong_xa', "ALTER TABLE ho ADD COLUMN phuong_xa TEXT NOT NULL DEFAULT ''"),
)


def _di_tru(cn):
    co_san = [dong[1] for dong in cn.execute('PRAGMA table_info(ho)')]
    for _, lenh in compress(COT_THEM_SAU, [ten not in co_san for ten, _ in COT_THEM_SAU]):
        cn.execute(lenh)


def mo(duong_dan, bay_gio):
    """Mở (hoặc tạo mới) CSDL. Bảng trạng thái, bảng chuyển và danh mục đồ cứu trợ luôn được chép lại
    từ mã nguồn."""
    cn = sqlite3.connect(duong_dan)
    cn.executescript(LUOC_DO)
    _di_tru(cn)
    cn.execute('DELETE FROM trang_thai')
    cn.executemany('INSERT INTO trang_thai VALUES (?, ?, ?, ?)', tt.BANG_TRANG_THAI)
    cn.execute('DELETE FROM chuyen_trang_thai')
    cn.executemany('INSERT INTO chuyen_trang_thai VALUES (?, ?)', tt.DUOC_CHUYEN)
    cn.execute('DELETE FROM mon_cuu_tro')
    cn.executemany('INSERT INTO mon_cuu_tro VALUES (?, ?, ?)', cuu_tro.DANH_MUC)
    cn.execute('INSERT OR IGNORE INTO dot_lu (id, bat_dau) VALUES (1, ?)', (bay_gio,))
    cn.commit()
    return cn


def luc_bat_dau(cn):
    """Lúc bắt đầu đợt lũ hiện tại, dạng 'YYYY-MM-DD HH:MM:SS'."""
    return cn.execute('SELECT bat_dau FROM dot_lu WHERE id = 1').fetchone()[0]


def bat_dau_dot_lu(cn, bay_gio):
    """Mọi hộ về 'Chưa có tin', bỏ đội đã giao, đồng hồ im lặng tính lại từ bây giờ. Nhật ký cũ vẫn giữ."""
    cn.execute('UPDATE dot_lu SET bat_dau = ? WHERE id = 1', (bay_gio,))
    cn.execute("INSERT INTO nhat_ky (thoi_diem, ma_ho, tu, den, ghi_chu) "
               "SELECT ?, ma_ho, trang_thai, ?, 'bắt đầu đợt lũ mới' FROM ho", (bay_gio, tt.CHUA_CO_TIN))
    cn.execute("UPDATE ho SET trang_thai = ?, lan_cuoi = ?, doi = ''", (tt.CHUA_CO_TIN, bay_gio))
    cn.execute("UPDATE tin_nhan SET da_xu_ly = 1, ghi_chu = 'thuộc đợt lũ trước' WHERE da_xu_ly = 0")
    cn.commit()


def nhap_ho(cn, cac_hang):
    """Thêm/cập nhật hộ. Nhập lại giữa đợt lũ chỉ sửa thông tin, không xoá trạng thái đang có."""
    cn.executemany(
        'INSERT INTO ho (ma_ho, chu_ho, sdt, sdt_phu, dia_chi, thon, so_nguoi, nguoi_gia, tre_nho, '
        'ba_bau, liet_giuong, song_mot_minh, loai_vung, muc_vung, phuong_xa, trang_thai, lan_cuoi) '
        'VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?, 0, (SELECT bat_dau FROM dot_lu WHERE id = 1)) '
        'ON CONFLICT (ma_ho) DO UPDATE SET chu_ho = excluded.chu_ho, sdt = excluded.sdt, '
        'sdt_phu = excluded.sdt_phu, dia_chi = excluded.dia_chi, thon = excluded.thon, '
        'so_nguoi = excluded.so_nguoi, '
        'nguoi_gia = excluded.nguoi_gia, tre_nho = excluded.tre_nho, ba_bau = excluded.ba_bau, '
        'liet_giuong = excluded.liet_giuong, song_mot_minh = excluded.song_mot_minh, '
        'loai_vung = excluded.loai_vung, muc_vung = excluded.muc_vung, phuong_xa = excluded.phuong_xa',
        cac_hang)
    cn.commit()
    return len(cac_hang)


def nhat_ky(cn, gioi_han):
    """Các thay đổi trạng thái mới nhất trước: (lúc, mã hộ, từ, đến, ghi chú)."""
    return cn.execute(
        'SELECT n.thoi_diem, n.ma_ho, a.ten, b.ten, n.ghi_chu FROM nhat_ky n '
        'JOIN trang_thai a ON a.ma = n.tu JOIN trang_thai b ON b.ma = n.den '
        'ORDER BY n.id DESC LIMIT ?', (gioi_han,)).fetchall()
