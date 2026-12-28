"""Thứ tự lên máy bay của Vietjet Air: theo nhóm ưu tiên, rồi hàng ghế từ cuối máy bay lên."""

GROUPS = ["Hỗ trợ đặc biệt", "SkyBoss", "Thường"]


def make_passengers():
    """Có sẵn. Dữ liệu mẫu: list hành khách [mã vé, nhóm, ghế] theo thứ tự check-in."""
    return [["VJ1001", "Thường", "12C"], ["VJ1002", "SkyBoss", "2A"], ["VJ1003", "Thường", "31F"],
            ["VJ1004", "Hỗ trợ đặc biệt", "18B"], ["VJ1005", "Thường", "31A"], ["VJ1006", "SkyBoss", "1C"]]


def parse_seat(text):
    """Ghế dạng <hàng 1-40><chữ A-F>, ví dụ 31F; trả (hàng, chữ); sai thì ValueError."""
    input = text.strip().upper()
    errow_lol = "Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F"
    if len(input) < 2:
        raise ValueError(errow_lol)
    row_text = input[:-1]
    letter = input[-1]
    if not (row_text.isascii() and row_text.isdigit()) or letter not in "ABCDEF":
        raise ValueError(errow_lol)
    row = int(row_text)
    if not (1 <= row <= 40):
        raise ValueError(errow_lol)
    return row, letter


def group_rank(name):
    """Hạng của nhóm (0, 1, 2), không phân biệt hoa thường; sai thì ValueError."""
    input = name.strip().lower()
    for rank, group_name in enumerate(GROUPS):
        if group_name.lower() == input:
            return rank
    raise ValueError("Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường")


def check_in(passengers, ticket, group, seat):
    """Thêm hành khách; trả mã vé đã viết hoa."""
    clean_ticket = ticket.strip().upper()
    if len(clean_ticket) != 6 or not clean_ticket.startswith("VJ") or not (
        clean_ticket[2:].isascii() and clean_ticket[2:].isdigit()
    ):
        raise ValueError("Mã vé phải có dạng VJ và 4 chữ số")

    for i in passengers:
        if i[0].upper() == clean_ticket:
            raise ValueError(f"Hành khách đã check-in: {clean_ticket}")

    rank = group_rank(group)
    group = GROUPS[rank]

    row, letter = parse_seat(seat)
    clean_seat = f"{row}{letter}"
    for i in passengers:
        if i[2].upper() == clean_seat:
            raise ValueError(f"Ghế {clean_seat} đã có người")

    passengers.append([clean_ticket, group, clean_seat])
    return clean_ticket


def boarding_key(passenger):
    """Khóa so sánh 3 tiêu chí: (hạng nhóm tăng dần, -hàng để hàng lớn trước, chữ ghế tăng dần)."""
    rank = group_rank(passenger[1])
    row, letter = parse_seat(passenger[2])
    return rank, -row, letter


def boarding_order(passengers):
    """List MỚI theo thứ tự lên máy bay; Insertion sort, không sửa passengers."""
    result = [person[:] for person in passengers]
    for i in range(1, len(result)):
        current = result[i]
        current_key = boarding_key(current)
        j = i - 1
        while j >= 0 and current_key < boarding_key(result[j]):
            result[j + 1] = result[j]
            j -= 1
        result[j + 1] = current
    return result


def board(passengers, k_text):
    """Mời k khách đầu theo thứ tự lên máy bay (k từ 1 đến số khách đang chờ); xóa họ khỏi danh sách; trả list mã vé."""
    total = len(passengers)
    if total == 0:
        raise ValueError("Không còn khách chờ")
    errow_lol = f"Số khách phải từ 1 đến {total}"
    try:
        count = int(k_text.strip())
    except ValueError:
        raise ValueError(errow_lol)
    if not (1 <= count <= total):
        raise ValueError(errow_lol)

    ordered = boarding_order(passengers)
    ticket_invite = [person[0] for person in ordered[:count]]
    invited_set = set(ticket_invite)
    passengers[:] = [person for person in passengers if person[0] not in invited_set]
    return ticket_invite
