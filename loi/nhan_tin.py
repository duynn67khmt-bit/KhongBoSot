"""Ghi nhận tin cầu cứu / báo an toàn và gắn tin vào hộ.

Mọi tin đều được lưu. Tin nào chưa gắn được vào hộ nào thì tự hiện ở danh sách
"Tin chưa khớp hộ" (do câu SQL lọc ra), nên không cần rẽ nhánh if.

Báo động thì lan rộng, hạ mức thì phải chắc chắn: tin "Cần cứu" áp cho mọi hộ có số điện thoại trong tin
(báo thừa còn hơn sót). Tin "An toàn" / "Kẹt" chỉ tự áp cho hộ khớp qua số chính, và chỉ khi đúng một hộ khớp
số chính; tin "An toàn" còn phải không có dấu hiệu kẹt / mất liên lạc ("nhà bên cạnh 0120... không gọi
được": số trong tin là của hàng xóm). Hộ chỉ khớp số phụ (số người thân), trường hợp nhiều hộ khớp số chính
(tin nhắc cả số hàng xóm) và tin "An toàn" có dấu hiệu đó thì người trực xác nhận từng hộ.
"""
from itertools import compress, groupby
from typing import NamedTuple

from loi import tach_tin
from loi import trang_thai as tt


class TinChuaKhop(NamedTuple):
    ma_tin: int
    thoi_diem: str
    diem: int
    sdt: str
    so_nguoi: int
    noi_dung: str
    loai: int


def tim_ho_theo_sdt(cn, cac_sdt):
    """[(mã hộ, 1 nếu khớp số chính / 0 nếu chỉ khớp số phụ)], theo mã hộ."""
    dau_hoi = ','.join('?' * len(cac_sdt))
    cau = ('SELECT ma_ho, sdt IN (%s) FROM ho WHERE sdt IN (%s) OR sdt_phu IN (%s) ORDER BY ma_ho'
           % (dau_hoi, dau_hoi, dau_hoi))
    return [(ma, int(chinh)) for ma, chinh in cn.execute(cau, tuple(cac_sdt) * 3)]


def _lien_ket(cn, ma_tin, ma_ho, thoi_diem):
    """Gắn tin vào hộ và chuyển hộ sang trạng thái mà tin đề xuất."""
    cn.execute('INSERT OR IGNORE INTO tin_ho VALUES (?, ?)', (ma_tin, ma_ho))
    loai = cn.execute('SELECT loai FROM tin_nhan WHERE ma_tin = ?', (ma_tin,)).fetchone()[0]
    tt.chuyen(cn, ma_ho, loai, thoi_diem, 'tin #%d' % ma_tin)


def ghi_nhan_tin(cn, noi_dung, loai, thoi_diem):
    """loai: tt.CAN_CUU, tt.KET hoặc tt.AN_TOAN. Trả về (mã tin, các hộ khớp, kết quả tách)."""
    kq = tach_tin.phan_tich(noi_dung)
    con_tro = cn.execute(
        'INSERT INTO tin_nhan (thoi_diem, loai, noi_dung, sdt, so_nguoi, gia, tre, bau, liet, '
        'mot_minh, nguy_cap, diem) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)',
        (thoi_diem, loai, noi_dung, ' '.join(kq.sdt), kq.so_nguoi, kq.gia, kq.tre, kq.bau,
         kq.liet, kq.mot_minh, kq.nguy_cap, kq.diem))
    ma_tin = con_tro.lastrowid
    khop = tim_ho_theo_sdt(cn, kq.sdt)
    so_chinh = sum(chinh for _, chinh in khop)
    # Tin "an toàn" mà có dấu hiệu kẹt / mất liên lạc ("nhà bên cạnh 0120... không gọi được") chưa chắc là tin
    # của hộ có số trong tin: không tự áp, để người trực xác nhận.
    chac = int(loai != tt.AN_TOAN or kq.nguy_cap == 0)
    tu_ap = [int(loai == tt.CAN_CUU or (chinh == 1 and so_chinh == 1 and chac == 1)) for _, chinh in khop]
    ap = tuple(compress([ma for ma, _ in khop], tu_ap))
    for ma_ho in ap:
        _lien_ket(cn, ma_tin, ma_ho, thoi_diem)
    cn.commit()
    return ma_tin, ap, kq


def ho_can_xac_nhan(cn, ma_tin):
    """Hộ có số điện thoại trong tin nhưng chưa được gắn tin (tin "An toàn"/"Kẹt" khớp số phụ hoặc khớp nhiều hộ,
    tin "An toàn" có dấu hiệu kẹt / mất liên lạc).
    Trả về [(mã hộ, chủ hộ, địa chỉ đầy đủ, SĐT, SĐT phụ, 1 nếu khớp số chính)] theo mã hộ."""
    cac_sdt = cn.execute('SELECT sdt FROM tin_nhan WHERE ma_tin = ?', (ma_tin,)).fetchone()[0].split()
    dau_hoi = ','.join('?' * len(cac_sdt))
    cau = ('SELECT ma_ho, chu_ho, dia_chi, thon, phuong_xa, sdt, sdt_phu, sdt IN (%s) FROM ho h '
           'WHERE (sdt IN (%s) OR sdt_phu IN (%s)) '
           'AND NOT EXISTS (SELECT 1 FROM tin_ho t WHERE t.ma_tin = ? AND t.ma_ho = h.ma_ho) ORDER BY ma_ho'
           % (dau_hoi, dau_hoi, dau_hoi))
    return [(ma, chu, _noi(dc, thon, px), sdt, phu, int(chinh))
            for ma, chu, dc, thon, px, sdt, phu, chinh in cn.execute(cau, tuple(cac_sdt) * 3 + (ma_tin,))]


def _noi(*phan):
    return ', '.join(compress(phan, [len(p) > 0 for p in phan]))


def thong_tin_ho(cn, ma_ho):
    """(mã hộ, chủ hộ, địa chỉ đầy đủ, SĐT) để hỏi lại người trực trước khi gắn tin."""
    ma, chu, dc, thon, px, sdt = cn.execute(
        'SELECT ma_ho, chu_ho, dia_chi, thon, phuong_xa, sdt FROM ho WHERE ma_ho = ?', (ma_ho,)).fetchone()
    return ma, chu, _noi(dc, thon, px), sdt


def loai_tin(cn, ma_tin):
    """Trạng thái mà tin đề xuất (Cần cứu / Kẹt / An toàn)."""
    return cn.execute('SELECT loai FROM tin_nhan WHERE ma_tin = ?', (ma_tin,)).fetchone()[0]


def co_tin_nguy_cap(cn, cac_ma_tin):
    """Số tin có dấu hiệu nguy cấp trong các tin cho trước."""
    dau_hoi = ','.join('?' * len(cac_ma_tin))
    return cn.execute('SELECT COUNT(*) FROM tin_nhan WHERE nguy_cap = 1 AND ma_tin IN (%s)' % dau_hoi,
                      tuple(cac_ma_tin)).fetchone()[0]


def gan_tin_vao_ho(cn, ma_tin, ma_ho, thoi_diem):
    _lien_ket(cn, ma_tin, ma_ho, thoi_diem)
    cn.commit()


def _ma_ho_moi(cn, ma_tin):
    """'N0007' theo số tin. Danh sách của xã có thể đã dùng mã đó: khi ấy thêm hậu tố #2, #3...
    (trước đây hộ mới bị bỏ qua và tin của người lạ bị gắn vào hộ có sẵn)."""
    ma, so = 'N%04d' % ma_tin, 1
    while cn.execute('SELECT 1 FROM ho WHERE ma_ho = ?', (ma,)).fetchone() is not None:
        so += 1
        ma = 'N%04d#%d' % (ma_tin, so)
    return ma


def tao_ho_tu_tin(cn, ma_tin, thoi_diem):
    """Người ngoài danh sách (khách du lịch, người ở trọ...): tạo hộ mới từ nội dung tin."""
    ma_ho = _ma_ho_moi(cn, ma_tin)
    cn.execute(
        "INSERT INTO ho (ma_ho, chu_ho, sdt, thon, so_nguoi, nguoi_gia, tre_nho, ba_bau, "
        "liet_giuong, song_mot_minh, loai_vung, muc_vung, trang_thai, lan_cuoi) "
        "SELECT ?, '(ngoài danh sách)', substr(sdt || ' ', 1, instr(sdt || ' ', ' ') - 1), "
        "'chưa rõ thôn', so_nguoi, gia, tre, bau, liet, mot_minh, 'chưa rõ vùng', 2, ?, ? "
        "FROM tin_nhan WHERE ma_tin = ?",
        (ma_ho, tt.CHUA_CO_TIN, thoi_diem, ma_tin))
    _lien_ket(cn, ma_tin, ma_ho, thoi_diem)
    cn.commit()
    return ma_ho


def tao_ho_tu_cac_tin(cn, cac_ma_tin, thoi_diem):
    """Tạo hộ mới từ các tin đang chọn. Nhiều tin cùng một số điện thoại thì chỉ tạo một hộ và gắn cả các tin
    vào hộ đó (theo thứ tự tin); tin không có số thì mỗi tin một hộ. Trả về các mã hộ đã tạo."""
    khoa = sorted((cn.execute('SELECT sdt FROM tin_nhan WHERE ma_tin = ?', (m,)).fetchone()[0].split()[:1]
                   or ['#%d' % m], m) for m in cac_ma_tin)
    tao = []
    for _, nhom in groupby(khoa, key=lambda cap: cap[0]):
        cac = [m for _, m in nhom]
        ma_ho = tao_ho_tu_tin(cn, cac[0], thoi_diem)
        for m in cac[1:]:
            gan_tin_vao_ho(cn, m, ma_ho, thoi_diem)
        tao.append(ma_ho)
    return tao


def cac_tin_cua_ho(cn, ma_ho):
    """[(lúc, loại tin, nội dung)] của mọi tin đã gắn vào hộ, mới nhất trước: để người trực đọc đủ (bấm đúp vào hộ)."""
    return cn.execute('SELECT m.thoi_diem, m.loai, m.noi_dung FROM tin_ho t JOIN tin_nhan m ON m.ma_tin = t.ma_tin '
                      'WHERE t.ma_ho = ? ORDER BY m.thoi_diem DESC, m.ma_tin DESC', (ma_ho,)).fetchall()


def tin_moi_nhat(cn, ma_ho):
    """(lúc, nội dung) của tin mới nhất đã gắn vào hộ; ('', '') nếu chưa có. Để người trực đọc lại tin (vị trí,
    số người, "đã sang nhà hàng xóm"...) sau khi tin đã khớp hộ."""
    return cn.execute('SELECT m.thoi_diem, m.noi_dung FROM tin_ho t JOIN tin_nhan m ON m.ma_tin = t.ma_tin '
                      'WHERE t.ma_ho = ? ORDER BY m.thoi_diem DESC, m.ma_tin DESC LIMIT 1',
                      (ma_ho,)).fetchone() or ('', '')


def danh_dau_da_xu_ly(cn, ma_tin, ghi_chu):
    """Tin trùng, tin giả, hoặc không cần xử lý: cất khỏi danh sách chờ."""
    cn.execute('UPDATE tin_nhan SET da_xu_ly = 1, ghi_chu = ? WHERE ma_tin = ?', (ghi_chu, ma_tin))
    cn.commit()


def tin_chua_khop(cn):
    """Tin chưa gắn vào hộ nào và chưa xử lý; điểm cao lên trước, cùng điểm thì tin cũ trước."""
    return [TinChuaKhop(*dong) for dong in cn.execute(
        'SELECT m.ma_tin, m.thoi_diem, m.diem, m.sdt, m.so_nguoi, m.noi_dung, m.loai FROM tin_nhan m '
        'WHERE m.da_xu_ly = 0 AND NOT EXISTS (SELECT 1 FROM tin_ho t WHERE t.ma_tin = m.ma_tin) '
        'ORDER BY m.diem DESC, m.thoi_diem ASC, m.ma_tin ASC')]
