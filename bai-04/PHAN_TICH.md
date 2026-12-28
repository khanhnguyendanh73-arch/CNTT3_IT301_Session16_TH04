# Phân tích và thiết kế: thứ tự lên máy bay Vietjet

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem thứ tự lên máy bay (boarding_order) | Lựa chọn "1" (chuỗi). | In trên bản sao mới (không sửa danh sách check-in): <stt>. <mã vé> | <nhóm> | ghế <ghế> theo đúng thứ tự ưu tiên. Nếu danh sách rỗng: in Không còn khách chờ. | - Bẫy 1 (ba khóa xếp): nhóm trước (Hỗ trợ đặc biệt → SkyBoss → Thường); cùng nhóm thì hàng lớn trước; cùng hàng thì chữ ghế nhỏ trước (31A trước 31F).<br>- Bẫy 5 (không sửa danh sách gốc): chỉ sắp xếp trên bản chép [p[:] for p in passengers]; không dùng sort(), sorted(). |
| 2. Check-in hành khách (check_in, parse_seat, group_rank) | ticket (chuỗi mã vé VJ + 4 chữ số), group (chuỗi tên nhóm), seat (chuỗi <hàng 1-40><chữ A-F>). | Chuẩn hóa ticket in hoa, group đúng tên chuẩn trong GROUPS, seat dạng <số><chữ in hoa>, thêm [ticket, group, seat] vào cuối passengers, trả ticket. In: Đã check-in <MÃ>. | - Bẫy 2 (viết khác kiểu / thừa khoảng trắng): "vj1007", "thường", "25d" được chuẩn hóa thành ["VJ1007", "Thường", "25D"].<br>- Mã vé sai định dạng: Lỗi: Mã vé phải có dạng VJ và 4 chữ số.<br>- Bẫy 3 (mã vé trùng): Lỗi: Hành khách đã check-in: <MÃ>.<br>- Nhóm sai (ví dụ "VIP"): Lỗi: Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường.<br>- Ghế sai (0A, 41A, 12G, A12, 12, rỗng): Lỗi: Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F.<br>- Bẫy 3 (ghế trùng, kể cả gõ chữ thường "31f"): Lỗi: Ghế 31F đã có người.<br>- Mọi lỗi đều không thêm khách vào danh sách. |
| 3. Mời khách lên máy bay (board) | k_text (chuỗi số nguyên k từ 1 đến số khách đang chờ n). | Mời k khách đầu tiên theo boarding_order, xóa đúng k khách đó khỏi passengers, trả list mã vé. In: Mời lên máy bay: <mã 1>, <mã 2>, .... | - Bẫy 4 (k = 0, k > n, âm, chữ, rỗng): Lỗi: Số khách phải từ 1 đến <n>, không xóa ai.<br>- Bẫy 4 (mời hết khách): danh sách passengers trở thành rỗng []; lần xem sau in Không còn khách chờ.<br>- Danh sách đang rỗng: board báo ValueError("Không còn khách chờ"); main.py in Không còn khách chờ và quay về menu. |
| 4. Thoát | Lựa chọn "4" (chuỗi). | In Còn <n> khách chờ. Tạm biệt! và kết thúc vòng lặp menu. | Không có bẫy dữ liệu riêng. |
| Lựa chọn menu sai | Chuỗi bất kỳ khác "1"–"4" (ví dụ "6", "abc", ""). | — | In Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4. rồi quay lại menu chính. |

## 2. Luồng chương trình

### a. Các hàm nghiệp vụ trong len_may_bay.py (không gọi input(), print())

parse_seat(text)
1. Chuẩn hóa cleaned = text.strip().upper().
2. Kiểm tra len(cleaned) >= 2. Tách row_text = cleaned[:-1] và letter = cleaned[-1].
3. Kiểm tra row_text toàn chữ số ASCII (row_text.isascii() and row_text.isdigit()) và letter in "ABCDEF".
4. Ép row = int(row_text) và kiểm tra 1 <= row <= 40.
5. Nếu sai: ném ValueError("Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F").
6. Hợp lệ: trả về (row, letter).

group_rank(name)
1. Chuẩn hóa cleaned = name.strip().lower().
2. Duyệt GROUPS = ["Hỗ trợ đặc biệt", "SkyBoss", "Thường"]: nếu trùng khớp không phân biệt hoa/thường thì trả về chỉ số 0, 1 hoặc 2.
3. Không khớp: ném ValueError("Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường").

check_in(passengers, ticket, group, seat)
1. Chuẩn hóa clean_ticket = ticket.strip().upper(). Kiểm tra dài 6 ký tự, bắt đầu "VJ", 4 ký tự cuối là chữ số ASCII; sai thì ném ValueError("Mã vé phải có dạng VJ và 4 chữ số").
2. Kiểm tra trùng mã vé trong passengers; trùng thì ném ValueError(f"Hành khách đã check-in: {clean_ticket}").
3. Gọi rank = group_rank(group) để kiểm tra và lấy tên chuẩn canonical_group = GROUPS[rank].
4. Gọi row, letter = parse_seat(seat) và tạo ghế chuẩn clean_seat = f"{row}{letter}".
5. Kiểm tra trùng ghế trong passengers; trùng thì ném ValueError(f"Ghế {clean_seat} đã có người").
6. Thêm [clean_ticket, canonical_group, clean_seat] vào cuối passengers và trả clean_ticket.

board(passengers, k_text)
1. Lấy total = len(passengers). Nếu total == 0, ném ValueError("Không còn khách chờ").
2. Ép kiểu k_text.strip() sang int (bắt ValueError); nếu lỗi hoặc không thỏa 1 <= count <= total, ném ValueError(f"Số khách phải từ 1 đến {total}").
3. Gọi ordered = boarding_order(passengers), lấy count mã vé đầu invited_tickets = [p[0] for p in ordered[:count]].
4. Cập nhật tại chỗ passengers[:] = [p for p in passengers if p[0] not in set(invited_tickets)] để giữ nguyên tham chiếu list gốc.
5. Trả về invited_tickets.

### b. Vòng lặp menu trong main.py

text
khởi tạo passengers = make_passengers()
lặp vô hạn:
    show_menu()
    choice = input("Chọn chức năng (1-4): ").strip()

    nếu choice == "1":
        nếu rỗng: in "Không còn khách chờ"
        ngược lại: duyệt enumerate(boarding_order(passengers), 1), in "<stt>. <mã> | <nhóm> | ghế <ghế>"

    ngược lại nếu choice == "2":
        đọc mã vé, nhóm, ghế
        thử check_in(...) -> in "Đã check-in <MÃ>"
        bắt ValueError -> in "Lỗi: <thông báo>"

    ngược lại nếu choice == "3":
        nếu rỗng: in "Không còn khách chờ" và tiếp tục vòng lặp
        đọc k_text
        thử board(...) -> in "Mời lên máy bay: <mã 1>, <mã 2>, ..."
        bắt ValueError -> in "Lỗi: <thông báo>"

    ngược lại nếu choice == "4":
        in "Còn <n> khách chờ. Tạm biệt!"
        thoát vòng lặp

    ngược lại:
        in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4."


## 3. Khóa so sánh ba tiêu chí

Mỗi hành khách có dạng [mã vé, nhóm, ghế]. Để xếp tăng dần bằng một phép so sánh tuple duy nhất, trong khi tiêu chí 2 (hàng ghế) cần xếp giảm dần:

python
def boarding_key(passenger):
    rank = group_rank(passenger[1])
    row, letter = parse_seat(passenger[2])
    return (rank, -row, letter)


Vì sao đổi dấu hàng ghế (-row) giải quyết đúng yêu cầu?
Python so sánh hai tuple từ trái sang phải theo thứ tự tăng dần:
1. rank (tăng dần): 0 (Hỗ trợ đặc biệt) < 1 (SkyBoss) < 2 (Thường) → khách ưu tiên cao đứng trước.
2. -row (tăng dần ⇔ row giảm dần): nếu hai khách cùng nhóm, số hàng lớn hơn sẽ cho số âm nhỏ hơn (ví dụ hàng 31 có -31 < -12 của hàng 12) → khách ngồi hàng cuối máy bay đứng trước.
3. letter (tăng dần): nếu cùng nhóm và cùng hàng, "A" < "B" < ... < "F" → ghế 31A đứng trước ghế 31F.

## 4. Insertion sort: giải thuật, lưu đồ, chạy tay

### a. Giải thuật từng bước (boarding_order(passengers))

- B1: Chép bản sao độc lập result = [p[:] for p in passengers] để không sửa danh sách check-in gốc.
- B2: Lặp i từ 1 đến len(result) - 1:
  - Lưu current = result[i] và khóa current_key = boarding_key(current).
  - Đặt j = i - 1.
  - Khi j >= 0 và current_key < boarding_key(result[j]):
    - Dịch phải: result[j + 1] = result[j].
    - Giảm j -= 1.
  - Chèn result[j + 1] = current.
- B3: Trả về result.

(Với list rỗng hoặc 1 khách, range(1, len(result)) rỗng nên trả về bản sao ngay.)

### b. Lưu đồ

text
[Bắt đầu: passengers]
          |
          v
[result = [p[:] for p in passengers]]
          |
          v
       [i = 1]
          |
          v
  <i < len(result)?> --Không--> [Trả về result]
          |
         Có
          |
          v
[current = result[i]; current_key = boarding_key(current); j = i - 1]
          |
          v
<j >= 0 và current_key < boarding_key(result[j])?> --Không--> [result[j + 1] = current]
          |                                                                |
         Có                                                                v
          |                                                            [i += 1] --> (quay lại <i < len(result)?>)
          v
[result[j + 1] = result[j]; j -= 1] --> (quay lại kiểm tra while)


### c. Chạy tay trên 6 khách mẫu

Khóa ban đầu của từng khách trong make_passengers():
- VJ1001: Thường, 12C → (2, -12, 'C')
- VJ1002: SkyBoss, 2A → (1, -2, 'A')
- VJ1003: Thường, 31F → (2, -31, 'F')
- VJ1004: Hỗ trợ đặc biệt, 18B → (0, -18, 'B')
- VJ1005: Thường, 31A → (2, -31, 'A')
- VJ1006: SkyBoss, 1C → (1, -1, 'C')

| Lượt i | Khách chèn (current_key) | Các khách bị dịch phải | Danh sách result (theo mã vé) sau lượt |
|---|---|---|---|
| Ban đầu | — | — | [VJ1001, VJ1002, VJ1003, VJ1004, VJ1005, VJ1006] |
| i = 1 | VJ1002 (1, -2, 'A') | VJ1001 | [VJ1002, VJ1001, VJ1003, VJ1004, VJ1005, VJ1006] |
| i = 2 | VJ1003 (2, -31, 'F') | VJ1001 | [VJ1002, VJ1003, VJ1001, VJ1004, VJ1005, VJ1006] |
| i = 3 | VJ1004 (0, -18, 'B') | VJ1001, VJ1003, VJ1002 | [VJ1004, VJ1002, VJ1003, VJ1001, VJ1005, VJ1006] |
| i = 4 | VJ1005 (2, -31, 'A') | VJ1001, VJ1003 | [VJ1004, VJ1002, VJ1005, VJ1003, VJ1001, VJ1006] |
| i = 5 | VJ1006 (1, -1, 'C') | VJ1001, VJ1003, VJ1005 | [VJ1004, VJ1002, VJ1006, VJ1005, VJ1003, VJ1001] |

Thứ tự lên máy bay cuối cùng: VJ1004 → VJ1002 → VJ1006 → VJ1005 → VJ1003 → VJ1001. Danh sách check-in gốc vẫn giữ nguyên [VJ1001, VJ1002, VJ1003, VJ1004, VJ1005, VJ1006].
