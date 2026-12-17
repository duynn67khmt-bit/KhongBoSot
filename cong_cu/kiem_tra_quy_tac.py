"""Quét mã Python, liệt kê những chỗ vi phạm quy tắc của dự án.

Quy tắc: không if/elif/else (kể cả biểu thức if-else, if trong biểu thức lặp, match/case,
else sau vòng lặp/try), không dict/set (bảng băm, kể cả gọi qua thuộc tính như builtins.dict,
x.fromkeys, str.maketrans), không băm (hash, hashlib), không JSON, không gọi mạng/API,
không thư viện LLM, không chạy/nạp mã động (eval, exec, __import__, importlib) vì lách được mọi quy tắc trên.

Công cụ đọc cây cú pháp (ast) chứ không chạy mã, nên quét được cả chính nó.
Phạm vi: mã do dự án viết. Bên trong Python và SQLite vẫn dùng bảng băm, ngoài tầm quy tắc này.
"""
import ast
from itertools import compress
from pathlib import Path

LOAI_NUT = ('If', 'IfExp', 'Match', 'Dict', 'Set', 'DictComp', 'SetComp')
THONG_BAO_NUT = ('dùng if/elif/else', 'dùng biểu thức ... if ... else ...', 'dùng match/case',
                 'dùng dict (bảng băm)', 'dùng set (bảng băm)',
                 'dùng dict comprehension (bảng băm)', 'dùng set comprehension (bảng băm)')
HAM_CAM = ('dict', 'set', 'frozenset', 'hash')
HAM_DONG = ('__import__', 'eval', 'exec', 'vars', 'globals', 'locals')
# Gọi qua thuộc tính: luôn cấm các tên dưới đây; còn dict/set/eval... chỉ cấm khi gọi qua builtins
# (builtins.dict). Không cấm mọi .set()/.dict(): biến của tkinter có .set(), mock.patch.dict chỉ tạm đổi biến môi trường.
THUOC_TINH_CAM = ('fromkeys', 'maketrans', 'import_module', '__import__')
MODULE_CAM = ('json', 'collections', 'requests', 'urllib', 'urllib3', 'http', 'httpx', 'aiohttp', 'socket',
              'socketserver', 'ssl', 'ftplib', 'smtplib', 'poplib', 'imaplib', 'xmlrpc', 'webbrowser',
              'hashlib', 'hmac', 'importlib', 'openai', 'anthropic')
CO_ELSE_RIENG = ('For', 'AsyncFor', 'While', 'Try', 'TryStar')


def _bi_cam(ten_module):
    return any(ten_module == cam or ten_module.startswith(cam + '.') for cam in MODULE_CAM)


def _dong(nut):
    """Số dòng của nút. Nút 'comprehension' không có lineno: lấy dòng của điều kiện if đầu tiên."""
    return getattr(nut, 'lineno', 0) or ([dk.lineno for dk in getattr(nut, 'ifs', ())] + [0])[0]


def _vi_pham(nut):
    """Danh sách (dòng, thông báo) cho một nút của cây cú pháp."""
    ten = type(nut).__name__
    thong_bao = list(compress(THONG_BAO_NUT, [ten == loai for loai in LOAI_NUT]))
    thong_bao += list(compress(('dùng if trong biểu thức lặp',),
                               (ten == 'comprehension' and len(nut.ifs) > 0,)))
    thong_bao += list(compress(('dùng else sau vòng lặp/try',),
                               (ten in CO_ELSE_RIENG and len(nut.orelse) > 0,)))
    ham = getattr(getattr(nut, 'func', None), 'id', '')
    thong_bao += list(compress(('gọi %s() (bảng băm)' % ham,), (ten == 'Call' and ham in HAM_CAM,)))
    thong_bao += list(compress(('gọi %s() (chạy/nạp mã động)' % ham,), (ten == 'Call' and ham in HAM_DONG,)))
    thuoc_tinh = getattr(getattr(nut, 'func', None), 'attr', '')
    qua_builtins = getattr(getattr(getattr(nut, 'func', None), 'value', None), 'id', '') == 'builtins'
    thong_bao += list(compress(('gọi .%s() (bảng băm / nạp mô-đun động)' % thuoc_tinh,),
                               (ten == 'Call' and (thuoc_tinh in THUOC_TINH_CAM
                                                   or (qua_builtins and thuoc_tinh in HAM_CAM + HAM_DONG)),)))
    cac_module = ([getattr(b, 'name', '') for b in getattr(nut, 'names', ())] * (ten == 'Import')
                  + [getattr(nut, 'module', '') or ''] * (ten == 'ImportFrom'))
    thong_bao += ['import ' + m for m in compress(cac_module, [_bi_cam(m) for m in cac_module])]
    return [(_dong(nut), tb) for tb in thong_bao]


def quet_ma(ma_nguon, ten_tep):
    """[(tên tệp, dòng, thông báo)] sắp theo dòng."""
    cay = ast.parse(ma_nguon, filename=ten_tep)
    ket_qua = [(ten_tep, dong, tb) for nut in ast.walk(cay) for dong, tb in _vi_pham(nut)]
    return sorted(ket_qua, key=lambda vp: (vp[0], vp[1]))


def quet_thu_muc(goc):
    goc = Path(goc)
    return [vp for tep in sorted(goc.rglob('*.py'))
            for vp in quet_ma(tep.read_text(encoding='utf-8'), tep.relative_to(goc).as_posix())]


def chay(goc):
    """In từng vi phạm và tổng số. Trả về số vi phạm."""
    vi_pham = quet_thu_muc(goc)
    for ten_tep, dong, tb in vi_pham:
        print('%s:%d  %s' % (ten_tep, dong, tb))
    print('Đã quét %d tệp Python. Số vi phạm: %d' % (len(list(Path(goc).rglob('*.py'))), len(vi_pham)))
    return len(vi_pham)
