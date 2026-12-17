"""So đầu ra của kịch bản cố định (kiem_thu/kich_ban.py) với bản mẫu đã duyệt trong kiem_thu/dau_ra_mau/.

Chạy:  python -m kiem_thu.so_dau_ra          in KHỚP/KHÁC từng tệp; tệp khác thì in các dòng khác nhau.
                                            Mã thoát 1 nếu có tệp khác.
       python -m kiem_thu.so_dau_ra --ghi    duyệt bản mới: ghi đầu ra hiện tại làm bản mẫu.
                                            Chỉ dùng khi cố ý đổi cách phần mềm chạy, và đọc lại từng tệp.
"""
import difflib
import sys

from kiem_thu.kich_ban import MAU, tao_dau_ra
from loi.nhap_ds import giai_ma

# In tiếng Việt được cả khi đầu ra bị chuyển vào tệp (Windows dùng cp1252). IDLE không có reconfigure thì bỏ qua.
getattr(sys.stdout, 'reconfigure', lambda **_: None)(encoding='utf-8')


def _doc(tep):
    return (lambda: b'', tep.read_bytes)[int(tep.exists())]()


def so_sanh(dau_ra):
    khac = []
    for ten, moi in dau_ra:
        cu = _doc(MAU / ten)
        giong = int(moi == cu)
        print('  %s  %s' % (('KHÁC', 'KHỚP')[giong], ten))
        chenh = list(difflib.unified_diff(giai_ma(cu).splitlines(), giai_ma(moi).splitlines(),
                                          'bản mẫu/' + ten, 'đầu ra mới/' + ten, lineterm='', n=1))
        print('\n'.join('      ' + d for d in chenh[:40]) * (1 - giong))
        khac.append(1 - giong)
    print('%d/%d tệp khớp bản mẫu.' % (len(khac) - sum(khac), len(khac)))
    return int(any(khac))


def ghi(dau_ra):
    MAU.mkdir(exist_ok=True)
    for ten, moi in dau_ra:
        (MAU / ten).write_bytes(moi)
        print('  đã ghi  %s' % ten)
    print('Đã ghi %d tệp mẫu. Đọc lại từng tệp trước khi nộp.' % len(dau_ra))
    return 0


print('Kiểm tra đầu ra – kịch bản cố định, so với kiem_thu/dau_ra_mau/')
sys.exit((so_sanh, ghi)[int('--ghi' in sys.argv[1:])](tao_dau_ra()))
