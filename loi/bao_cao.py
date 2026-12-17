"""Báo cáo để dán vào nhóm Zalo điều hành, và xuất danh sách CSV cho các đội.
Cả hai lấy đúng danh sách đang lọc theo vùng (tim), nếu có. Báo cáo kết thúc bằng một dòng tình hình cứu trợ."""
from itertools import compress

from loi import csdl, cuu_tro, nhan_tin, xep_hang


def _dong_bao_cao(d):
    phan = ('%d. %s %s (%s)' % (d.thu_hang, d.ma_ho, d.chu_ho, xep_hang.dia_chi_day_du(d)),
            d.ten_trang_thai, d.ly_do, 'SĐT ' + d.sdt, '%.1f giờ từ tin cuối' % d.gio)
    co = (True, True, len(d.ly_do) > 0, len(d.sdt) > 0, True)
    return ' – '.join(compress(phan, co))


def gio_ngay(thoi_diem):
    """'2026-12-14 10:00:00' -> '10:00 14/12'."""
    return '%s %s/%s' % (thoi_diem[11:16], thoi_diem[8:10], thoi_diem[5:7])


def van_ban(cn, bay_gio, so_dong=10, tim=''):
    loc = ' '.join(tim.split())
    tieu_de = ' – '.join(compress(('[KHÔNG BỎ SÓT] báo cáo lúc ' + gio_ngay(bay_gio),
                                   'đợt lũ từ ' + gio_ngay(csdl.luc_bat_dau(cn)), 'vùng tìm: ' + loc),
                                  (True, True, len(loc) > 0)))
    dem = ' | '.join('%s: %d' % (ten, so) for _, ten, so in xep_hang.dem_trang_thai(cn))
    chua_khop = len(nhan_tin.tin_chua_khop(cn))
    tat_ca = xep_hang.bang_uu_tien(cn, bay_gio, 1, tim)
    bang = tat_ca[:so_dong]
    # Báo cáo chỉ in vài hộ đầu: nói rõ còn bao nhiêu hộ, để người đọc trong nhóm Zalo không tưởng là đủ.
    con = len(tat_ca) - len(bang)
    them = list(compress(('… còn %d hộ nữa cần kiểm tra: xem danh sách đầy đủ trong phần mềm.' % con,), (con > 0,)))
    return '\n'.join([tieu_de, '%s | Tin chưa khớp hộ: %d' % (dem, chua_khop), 'ƯU TIÊN KIỂM TRA:']
                     + [_dong_bao_cao(d) for d in bang] + them + [cuu_tro.tom_tat(cn, bay_gio, tim)])


TIEU_DE_CSV = ('Thứ hạng', 'Mã hộ', 'Chủ hộ', 'Địa chỉ', 'Thôn/Tổ', 'Phường/Xã', 'SĐT', 'Số người',
               'Trạng thái', 'Lý do ưu tiên', 'Giờ từ tin cuối', 'Đội')


def ghi_csv(cn, bay_gio, duong_dan, tim=''):
    """Ghi bảng ưu tiên (đang lọc theo vùng nếu có) ra CSV mở được bằng Excel. Trả về số hộ đã ghi."""
    bang = xep_hang.bang_uu_tien(cn, bay_gio, 1, tim)
    xep_hang.ghi_tep_excel(duong_dan, TIEU_DE_CSV, [(
        d.thu_hang, d.ma_ho, d.chu_ho, d.dia_chi, d.thon, d.phuong_xa, d.sdt, d.so_nguoi,
        d.ten_trang_thai, d.ly_do, '%.1f' % d.gio, d.doi) for d in bang])
    return len(bang)
