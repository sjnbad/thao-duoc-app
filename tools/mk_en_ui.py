#!/usr/bin/env python3
"""Điền bản dịch tiếng Anh vào i18n/en/data/ui.json (giữ nguyên thẻ HTML và khoảng trắng)."""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

TR = {
    "Thảo Dược Chữa Bệnh": "Healing Herbs",
    "Thảo Dược": "Herbs",
    "🌐 Tiếng Việt": "🌐 English",
    "Cách chữa bằng dược thảo, tóm tắt từ": "Herbal remedies, summarised from the",
    "sách trong thư viện “Books of Healing”.": "books in the “Books of Healing” shelf.",
    "Tìm theo triệu chứng": "Search by symptom",
    "Tìm hiểu về tinh dầu": "Essential oils",
    "Thư viện tiếng Việt": "Library",
    "Bạn đang có triệu chứng gì?": "What is going on with you?",
    "Tìm cách chữa": "Find remedies",
    "Xoá": "Clear",
    "Bấm vào một loại tinh dầu để xem công dụng và cách dùng":
        "Tap an oil to see what it is for and how to use it",
    "Các cách dùng tinh dầu và liều pha": "Ways to use essential oils, and how much",
    "Bảng chung cho mọi loại tinh dầu (theo Worwood, chương 1).":
        "The general table for every oil (Worwood, chapter 1).",
    "Lưu ý chung cho mọi loại tinh dầu:": "Applies to every essential oil:",
    "không uống tinh dầu nguyên chất, không nhỏ dưới lưỡi, không bôi nguyên chất lên da. Tinh dầu đậm đặc gấp hàng chục lần cây tươi; uống thẳng có thể làm bỏng niêm mạc, một số loại hại gan, thận.":
        "do not swallow neat essential oil, do not put it under your tongue, and do not put it on your skin undiluted. Essential oils are tens of times stronger than the fresh plant; swallowed neat they can burn the lining of the mouth and gut, and some damage the liver and kidneys.",
    "Chỉ uống sản phẩm": "Only ever swallow a product that is",
    "có nhãn ghi rõ dùng được đường uống": "labelled for internal use",
    ", đúng liều trên nhãn — hiện app ghi nhận một loại:":
        ", at the dose on the label — this app knows of one:",
    "(xem ở ô Oregano)": "(see the Oregano box)",
    ". Cuốn của Dr. Axe trong thư viện có ghi uống 1–2 giọt vài loại, nhưng sách an toàn tinh dầu (Tisserand) chỉ để việc uống cho người có chuyên môn hướng dẫn.":
        ". Dr. Axe's book in the library does say to take 1–2 drops of a few oils by mouth, but the safety reference (Tisserand) leaves swallowing to people with professional guidance.",
    "Tìm trong bản tóm tắt tiếng Việt": "Search the summaries",
    "Tất cả sách": "All books",
    "Đang tải thư viện…": "Loading the library…",
    "Các sách đã tóm tắt": "Books summarised here",
    "Nội dung là bản tóm tắt viết lại bằng tiếng Việt, kèm ghi chú an toàn của app; không thay thế chẩn đoán của thầy thuốc. Thảo dược và tinh dầu cũng có tác dụng phụ — đọc kỹ phần lưu ý, thận trọng với phụ nữ mang thai, trẻ nhỏ và người đang có bệnh mãn tính. Tinh dầu luôn pha loãng trước khi bôi và không uống.":
        "Everything here is a summary written in our own words, with safety notes added by the app; it is no substitute for a doctor's diagnosis. Herbs and essential oils have side effects too — read the cautions, and take extra care with pregnancy, young children and anyone with a long-term illness. Always dilute essential oils before putting them on the skin, and never swallow them.",
    "Đổi ngôn ngữ": "Change language",
    "Ví dụ: ho, sốt, chảy mũi, nghẹt mũi…": "For example: cough, fever, runny nose, stuffy nose…",
    "Gõ tên hoặc nhu cầu: mất ngủ, cảm cúm, lọc không khí…":
        "Type a name or what you need: can't sleep, flu, purify the air…",
    "Tên cây hoặc bệnh: gừng, cơm cháy, ho, mất ngủ…":
        "A plant or a complaint: ginger, elderberry, cough, insomnia…",
    "Dễ": "Easy",
    "Vừa": "Medium",
    "Khó": "Harder",
    "Cách dễ làm": "The easy ones",
    "Cách mức vừa": "Medium ones",
    "Cách khó hơn": "The harder ones",
    "Nguyên liệu dễ kiếm, làm nhanh tại nhà.": "Easy to get hold of, quick to make at home.",
    "Cần mua thêm thảo dược, tinh dầu hoặc cần đun nấu, pha chế.":
        "You need to buy herbs or oils, or do some cooking or mixing.",
    "Cây khó kiếm ở Việt Nam, cách làm cầu kỳ hoặc cần thận trọng cao.":
        "Hard-to-find plants, fiddly preparation, or extra caution needed.",
    "Nguyên liệu dễ kiếm": "Easy to get hold of",
    "Cần mua thêm": "Something to buy",
    "Cây hoang dã, khó kiếm ở VN": "Wild plant, hard to find",
    "Làm nhanh": "Quick to make",
    "Cần pha chế, đun nấu": "Mixing or cooking needed",
    "Pha chế lâu, cầu kỳ": "Long, fiddly preparation",
    "Dễ kiếm, làm nhanh": "Easy to find, quick to make",
    "Cần mua thêm hoặc pha chế": "Something to buy, or mixing needed",
    "Khó kiếm hoặc cầu kỳ": "Hard to find or fiddly",
    "Tóm tắt nhanh từ nhiều sách": "Quick summary across the books",
    ", tr. ": ", p. ",
    "⚠️ Có độc tính, cần thận trọng": "⚠️ Toxic — handle with care",
    "Ho": "Cough",
    "Sốt": "Fever",
    "Chảy mũi": "Runny nose",
    "Nghẹt mũi": "Stuffy nose",
    "Đau họng": "Sore throat",
    "Cảm cúm": "Cold / flu",
    "Viêm xoang": "Sinus infection",
    "Đau đầu": "Headache",
    "Mất ngủ": "Can't sleep",
    "Đau bụng": "Stomach ache",
    "Tiêu chảy": "Diarrhea",
    "Táo bón": "Constipation",
    "Ợ chua": "Heartburn",
    "Buồn nôn": "Nausea",
    "Căng thẳng": "Stress",
    "Đau khớp": "Joint pain",
    "Bỏng": "Burns",
    "Vết thương": "Wounds",
    "Ngứa": "Itching",
    "Dị ứng": "Allergies",
    "Gần đây: ": "Recent: ",
    "<div class=\"empty\">Chưa nhận ra triệu chứng.<br>Thử gõ “ho”, “sốt”, “đau họng”, hoặc tên cây như “gừng”.</div>":
        "<div class=\"empty\">That one did not register.<br>Try “cough”, “fever”, “sore throat”, or a plant such as “ginger”.</div>",
    "<div class=\"alert\"><b>Cần đi khám ngay nếu có:</b><ul>":
        "<div class=\"alert\"><b>See a doctor straight away (or call 911) if:</b><ul>",
    "<div class=\"wbox\"><b>⚠️ Lưu ý</b>": "<div class=\"wbox\"><b>⚠️ Caution</b>",
    "<div class=\"src\">Nguồn: ": "<div class=\"src\">Source: ",
    "<div class=\"full\"><b>Toàn bộ mục trong sách:</b>": "<div class=\"full\"><b>The whole entry from the book:</b>",
    "<button class=\"fullbtn\">Xem toàn bộ mục “": "<button class=\"fullbtn\">Show the whole entry for “",
    "” trong sách</button>": "”</button>",
    "<button class=\"copy\">📋 Sao chép cách làm</button></div>":
        "<button class=\"copy\">📋 Copy the method</button></div>",
    "<div class=\"empty\">Chưa có bài thuốc nào cho “": "<div class=\"empty\">No remedies yet for “",
    "” trong các bản tóm tắt.</div>": "” in these summaries.</div>",
    "<h2>Cách chữa: ": "<h2>Remedies for: ",
    "</h2><p class=\"sub\">Sắp xếp từ dễ đến khó. Bấm vào một cách để xem chi tiết cách làm; có nút sao chép để lưu lại hoặc gửi cho người thân.</p>":
        "</h2><p class=\"sub\">Easiest first. Tap one to see the full method; there is a copy button so you can keep it or send it to someone.</p>",
    "\">+ Hiện thêm ": "\">+ Show ",
    " cách mức ": " more at the ",
    "\">Xem thêm ": "\">Show ",
    " cách ": " more ",
    "\">Ẩn mức ": "\">Hide the ",
    r"\n\nLưu ý:\n": r"\n\nCaution:\n",
    r"\n\nNguồn: ": r"\n\nSource: ",
    r"\n— Thảo Dược Chữa Bệnh (chỉ để tham khảo, không thay thế thầy thuốc)":
        r"\n— Healing Herbs (for reference only, not a substitute for a doctor)",
    "✓ Đã sao chép": "✓ Copied",
    "📋 Sao chép cách làm": "📋 Copy the method",
    "Không sao chép được — hãy bôi đen để copy": "Copying did not work — select the text instead",
    "\"><button class=\"libhead\" title=\"Bấm để thu gọn\"><h3>":
        "\"><button class=\"libhead\" title=\"Tap to collapse\"><h3>",
    " · tr. ": " · p. ",
    "<button class=\"libfold\">Thu gọn ▲</button></div>": "<button class=\"libfold\">Collapse ▲</button></div>",
    " <small>· tr. ": " <small>· p. ",
    "<span class=\"flag\" title=\"Có lưu ý an toàn\">▲</span>":
        "<span class=\"flag\" title=\"Has safety notes\">▲</span>",
    "Riêng loại này, khi bôi lên da dùng <b>tối đa khoảng ":
        "For this oil, on the skin use <b>at most about ",
    " giọt cho mỗi 30 ml dầu nền</b> (sách ghi mức tối đa ":
        " drops per 30 ml of carrier oil</b> (the book gives a maximum of ",
    "<b>Không bôi lên da trước khi ra nắng</b> — chờ ít nhất 12 giờ, nếu không da có thể bỏng nắng nặng.":
        "<b>Do not put this on skin that will see the sun</b> — wait at least 12 hours, or you risk a bad burn.",
    "<b>Không dùng khi mang thai.</b>": "<b>Not to be used in pregnancy.</b>",
    "<b>Không dùng khi cho con bú.</b>": "<b>Not to be used while breastfeeding.</b>",
    "<b>Không dùng cho trẻ nhỏ</b> hoặc không bôi gần mặt trẻ — xem phần lưu ý bên dưới.":
        "<b>Not for young children</b>, or not near a child's face — see the notes below.",
    "<b>Không cho loại này vào bồn tắm</b> ở dạng nguyên chất.":
        "<b>Do not put this one in the bath</b> undiluted.",
    "Dễ gây kích ứng da — thử một ít ở cổ tay trước, pha loãng hơn mức thường.":
        "Irritates skin easily — try a little on your wrist first, and dilute more than usual.",
    "<h4>Cách dùng đơn giản</h4><ul class=\\\"how\\\">": "<h4>Simple ways to use it</h4><ul class=\\\"how\\\">",
    "<div class=\"card oildet\"><button class=\"oilclose\" aria-label=\"Đóng\">×</button>":
        "<div class=\"card oildet\"><button class=\"oilclose\" aria-label=\"Close\">×</button>",
    "\" alt=\"Cây ": "\" alt=\"Plant: ",
    "ảnh: Wikimedia Commons</a></figcaption></figure>":
        "photo: Wikimedia Commons</a></figcaption></figure>",
    "<h4>Dùng cho bệnh gì</h4><p style=\\\"margin:0\\\">": "<h4>What it is used for</h4><p style=\\\"margin:0\\\">",
    "<h4>Lưu ý an toàn</h4><div class=\\\"safe": "<h4>Safety notes</h4><div class=\\\"safe",
    "<p><b>Chống chỉ định:</b> ": "<p><b>Do not use with:</b> ",
    "<p><b>Nguy cơ:</b> ": "<p><b>Risks:</b> ",
    "<p><b>Mức tối đa khi bôi lên da:</b> ": "<p><b>Maximum on the skin:</b> ",
    "<p><b>Ghi chú của app:</b> ": "<p><b>App note:</b> ",
    "><summary>Công thức phối nhiều loại với nhau (": "><summary>Blends with other oils (",
    "<p class=\"sub\" style=\"margin:8px 0 10px\">Đây là các công thức trong sách, dành cho người muốn tự pha. ":
        "<p class=\"sub\" style=\"margin:8px 0 10px\">These are the blends as the books give them, for anyone who wants to mix their own. ",
    "<b>Các con số là số giọt</b> của từng loại khi trộn chung thành một lọ hỗn hợp — ví dụ ":
        "<b>The numbers are drops</b> of each oil, mixed together in one bottle — so ",
    "“an tức hương 10 + tiêu đen 5 + phong lữ 15” nghĩa là nhỏ 10 giọt an tức hương, 5 giọt tiêu đen và ":
        "“benzoin 10 + black pepper 5 + geranium 15” means 10 drops of benzoin, 5 of black pepper and ",
    "15 giọt phong lữ vào cùng một lọ. Hỗn hợp đó <b>chưa dùng ngay được</b>: lấy 2–5 giọt hỗn hợp pha vào ":
        "15 of geranium in the same bottle. That blend is <b>not ready to use yet</b>: take 2–5 drops of it in ",
    "1 thìa cà phê dầu nền để xoa, hoặc 3–5 giọt cho một bát nước xông. Không cần pha đủ các loại — ":
        "1 teaspoon of carrier oil to rub in, or 3–5 drops in a bowl of hot water to inhale. You do not need every oil in the list — ",
    "dùng một mình loại này theo cách ở trên vẫn được.</p>":
        "this oil on its own, used as described above, works too.</p>",
    "(^|[^a-zà-ỹđ])": "(^|[^a-zà-ỹđ])",
    "(?![a-zà-ỹđ])": "(?![a-zà-ỹđ])",
    "<div class=\"empty\" style=\"grid-column:1/-1\">Không thấy tinh dầu nào. Thử tên khác.</div>":
        "<div class=\"empty\" style=\"grid-column:1/-1\">No oils found. Try another word.</div>",
    "<button class=\"omore\" id=\"omore2\" style=\"grid-column:1/-1\">Xem thêm ":
        "<button class=\"omore\" id=\"omore2\" style=\"grid-column:1/-1\">Show ",
    " loại ít liên quan hơn</button>": " less closely matching oils</button>",
    "Hiểu là: <b>": "Read as: <b>",
    " loại phù hợp, loại hợp nhất xếp trước.": " oils that fit, the best fit first.",
    " loại khớp với “": " oils match “",
    "Chưa tìm thấy. Thử gõ: mất ngủ, cảm cúm, nghẹt mũi, trầm cảm, lọc không khí, tập trung, mệt mỏi, đau đầu…":
        "Nothing found. Try: can't sleep, flu, stuffy nose, low mood, purify the air, focus, tiredness, headache…",
    " loại tinh dầu, tóm tắt từ Worwood và Essential Oil Safety ":
        " essential oils, summarised from Worwood and Essential Oil Safety ",
    "(Tisserand & Young). ▲ = có lưu ý an toàn cần đọc trước khi dùng. Lưu ý chung ở cuối trang.":
        "(Tisserand & Young). ▲ = safety notes to read before you use it. The notes for all oils are at the foot of the page.",
    "<option value=\"\">Tất cả sách (": "<option value=\"\">All books (",
    " mục)</option>": " entries)</option>",
    " sách đã có bản tóm tắt tiếng Việt · ": " books summarised in English · ",
    " mục. Bấm vào tên để xem.": " entries. Tap a title to read it.",
    " mục có “": " entries contain “",
    "<div class=\"empty\">Không thấy mục nào. Thử tên khác (có dấu hoặc không dấu).</div>":
        "<div class=\"empty\">No entries found. Try another word.</div>",
    "Đang tải…": "Loading…",
    "Trình duyệt quá cũ — hãy cập nhật": "This browser is too old — please update it",
    "Lỗi tải dữ liệu — tải lại trang": "Could not load the data — reload the page",
}


def main():
    p = os.path.join(ROOT, "i18n", "en", "data", "ui.json")
    d = json.load(open(p, encoding="utf-8"))
    miss = []
    for pair in d["pairs"]:
        if pair[0] in TR:
            pair[1] = TR[pair[0]]
        else:
            miss.append(pair[0])
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"{len(d['pairs'])} câu; {sum(1 for a, b in d['pairs'] if not b)} câu chưa dịch")
    for m in miss:
        print("   CHƯA DỊCH:", repr(m))
    extra = [k for k in TR if k not in {a for a, b in d["pairs"]}]
    for k in extra:
        print("   THỪA (không còn trong mẫu app):", repr(k))


if __name__ == "__main__":
    main()
