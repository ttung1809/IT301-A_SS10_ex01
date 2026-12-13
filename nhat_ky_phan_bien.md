# Nhật ký giữ – sửa – loại bỏ (Phần C, Mức AI: AI-2)

Họ tên: ...............................  Mã sinh viên: ...............

Quyết định: **giữ** (đúng ở mọi trường hợp, giữ nguyên), **sửa** (giữ cách làm của AI, thêm hoặc thay vài dòng), **loại bỏ** (bỏ cách làm của AI, viết lại).

## 1. Phản biện từng hàm

| Hàm | Trường hợp em thử | Test hoặc số đo | Kết quả với bản AI | Quyết định | Dòng gây lỗi và cách sửa | Kết quả sau khi sửa |
|---|---|---|---|---|---|---|
| `note` | Ghi hai dòng liên tiếp; ghi vào nhật ký đã đầy `maxlen=3` | `test_em_note_giu_thu_tu_cu_sang_moi`, `test_em_note_khi_nhat_ky_day` | Sai thứ tự: `appendleft` đặt dòng mới ở bên trái. Khi nhật ký đầy, dòng bị loại là `DEN HV2002` (dòng mới nhất trong ba dòng cũ) thay vì dòng cũ nhất. | **Sửa** | Đổi `room.log.appendleft(text)` thành `room.log.append(text)` để ghi ở phía mới (bên phải). | Với `log_size=3`, sau khi ghi thêm `SU_CO HV2001`, nhật ký là `['VAO HV2001', 'DEN HV2002', 'SU_CO HV2001']`; dòng cũ nhất bị loại, thứ tự cũ → mới đúng. |
| `peek_next` | Xem đầu hàng khi hàng chờ rỗng | `test_em_peek_hang_rong_tra_none` | `IndexError: deque index out of range` do truy cập trực tiếp `room.waiting[0]`. | **Sửa** | Kiểm tra hàng rỗng trước khi đọc: `return room.waiting[0] if room.waiting else None`. | Trả `None` khi rỗng; hàng có người vẫn trả mã đầu và không làm đổi hàng. |
| `move_all_to_backup` | Chuyển hàng 3 người hai lần; chuyển hàng lớn với n = 25.000, 50.000, 100.000 | `test_em_move_all_hai_lan_va_giu_du_lieu_khac`; `do_thoi_gian.py` | Kết quả và thứ tự đúng ở dữ liệu nhỏ, nhưng bản AI chép hàng sang `list` rồi gọi `pop(0)`. Mỗi lần lấy đầu list phải dịch toàn bộ phần tử còn lại, nên thời gian tăng gần bậc hai. | **Loại bỏ cách làm cũ**, thay bằng deque | Bỏ đoạn chép sang list và `pop(0)`; lấy trực tiếp từng mã bằng `room.waiting.popleft()` và thêm vào list kết quả. | Đúng thứ tự, hàng chờ rỗng sau lần đầu, lần hai trả `[]`; không đụng `in_room` và `log`; thời gian gần tuyến tính. |
| `waiting_position` | Hàng rỗng; tìm đầu, giữa, cuối hàng; mã không tồn tại | `test_em_waiting_position_dau_giua_cuoi_va_vang` | Đúng: đếm từ 1, trả `None` khi không có, không làm đổi hàng chờ. | **Giữ** | Không cần sửa. | Tất cả trường hợp đều đúng; xấu nhất `O(n)` thời gian, `O(1)` bộ nhớ phụ. |

### Minh chứng thứ tự nhật ký

Với `log_size=3`, ba dòng ban đầu theo thứ tự là `DEN HV2001`, `VAO HV2001`, `DEN HV2002`. Ghi thêm `SU_CO HV2001`.

| Phiên bản | `list(room.log)` | Nhận xét |
|---|---|---|
| AI gốc dùng `appendleft` | `['SU_CO HV2001', 'DEN HV2001', 'VAO HV2001']` | Dòng mới nằm bên trái; mất `DEN HV2002` dù đó là dòng mới nhất trong ba dòng cũ. |
| Sau khi sửa dùng `append` | `['VAO HV2001', 'DEN HV2002', 'SU_CO HV2001']` | Đúng thứ tự cũ → mới; chỉ mất dòng cũ nhất `DEN HV2001`. |

## 2. Bảng số đo `move_all_to_backup`

Đo bằng `timeit`, lấy trung vị của 5 lần đo độc lập, mỗi lần gọi hàm đúng một lần. Phòng được tạo lại trong `setup` nên thời gian sinh dữ liệu không nằm trong phép đo. Mã thí sinh lặp sau 10.000 lượt để vẫn đúng dạng `HV` + 4 chữ số. Cùng một máy: Python 3.14.5, Windows 11.

| n | Bản AI dùng `list.pop(0)` (ms) | Tỉ lệ so với dòng trước | Bản đã sửa dùng `deque.popleft()` (ms) | Tỉ lệ so với dòng trước |
|---:|---:|---:|---:|---:|
| 25.000 | 222,323 | — | 1,055 | — |
| 50.000 | 1.110,186 | 4,99× | 2,330 | 2,21× |
| 100.000 | 5.208,234 | 4,69× | 5,005 | 2,15× |

Khi n tăng gấp 4 (25.000 → 100.000), bản AI tăng khoảng 23,43 lần, còn bản đã sửa tăng khoảng 4,74 lần. Bản AI có xu hướng gần bậc hai; bản sửa gần tuyến tính.

Mỗi lần `pop(0)` phải dịch các phần tử còn lại sang trái. Lấy hết n phần tử tốn `(n - 1) + (n - 2) + ... + 1 + 0 = n(n - 1)/2` thao tác dịch, tức `O(n²)`. Với `deque.popleft()`, mỗi lần lấy đầu hàng là `O(1)`, nên cả lượt chuyển là `O(n)` thời gian; list kết quả cần `O(n)` bộ nhớ.

## 3. Kết quả kiểm thử

Lệnh chạy trong thư mục bài làm:

```bash
python -m pytest -q test_ai_phong_thi.py
```

| Thời điểm | Kết quả |
|---|---|
| Chỉ chạy bốn test đi kèm mã AI | `4 passed` |
| Thêm năm test `test_em_`, chạy trên mã AI gốc | `3 failed, 6 passed` |
| Chạy chín test sau khi sửa | `9 passed` |
| Chạy cả Phần A, B và C | `17 passed` |

**Vì sao bốn test ban đầu đều xanh?** Test `note` chỉ kiểm tra các dòng có mặt và đúng số lượng, không kiểm tra thứ tự cũng như trường hợp nhật ký đầy. Test `peek_next` chỉ thử khi hàng có người. Test `move_all_to_backup` chỉ dùng ba người nên không lộ chi phí `pop(0)`. Vì vậy mã sai vẫn qua được bốn test cơ bản.

## 4. Sử dụng AI

Phần C được phép dùng AI. Em đã gửi đề bài và các tệp `phong_thi.py`, `ai_phong_thi.py`, `test_ai_phong_thi.py`, `do_thoi_gian.py` cho trợ lý AI, kèm yêu cầu: “Rà soát bốn hàm AI theo các trường hợp hàng chờ rỗng, nhật ký đầy, hàng chờ rất dài; đề xuất test pytest và cách sửa, không đổi tên hàm hay lớp `ExamRoom`.”

**Chỗ em không đồng ý với bản AI và bằng chứng:**

- Không đồng ý dùng `appendleft` cho nhật ký, vì quy ước của `ExamRoom` là dòng mới ở bên phải. Hai test `test_em_note_*` cho thấy bản gốc đảo thứ tự và làm mất dòng mới nhất trong nhật ký đầy.
- Không đồng ý truy cập `room.waiting[0]` mà không kiểm tra rỗng, vì làm phát sinh `IndexError` thay vì trả `None` như yêu cầu. `test_em_peek_hang_rong_tra_none` là bằng chứng.
- Không đồng ý dùng `list.pop(0)` để chuyển hàng dài, vì chi phí `O(n²)`. Bảng đo ở mục 2 cho thấy khi n tăng gấp 4, thời gian bản AI tăng khoảng 23 lần, trong khi bản sửa chỉ tăng khoảng 4,7 lần.
- Đồng ý giữ `waiting_position` vì đã kiểm tra cả hàng rỗng, vị trí đầu/giữa/cuối và mã không tồn tại; hàm không làm đổi hàng chờ.
