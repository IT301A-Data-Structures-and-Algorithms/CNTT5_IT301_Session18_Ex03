"""Lịch suất chiếu trong ngày của CGV: xem theo nhiều tiêu chí bằng sorted và khóa tuple, đặt vé."""


def make_shows():
    """Có sẵn. Dữ liệu mẫu: list các suất [mã, phim, giờ, phòng, ghế trống] theo thứ tự lên lịch."""
    return [["S01", "Lật Mặt 8", "19:30", 3, 42], ["S02", "Doraemon", "09:15", 1, 120],
            ["S03", "Lật Mặt 8", "09:15", 2, 42], ["S04", "Mai", "21:50", 1, 0],
            ["S05", "Doraemon", "14:00", 2, 80], ["S06", "Mai", "19:30", 1, 42]]


def key_by_time(show):
    """Khóa tiêu chí 1: (giờ, phòng), cả hai tăng dần."""
    return (show[2], show[3])


def key_by_seats(show):
    """Khóa tiêu chí 2: (-ghế trống, giờ, phòng); chỉ đổi dấu số ghế nên chỉ số ghế giảm dần."""
    return (-show[4], show[2], show[3])


def key_by_film(show):
    """Khóa tiêu chí 3: (tên phim, giờ), cả hai tăng dần."""
    return (show[1], show[2])


# Mỗi tiêu chí ứng với một hàm tạo khóa tuple
SORT_KEYS = {"1": key_by_time, "2": key_by_seats, "3": key_by_film}


def check_criterion(text):
    """Tiêu chí "1" (giờ), "2" (ghế trống), "3" (phim); trả chuỗi đã bỏ khoảng trắng; sai thì ValueError."""
    criterion = text.strip()
    if criterion not in SORT_KEYS:
        raise ValueError("Tiêu chí phải là 1, 2 hoặc 3")
    return criterion


def sort_shows(shows, criterion):
    """List MỚI các suất xếp theo tiêu chí (một lần sorted với khóa tuple, không dùng reverse; không sửa shows).

    "1": giờ tăng, cùng giờ thì phòng tăng.
    "2": ghế trống giảm, cùng ghế thì giờ tăng, rồi phòng tăng.
    "3": tên phim A-Z, cùng phim thì giờ tăng.
    """
    # sorted trả list mới nên lịch gốc giữ nguyên thứ tự lên lịch
    return sorted(shows, key=SORT_KEYS[check_criterion(criterion)])


def find_show(shows, code):
    """Suất có mã code (không phân biệt hoa thường); không có thì ValueError."""
    wanted_code = code.strip().upper()
    for show in shows:
        if show[0].upper() == wanted_code:
            return show
    raise ValueError(f"Không có suất {wanted_code}")


def book(shows, code, seats_text):
    """Đặt vé: trừ số ghế trống của suất; trả (mã, ghế còn lại)."""
    show = find_show(shows, code)
    seats_left = show[4]
    # Kiểm tra hết vé trước, vì khi còn 0 ghế thì không có số vé nào hợp lệ
    if seats_left == 0:
        raise ValueError(f"Suất {show[0]} đã hết vé")
    quantity_text = seats_text.strip()
    # isdecimal loại chuỗi rỗng, "-1", "2.5" và chữ trước khi gọi int
    if not quantity_text.isdecimal() or not 1 <= int(quantity_text) <= seats_left:
        raise ValueError(f"Số vé phải từ 1 đến {seats_left}")
    # Chỉ trừ ghế khi mọi kiểm tra đã qua
    show[4] -= int(quantity_text)
    return show[0], show[4]


def still_open(shows):
    """List MỚI các suất còn ghế trống, xếp như tiêu chí "1"."""
    open_shows = [show for show in shows if show[4] > 0]
    return sort_shows(open_shows, "1")
