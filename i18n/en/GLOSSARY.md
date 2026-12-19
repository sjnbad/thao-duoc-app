# Bản tiếng Anh — quy ước dịch

Bản tiếng Anh dành cho người dùng **Mỹ**. Sách gốc vốn bằng tiếng Anh, nhưng bản tóm tắt này
**viết lại bằng lời của mình** (như bản tiếng Việt), không chép nguyên văn sách.

## Giọng văn
- Xưng hô **"you"**, giọng bình dân, câu ngắn, như nói với người bệnh đang mệt.
- Giữ nguyên tên sách, tên khoa học (in nghiêng khi bản Việt in nghiêng), tên riêng Việt (tác giả, tên sách Việt).
- Nhãn bắt buộc: `*[App note: …]*` ↔ `*[Ghi chú của app: …]*`; `*Practical tip (not from the book):*` ↔ `*Gợi ý thực hành (không có trong sách):*`.
- Số trang: `— p. 12` ↔ `— tr. 12`.

## Số và đơn vị (trình kiểm tra bắt buộc)
`tools/check_i18n.py en` so **bội số các con số** của từng dòng. Vì vậy:
- **Liều lượng luôn viết bằng chữ số**, đúng như bản Việt: "3–5 drops", "1 teaspoon", "2 times a day".
- **Phân số viết bằng số:** `1/2`, `1/4`, `3/4` (không viết "a half", "a quarter").
- `once a day` = 1, `twice a day` = 2, `three times a day` = 3 → trình kiểm tra tự đổi ra số, nên dùng thoải mái.
  Nhưng **tránh** dùng "once"/"twice"/"at once" theo nghĩa không phải con số ("at once" → dùng "straight away";
  "twice as often" → "at double the rate"); "Once they are soft" thì không sao.
- **Đổi đơn vị sang hệ Mỹ:** viết hệ mét trước (giữ nguyên số của bản Việt) rồi hệ Mỹ trong ngoặc —
  `0.6 cm (1/4 inch)`, `240 ml (1 cup)`, `28 g (1 oz)`, `80°C (175°F)`, `3 m (10 ft)`.
  Số thêm vào trong ngoặc được trình kiểm tra bỏ qua nếu đi liền đơn vị Mỹ.
- Tên tháng viết hoa (January…) — trình kiểm tra so chữ hoa để "may" (có thể) không bị hiểu là tháng 5.

## Thay cho người Mỹ
| Bản Việt | Bản tiếng Anh |
|---|---|
| gọi 115 | call 911 |
| đường dây tâm lý | 988 Suicide & Crisis Lifeline |
| lịch tiêm chủng Việt Nam | the CDC immunization schedule |
| "khó kiếm ở Việt Nam" (mức độ khó) | "hard to find" (bỏ "ở VN") |

## Chính tả
Chính tả **Mỹ**: diarrhea, fiber, color/colour → *color*, liquorice → *licorice*, aluminium → *aluminum*.
(Trong các file đã dịch còn vài chỗ viết kiểu Anh — thống nhất dần về kiểu Mỹ.)

## Từ điển tìm kiếm (quan trọng nhất)
- `data/lexicon.json`: 52 mã triệu chứng, **961 cách gõ** — viết theo lời người bệnh thật sự gõ
  ("my throat hurts", "cant sleep", "backed up", "the runs", "bug bite", "brain fog"), kèm cả số nhiều
  và dạng chia động từ, vì máy so **từng chữ một**, không cắt đuôi.
- `data/oil_search.json`: 15 nhóm nhu cầu của tab tinh dầu, **443 cụm q**; `m` là từ phải có trong công dụng
  (`o.u`) hoặc nhãn công thức (`o.tg`) — khi sửa bản dịch tóm tắt phải xem lại `m` còn khớp không.
- `data/lang.json`: `stop` = chữ đệm ("I have a bad…"), `hv` = tên gọi khác của cây (acv → apple cider vinegar).
