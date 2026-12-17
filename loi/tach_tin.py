"""Tách thông tin từ tin cầu cứu.

Cách làm: so khớp mẫu chữ (biểu thức chính quy) đã viết sẵn. Cùng một tin
luôn cho cùng một kết quả (tất định). Không dùng if/else, không dùng dict/set.

Mỗi dấu hiệu có hai mẫu: một cho tin gõ có dấu, một cho tin đã bỏ dấu.
Mẫu không dấu chỉ giữ những cụm ít nhầm (ví dụ không dùng "cu" vì "Bến Cũ"
bỏ dấu cũng thành "ben cu", không dùng "toi co" vì "tôi có" bỏ dấu cũng vậy).
"""
import re
import unicodedata
from itertools import compress
from typing import NamedTuple

from loi import trong_so


class KetQua(NamedTuple):
    sdt: tuple        # các số điện thoại (đã chuẩn hoá, không trùng, đã sắp xếp)
    so_nguoi: int     # số người nêu trong tin (0 = tin không nói rõ)
    gia: int          # 1 = có người già
    tre: int          # 1 = có trẻ nhỏ
    bau: int          # 1 = có bà bầu / sản phụ
    liet: int         # 1 = có người liệt, khuyết tật, bệnh nặng
    mot_minh: int     # 1 = có người ở một mình
    nguy_cap: int     # 1 = nguy hiểm tức thời, hoặc bị kẹt / cô lập / mất liên lạc
    diem: int         # điểm ưu tiên của tin
    nguy_hiem: int    # 1 = nguy hiểm tức thời (nước tới cổ, bất tỉnh...), phần nặng nhất của nguy_cap


# ---------- Số điện thoại ----------
# 0 hoặc 84 / +84, theo sau là 9 chữ số; giữa các chữ số có thể có dấu cách, chấm, gạch.
MAU_SDT = re.compile(r'(?<!\d)(?:\+?84|0)(?:[\s.\-]?\d){9}(?!\d)')


def bo_dau(van_ban):
    """'Cứu Với' -> 'cuu voi': chữ thường, bỏ dấu, đổi đ thành d."""
    tach = unicodedata.normalize('NFD', van_ban.lower())
    giu = [unicodedata.category(ky_tu) != 'Mn' for ky_tu in tach]
    return ''.join(compress(tach, giu)).replace('đ', 'd')


def chuan_hoa_sdt(chuoi):
    """' +84 120-000-101 ' -> '0120000101'. Chuỗi rỗng giữ nguyên là rỗng."""
    chu_so = re.sub(r'\D', '', chuoi)
    return re.sub(r'^84(?=\d{9}$)', '0', chu_so)


def khong_trung(danh_sach):
    """Bỏ phần tử trùng mà không dùng set/hash: sắp xếp rồi so hai phần tử đứng cạnh nhau."""
    xep = sorted(danh_sach)
    giu = [True] + [truoc != sau for truoc, sau in zip(xep, xep[1:])]
    return tuple(compress(xep, giu))


def tim_sdt(van_ban):
    return khong_trung([chuan_hoa_sdt(so) for so in MAU_SDT.findall(van_ban)])


# ---------- Số người (chạy trên văn bản đã bỏ dấu và đã xoá số điện thoại) ----------
MAU_TONG_NGUOI = re.compile(
    r'(?<!\d)(\d{1,2})\s*(?:nguoi|ng|nhan khau|khau|mang|thanh vien)\b')
MAU_NHOM_NGUOI = re.compile(
    r'(?<!\d)(\d{1,2})\s*(?:cu|ong|ba|chau|em be|be|tre|con nho|nguoi lon|nguoi gia|ng gia|vo chong)\b')
MAU_TUOI = re.compile(r'(?<!\d)(\d{1,3})\s*(?:tuoi|t)\b')
# Độ sâu ngập: chỉ lấy con số đứng sau chữ "ngập" hoặc "nước", có thể xen vài chữ như "sâu", "lên",
# "tới", "khoảng". Nhờ vậy "nhà cách bờ sông 5m" không bị hiểu là ngập sâu 5 m.
# Số chữ đệm có giới hạn ({0,6}): tin dài toàn chữ "nước nước..." không làm máy treo (trước đây chạy lâu theo
# bình phương độ dài tin).
_TRUOC_DO_SAU = (r'\b(?:ngap|nuoc)(?:\s+(?:sau|len|toi|den|cao|tren|qua|khoang|tam|gan|hon|chung|ca|ngap|'
                 r'nuoc|da|dang|roi|nha|vao)){0,6}\s*')
MAU_SAU_MET = re.compile(_TRUOC_DO_SAU + r'(\d{1,2}(?:[.,]\d)?)\s*(?:m|met)\b')   # "ngập 2,5m", "nước lên tới 2 mét"
MAU_SAU_KIEU_1M5 = re.compile(_TRUOC_DO_SAU + r'(\d)m(\d)\b')                     # "ngập 1m5"
MAU_SAU_CM = re.compile(_TRUOC_DO_SAU + r'(\d{2,3})\s*(?:cm|phan)\b')              # "ngập 180cm", "ngập 80 phân"
MAU_SAU_KHOANG = re.compile(                                                       # "ngập 2-3m": lấy số lớn
    _TRUOC_DO_SAU + r'\d{1,2}(?:[.,]\d)?\s*[-–]\s*(\d{1,2}(?:[.,]\d)?)\s*(?:m|met)\b')
SAU_NGUY_HIEM = 1.6       # mét; nước ngang đầu người lớn, quá đầu trẻ em
SAU_TOI_DA = 10.0         # mét; số lớn hơn thường là khoảng cách ("cách nước 20m"), không phải độ sâu


def _mau(co_dau, khong_dau):
    return (re.compile(co_dau), re.compile(khong_dau))


NGUOI_GIA = _mau(
    r'\bcụ\b|người già|ông bà|bà cụ|ông cụ|lớn tuổi|già yếu|cao tuổi|ông nội|bà nội|'
    r'ông ngoại|bà ngoại|mẹ già|cha già|bố già|vợ chồng già|ông già|bà già',
    r'\b(?:nguoi gia|lon tuoi|gia yeu|cao tuoi|ong ba|ba cu|ong cu|cu gia|cu ong|cu ba|'
    r'ong noi|ba noi|ong ngoai|ba ngoai|me gia|vo chong gia|ong gia|ba gia)\b')

TRE_NHO = _mau(
    r'trẻ em|trẻ nhỏ|em bé|\bbé\b|con nhỏ|cháu nhỏ|cháu bé|con nít|sơ sinh|mới sinh|tháng tuổi',
    r'\b(?:tre em|tre nho|em be|con nho|chau nho|chau be|con nit|so sinh|moi sinh|thang tuoi)\b')

BA_BAU = _mau(
    r'bà bầu|có bầu|đang bầu|mang bầu|mang thai|có thai|thai phụ|sắp sinh|sắp đẻ|'
    r'chuyển dạ|sản phụ|bà đẻ|mới đẻ|vừa đẻ|vừa sinh|bầu \d+ tháng|thai \d+ tháng',
    r'\b(?:ba bau|co bau|dang bau|mang bau|mang thai|co thai|thai phu|sap sinh|sap de|'
    r'chuyen da|san phu|ba de|moi de|vua de|vua sinh)\b|\b(?:bau|thai) \d+ thang')

LIET_BENH = _mau(
    r'liệt|tai biến|đột quỵ|khuyết tật|xe lăn|nằm một chỗ|không đi lại được|không tự đi|'
    r'bệnh nặng|bệnh tim|bệnh nền|chạy thận|thở oxy|khiếm thị|ốm nặng',
    r'\b(?:liet|tai bien|dot quy|khuyet tat|xe lan|nam mot cho|khong di lai duoc|benh nang|'
    r'benh tim|benh nen|chay than|tho oxy|khiem thi|om nang)\b')

MOT_MINH = _mau(
    r'một mình|neo đơn',
    r'\b(?:mot minh|neo don)\b')

# "Nguy cấp" = nguy hiểm tức thời HOẶC bị kẹt / cô lập / mất liên lạc. Tách hai nhóm để biết tin nào
# đe doạ tính mạng ngay: tin như vậy mà sắp ghi là "An toàn" hay "Kẹt, tạm an toàn" thì phải hỏi lại.
# Bản không dấu chỉ dùng cụm ít nhầm. Các cụm dễ trùng câu thường ("tôi có", "tối mai", "đến mai", "qua đâu")
# phải đi sau chữ "nước"/"ngập" (mực nước) hoặc "lên"/"leo"/"ngồi" (trèo lên mái) mới tính.
NGUY_HIEM = _mau(
    r'mái nhà|tới mái|đến mái|lên mái|ngập mái|trên mái|mái tôn|nóc nhà|tới cổ|đến cổ|ngang cổ|'
    r'tới ngực|đến ngực|ngang ngực|tới đầu|đến đầu|ngập đầu|qua đầu|'
    r'(?:tới|đến|ngập|lên) (?:tầng|lầu) (?:2|hai)|sập|sạt lở|cuốn trôi|chảy xiết|lũ quét|kiệt sức|'
    r'cấp cứu|khẩn cấp|nguy kịch|đuối nước|chết đuối|trên cây|đi viện gấp|bị thương|chảy máu|ngất|ngạt|'
    r'bất tỉnh|hôn mê|khó thở|không thở|tắt thở|ngừng thở|co giật|sốt cao',
    r'\b(?:mai nha|len mai|ngap mai|tren mai|noc nha|ngang co|ngang nguc|sat lo|'
    r'cuon troi|chay xiet|lu quet|kiet suc|cap cuu|khan cap|nguy kich|duoi nuoc|chet duoi|tren cay|'
    r'bi thuong|chay mau|bat tinh|hon me|kho tho|khong tho|ko tho|tat tho|ngung tho|ngat xiu|ngat tho|'
    r'bi sap|da sap|nha sap roi|di vien gap|co giat|sot cao)\b'
    r'|\bbi ngat\b(?!\s+(?:dien|nuoc|mang|song|lien))'
    r'|\b(?:nuoc|ngap)(?:\s+(?:da|dang|sap|len|gan|cao|ca|nuoc|ngap|khoang|chac)){0,4}'
    r'\s+(?:toi|den|ngang|qua|len|ngap)\s+(?:co|nguc|dau|mai|noc|tang 2|tang hai|lau 2|lau hai)\b'
    r'|\b(?:len|leo|treo|ngoi)(?:\s+(?:toi|den|len|tren)){0,2}\s+(?:mai|noc)\b')

CO_LAP = _mau(
    r'cô lập|bao vây|chia cắt|kẹt|hết pin|mất sóng|mất liên lạc|không liên lạc được|'
    r'gọi không được|không gọi được|không ra được',
    r'\b(?:co lap|bao vay|chia cat|bi ket|mac ket|dang ket|ket lai|het pin|mat song|mat lien lac|'
    r'khong lien lac duoc|khong lien lac dc|ko lien lac duoc|ko lien lac dc|goi khong duoc|goi ko duoc|'
    r'goi ko dc|khong goi duoc|khong goi dc|ko goi duoc|ko goi dc|ko ra duoc|ko ra dc|khong ra duoc|'
    r'khong ra dc|ra khong duoc|ra ko duoc|ra ko dc)\b')


def _co(nhom, co_dau, khong_dau):
    """1 nếu mẫu có dấu khớp văn bản có dấu, hoặc mẫu không dấu khớp văn bản đã bỏ dấu."""
    return int(len(nhom[0].findall(co_dau)) + len(nhom[1].findall(khong_dau)) > 0)


def _so_nguoi(khong_dau):
    tong = max([0] + [int(so) for so in MAU_TONG_NGUOI.findall(khong_dau)])
    cong_nhom = sum(int(so) for so in MAU_NHOM_NGUOI.findall(khong_dau))
    return max(tong, cong_nhom)


def _do_sau(khong_dau):
    theo_met = [float(so.replace(',', '.')) for so in MAU_SAU_MET.findall(khong_dau)]
    kieu_1m5 = [int(m) + int(dm) / 10 for m, dm in MAU_SAU_KIEU_1M5.findall(khong_dau)]
    theo_cm = [int(so) / 100 for so in MAU_SAU_CM.findall(khong_dau)]
    khoang = [float(so.replace(',', '.')) for so in MAU_SAU_KHOANG.findall(khong_dau)]
    return theo_met + kieu_1m5 + theo_cm + khoang


def phan_tich(van_ban):
    # Tin dán từ nơi khác có thể lưu chữ có dấu ở dạng tổ hợp (NFD: chữ cái + dấu rời); mẫu có dấu viết ở dạng
    # dựng sẵn (NFC), nên phải chuẩn hoá trước, nếu không "nước tới cổ" sẽ không khớp.
    van_ban = unicodedata.normalize('NFC', van_ban)
    sdt = tim_sdt(van_ban)
    co_dau = MAU_SDT.sub(' ', van_ban).lower()      # xoá số điện thoại để không đếm nhầm
    khong_dau = bo_dau(co_dau)
    tuoi = [int(so) for so in MAU_TUOI.findall(khong_dau)]

    gia = int(_co(NGUOI_GIA, co_dau, khong_dau) + int(max([0] + tuoi) >= 60) > 0)
    tre = int(_co(TRE_NHO, co_dau, khong_dau) + int(min([99] + tuoi) <= 12) > 0)
    bau = _co(BA_BAU, co_dau, khong_dau)
    liet = _co(LIET_BENH, co_dau, khong_dau)
    mot_minh = _co(MOT_MINH, co_dau, khong_dau)
    ngap_sau = int(sum(SAU_NGUY_HIEM <= m <= SAU_TOI_DA for m in _do_sau(khong_dau)) > 0)
    nguy_hiem = int(_co(NGUY_HIEM, co_dau, khong_dau) + ngap_sau > 0)
    nguy_cap = int(nguy_hiem + _co(CO_LAP, co_dau, khong_dau) > 0)
    so_nguoi = _so_nguoi(khong_dau)

    diem = (trong_so.NGUY_CAP * nguy_cap + trong_so.LIET * liet
            + trong_so.MOT_MINH * mot_minh * gia + trong_so.BAU * bau
            + trong_so.TRE * tre + trong_so.GIA * gia
            + trong_so.DONG_NGUOI * int(so_nguoi >= 5))
    return KetQua(sdt, so_nguoi, gia, tre, bau, liet, mot_minh, nguy_cap, diem, nguy_hiem)
