"""Quy tắc chấm đạt/trượt của bộ đo tốc độ (do_toc_do.py), tách riêng để kiểm thử được mà không phải chạy cả bộ đo."""
from statistics import median


def vuot_gioi_han(lan, gioi_han):
    """True khi trung vị các lần đo (mili giây) vượt giới hạn.

    Chấm theo trung vị chứ không theo lần chậm nhất: máy CI dùng chung thỉnh thoảng giật đúng một lần
    (macOS 3.13: trung vị 231 ms, một lần 1.334 ms) và lần giật đó không nói gì về mã. Việc thật sự chậm đi
    thì cả trung vị chậm theo nên vẫn bị bắt. Lần chậm nhất vẫn được in ra để người đọc thấy.
    """
    return median(lan) > gioi_han
