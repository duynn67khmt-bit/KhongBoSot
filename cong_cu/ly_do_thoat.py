"""Mô tả vì sao một tiến trình con kết thúc lỗi, để nhật ký CI cho biết nó chết vì gì.

Trên Linux và macOS, tiến trình bị tín hiệu giết (SIGSEGV, SIGABRT...) có mã trả về ÂM: -11 là SIGSEGV.
Khi đó chỉ ghi "mã thoát 1" thì không biết đó là lỗi của bài kiểm thử hay tiến trình bị sập hẳn.
"""
import signal


def ten_tin_hieu(so):
    try:
        return signal.Signals(so).name
    except ValueError:
        return 'tín hiệu %d' % so


def ly_do(ma):
    """Chuỗi mô tả cho mã trả về khác 0: mã thoát thường, hoặc tên tín hiệu đã giết tiến trình (mã âm)."""
    return ('mã thoát %d' % ma, 'bị %s giết (mã %d)' % (ten_tin_hieu(abs(ma)), ma))[int(ma < 0)]
