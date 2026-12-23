# Thảo Dược Chữa Bệnh

Ứng dụng web tra cứu bài thuốc thảo dược bằng tiếng Việt, tổng hợp từ bản tóm tắt của 13 cuốn sách về thảo dược, tinh dầu và chăm sóc sức khỏe tự nhiên.

> **Lưu ý:** nội dung chỉ để tham khảo, không thay thế chẩn đoán và điều trị của bác sĩ. Các bản tóm tắt được viết lại bằng lời riêng, kèm ghi chú an toàn của app. App không chứa văn bản gốc của sách; dữ liệu tóm tắt được nén và mã hoá khi nhúng vào app.

## Cách app hoạt động

- Người dùng gõ triệu chứng → app liệt kê các cách chữa **từ dễ đến khó** (Dễ / Vừa / Khó). Mặc định chỉ hiện mức dễ nhất; mức vừa và khó bấm “Hiện thêm” mới thấy.
- Mức độ được tính theo nguyên liệu (dễ kiếm / cần mua / cây hoang dã khó kiếm ở VN) và cách làm (làm nhanh / cần pha chế, đun nấu / ngâm nhiều tuần, cầu kỳ). Cây có độc tính luôn xếp mức Khó và có nhãn cảnh báo.
- Bấm vào một cách để xem đầy đủ cách làm, liều dùng, lưu ý và nguồn; có nút “Xem toàn bộ mục trong sách” và nút “Sao chép cách làm”. Người dùng được bôi đen, sao chép và in thoải mái.

### Tab “Tìm hiểu về tinh dầu”

- Lưới các ô vuông, mỗi ô một loại tinh dầu (125 loại), hiện **ảnh cây**, **tên tiếng Việt và tên tiếng Anh**. Bấm vào ô để xem ảnh lớn, tên khoa học, **cách dùng đơn giản**, **công dụng**, **lưu ý an toàn** và các **công thức phối** trích từ bài thuốc trong thư viện.
- **Cách dùng đơn giản** ghi liều cụ thể cho 7 cách hay dùng nhất (xông hơi bao nhiêu giọt với bao nhiêu nước, hít khăn giấy, khuếch tán, xoa bóp, tắm, ngâm chân, xịt phòng), kèm cảnh báo riêng cho từng loại (chỉ hiện khi loại đó có): số giọt tối đa trên da, nhạy nắng, thai kỳ, cho con bú, trẻ nhỏ.
- **Lưu ý chung** ở cuối tab, ghi một lần cho mọi loại: không uống tinh dầu nguyên chất, không nhỏ dưới lưỡi, không bôi nguyên chất. Chỉ uống sản phẩm có nhãn ghi rõ dùng được đường uống, đúng liều trên nhãn — hiện app ghi nhận một loại là **Oreganol P73** (tinh dầu oregano đã pha trong dầu ô liu); ô Oregano có hộp riêng ghi liều theo nhãn và các thận trọng đường uống theo Tisserand. Cuốn của Dr. Axe trong thư viện có ghi uống 1–2 giọt vài loại; app giữ nguyên lời sách, có ghi chú của app.
- Ảnh cây lấy từ Wikimedia Commons theo tên khoa học (113/116 loài), nối thẳng tới nguồn nên file app không nặng thêm; không có mạng thì ô vuông tự quay về biểu tượng giọt.
- Công dụng và lưu ý lấy từ bảng tra nhanh của Worwood (chương 20); mức tối đa khi bôi lên da, nguy cơ và chống chỉ định lấy từ *Essential Oil Safety* (Tisserand & Young, chương 13), ghép theo tên tiếng Anh hoặc tiếng Việt.
- Ô có dấu ▲ là loại có lưu ý an toàn cần đọc trước khi dùng.
- **Ô tìm kiếm hiểu câu đời thường**: “chống trầm cảm”, “phòng cảm cúm”, “lọc không khí, làm thoáng mát phòng ngủ”, “tăng sức đề kháng”, “tăng cường tập trung”, “hắt xì, ngứa mũi”… App bỏ từ thừa, nhận nhu cầu (từ điển `oil_search.json` + từ điển triệu chứng), so với công dụng và với nhãn các công thức trong sách có dùng loại đó, rồi xếp loại hợp nhất lên đầu; phần ít liên quan nằm sau nút “Xem thêm”. Vẫn gõ được tên Việt, Anh, khoa học (“oải hương”, “lemon”, “Origanum”, “oreganol”).
- Cuối trang có bảng **các cách dùng tinh dầu và liều pha** dùng chung cho mọi loại (28 cách, từ Worwood chương 1).

## Chạy app

- **Trên mạng:** https://sjnbad.github.io/thao-duoc-app/ (GitHub Pages, tự cập nhật mỗi lần đẩy lên nhánh `main`). Trang đầu cho chọn ngôn ngữ.
- **Cách nhanh nhất:** mở `app/index.html` (tiếng Việt) `app/nl/index.html` (tiếng Hà Lan) hoặc `app/en/index.html` (tiếng Anh) bằng trình duyệt (máy tính hoặc điện thoại). File này đã gộp sẵn toàn bộ dữ liệu, chạy được không cần mạng, không cần máy chủ.

## Nhiều ngôn ngữ

- `index.html` ở gốc kho là **trang chọn ngôn ngữ**; nó nhớ lựa chọn của người dùng (localStorage) và lần sau vào thẳng app đúng ngôn ngữ.
- **Tiếng Việt** (`app/index.html`) là bản gốc. **Tiếng Hà Lan** (`app/nl/index.html`) đã dịch xong toàn bộ 13 cuốn (92 file tóm tắt, 687 mục, 125 loại tinh dầu, cả 3 tab). **Tiếng Anh** (`app/en/index.html`, chính tả Mỹ) cũng đã xong đủ 13 cuốn; ô tìm triệu chứng của bản này hiểu cách nói của người bệnh (“my head is killing me”), tự sửa lỗi gõ (“migrane”) và đưa đúng bệnh vừa gõ lên đầu (“Exactly what you typed”) — cấu hình ở `i18n/en/data/lang.json` (`smart`, `spec`, `typo`). Thống nhất chính tả Mỹ: `python3 tools/en_us.py`.
- Bản dịch nằm ở `i18n/<mã ngôn ngữ>/`:
  - `summaries/<sách>/*.md` — bản dịch từng file tóm tắt, **thẳng hàng từng dòng** với bản tiếng Việt (cùng số dòng, cùng kiểu dòng, cùng số liệu).
  - `data/*.json` — giao diện (`ui.json`, `lang.json`), tên sách (`books.json`), từ điển triệu chứng (`lexicon.json`), tóm tắt nhanh (`quick.json`), hướng dẫn và cờ đỏ (`guide.json`), tinh dầu (`oils.json`), từ điển nhu cầu cho ô tìm tinh dầu (`oil_search.json`).
  - `GLOSSARY.md` — quy ước dịch: tên cây và tinh dầu, số 112 thay cho 115, ghi chú app sửa cho người Hà Lan, xưng hô "u".
- Kiểm tra bản dịch: `python3 tools/check_i18n.py nl [mã sách]` — so từng dòng với bản tiếng Việt (kiểu dòng, số trang `tr.` ↔ `p.`, các con số, các nhãn `Ghi chú của app` ↔ `Opmerking van de app`, dấu tiếng Việt còn sót).
- Dựng cả ba bản: `python3 tools/build_app.py vi nl en`. Cuốn nào chưa dịch thì bản dịch tự dùng tiếng Việt cho cuốn đó và báo ra màn hình.

## Cấu trúc

| Thư mục | Nội dung |
|---|---|
| `index.html` (gốc kho) | Trang chọn ngôn ngữ |
| `app/` | `index.html` (bản tiếng Việt đã dựng), `nl/index.html` (bản tiếng Hà Lan), `en/index.html` (bản tiếng Anh) và `app.tpl.html` (mẫu giao diện, chưa có dữ liệu) |
| `summaries/<sách>/*.md` | Bản tóm tắt tiếng Việt từng cuốn, định dạng Markdown |
| `i18n/<ngôn ngữ>/` | Bản dịch: `summaries/` thẳng hàng từng dòng, `data/*.json` cho giao diện và dữ liệu, `GLOSSARY.md` quy ước dịch |
| `tools/build_app.py` | Dựng `app/index.html` (và `app/<ngôn ngữ>/index.html`) từ `summaries/`, `i18n/` và `tools/app_data/` |
| `tools/check_i18n.py` | Kiểm tra bản dịch có thẳng hàng với bản tiếng Việt không |
| `tools/app_data/` | Từ điển triệu chứng; bảng “tóm tắt nhanh” kèm mức độ khó và cảnh báo; `oil_names.json` tên song ngữ, `oil_latin.json` tên khoa học, `oil_images.json` ảnh cây, `oil_notes.json` ghi chú riêng từng loại (ngoại lệ đường uống, từ khóa tìm), `oil_search.json` từ điển nhu cầu cho ô tìm tinh dầu |
| `tools/` (còn lại) | Script cũ: dựng PDF tóm tắt (`mkpdf.py`), chụp màn hình kiểm thử (`shot*.py`) |

### Định dạng file tóm tắt

- `# Tiêu đề` — một chương.
- `## Tên mục — tr. N–M` — một mục; `tr.` là số trang trong sách gốc.
- Bên dưới là các gạch đầu dòng. Ghi chú an toàn viết dạng `*[Ghi chú của app: …]*`; gợi ý ngoài sách viết dạng `*Gợi ý thực hành (không có trong sách):*`.

## Các sách đã tóm tắt

| Mã thư mục | Sách |
|---|---|
| `herbal` | The Lost Book of Herbal Remedies |
| `axe` | Ancient Remedies for Modern Life — Dr. Josh Axe |
| `worwood` | The Complete Book of Essential Oils and Aromatherapy — Valerie Ann Worwood |
| `tisserand` | Essential Oil Safety — Robert Tisserand & Rodney Young |
| `cayenne` | Curing With Cayenne — Sam Biser & Richard Schulze |
| `aip` | The Autoimmune Protocol |
| `eden` | The Lost Garden of Eden |
| `survival` | Survival Herbal Remedies |
| `lb_prev`, `lb_remedies`, `lb_youth`, `lb_superfoods` | Các cuốn Lost Book nhỏ (`lb_healthy` trùng nội dung với `lb_prev` nên đã gộp) |
| `viemxoang` | Bài báo "Tự chữa bệnh viêm xoang không cần thuốc" |

## Dựng lại

```bash
pip install markdown
python3 tools/build_app.py      # đọc summaries/ + tools/app_data/ → app/index.html
```

`mkpdf.py` dùng đường dẫn cố định của môi trường làm việc ban đầu và cần thêm thư viện tạo PDF (xem phần `import` đầu file).
