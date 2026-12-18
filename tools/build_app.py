"""Dựng app/index.html từ bản tóm tắt tiếng Việt (summaries/), từ điển triệu chứng và
phần tóm tắt nhanh (tools/app_data/). Không dùng văn bản gốc của sách.

Dữ liệu được nén và mã hoá rồi nhúng vào app, để nội dung không nằm ở dạng chữ thường
trong mã nguồn trang.

Dùng:  python3 tools/build_app.py
"""
import base64, glob, json, os, re, unicodedata, zlib
import markdown

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SUM = os.path.join(ROOT, "summaries")
DATA = os.path.join(ROOT, "tools", "app_data")
KEY = b"thao-duoc/books-of-healing/2026"

BOOKS = [  # slug, tên sách
    ("herbal", "The Lost Book of Herbal Remedies"),
    ("axe", "Ancient Remedies (Josh Axe)"),
    ("worwood", "The Complete Book of Essential Oils (Worwood)"),
    ("cayenne", "Curing With Cayenne"),
    ("survival", "Survival Herbal Remedies"),
    ("aip", "The Autoimmune Protocol"),
    ("lb_prev", "The Lost Book: Disease Prevention / of a Healthy Life"),
    ("lb_remedies", "The Lost Book of Remedies"),
    ("lb_youth", "The Lost Book of Youth"),
    ("lb_superfoods", "The Lost Book: Superfoods"),
    ("eden", "The Lost Garden of Eden"),
    ("tisserand", "Essential Oil Safety (Tisserand & Young)"),
    ("viemxoang", "Tự chữa bệnh viêm xoang không cần thuốc"),
]
WILD_BOOKS = {"herbal", "survival"}      # sách về cây hoang dã Bắc Mỹ
NO_OPTION_BOOKS = {"tisserand"}         # sách bảng an toàn, không phải bài thuốc
# các phần không phải bài thuốc chữa bệnh (món ăn, làm đẹp, vật nuôi, cây độc…): vẫn có trong Thư viện
NO_OPTION_SECTIONS = re.compile(r"Công thức nấu ăn|vật nuôi|Spa tại nhà|Làm đẹp|ngôi nhà|Khu vườn|Nấu ăn với tinh dầu|"
                                r"Hồ sơ các loại tinh dầu|Dầu nền và hydrolat|Thông tin an toàn|gây chết người|Làm vườn|"
                                r"Herbal Remedies — Tóm tắt", re.I)
# các mục chỉ là bối cảnh, nguồn mua hoặc chuyện kể — vẫn có trong Thư viện nhưng không hiện như một "cách chữa"
NO_OPTION_TITLES = re.compile(r"^(Đọc trước|Giới thiệu|Chất lượng và độ cay|Nguồn mua|Câu chuyện của|"
                              r"Con chó và gia đình|Vì sao sách phản đối|\"Tạng nóng\"|Thuốc rửa mắt|Liều và các ca cấp cứu)", re.I)


def md2html(s):
    s = s.strip()
    if not s:
        return ""
    h = markdown.markdown(s, extensions=["extra"])
    if h.startswith("<p>") and h.endswith("</p>") and h.count("<p>") == 1:
        h = h[3:-4]
    return h


def read_lib():
    books, E = [], []
    for slug, title in BOOKS:
        parts = sorted(glob.glob(os.path.join(SUM, slug, "*.md")))
        if not parts:
            continue
        bi = len(books)
        books.append({"t": title, "s": slug})
        section, cur = "", None
        for p in parts:
            for ln in open(p, encoding="utf-8").read().split("\n"):
                if ln.startswith("# "):
                    section, cur = ln[2:].strip(), None
                    continue
                m = re.match(r"## (.+?)(?:\s+—\s+tr\.\s*([\d–\-, ]+))?\s*$", ln)
                if m:
                    pg = m.group(2) or ""
                    first = re.match(r"\d+", pg)
                    cur = {"b": bi, "s": section, "t": m.group(1).strip(),
                           "p": int(first.group()) if first else 0, "pg": pg.strip(), "intro": [], "li": []}
                    E.append(cur)
                    continue
                if cur is None:
                    if ln.strip() and E and E[-1]["b"] == bi:
                        cur = E[-1]
                    else:
                        continue
                if re.match(r"\s+(\d+\.|-) ", ln) and cur["li"]:
                    cur["li"][-1] += "<br>" + ln.strip()
                elif re.match(r"\s*- ", ln):
                    cur["li"].append(re.sub(r"^\s*- ", "", ln))
                elif ln.strip():
                    if cur["li"]:
                        cur["li"][-1] += " " + ln.strip()
                    else:
                        cur["intro"].append(ln.strip())
    return books, E


# ---------- độ khó ----------
# 1 = dễ kiếm / làm nhanh, 2 = cần mua thêm / cần pha chế, 3 = khó kiếm / cầu kỳ
COMMON = ["gừng", "tỏi", "nghệ", "sả", "mật ong", "chanh", "hành", "tiêu đen", "hạt tiêu", "bạc hà", "húng",
          "rau mùi", "mùi tây", "tía tô", "ngải cứu", "nha đam", "lô hội", "dứa", "đu đủ", "chuối", "giấm",
          "muối", "trà xanh", "dầu dừa", "ô liu", "thì là", "cà rốt", "yến mạch", "sữa chua", "ớt", "cayenne",
          "củ cải", "bắp cải", "dưa chuột", "rau má", "diếp cá", "rau sam", "mã đề", "ổi", "hạt chia",
          "hạt lanh", "vừng", "táo", "dừa", "cam", "bưởi", "khoai", "bí", "cải xoong", "bầu", "mướp",
          "đậu", "quế", "đinh hương", "nước hầm xương", "trứng", "cần tây", "rau dền", "củ dền",
          "dưa hấu", "lựu", "nho", "chè", "atiso", "nấm hương", "kiều mạch (buckwheat"]
BUY = ["cúc la mã", "hoa cúc", "oải hương", "hương thảo", "tía tô đất", "nữ lang", "cúc tím", "echinacea",
       "cam thảo", "linh chi", "nấm", "nhũ hương", "mộc dược", "tràm trà", "khuynh diệp", "bạch đàn",
       "hoa bia", "cỏ xạ hương", "xô thơm", "kinh giới", "hương nhu", "tulsi", "nhân sâm", "sâm",
       "ashwagandha", "bồ công anh", "tầm ma", "cơm cháy", "elderberry", "thục quỳ", "du trơn", "ích mẫu",
       "cỏ ban", "kế sữa", "mullein", "cúc thơm", "hoa anh thảo", "dâm bụt", "hoa hồi", "bạch quả",
       "rau mùi tây", "thì là tây", "hạt cây gai", "nguyệt quế", "hoa hồng", "lô hội", "hoa nhài",
       "phỉ", "witch hazel", "goldenseal", "thanh hao", "hải ly", "tảo"]
TOXIC = re.compile(r"chết người|rất độc|cực độc|độc tính cao|tử vong|gây sẩy thai|rất thận trọng|chỉ người có kinh nghiệm", re.I)
P3 = re.compile(r"cồn thuốc|\bcồn\b|vodka|rượu mạnh|ngâm[^.;]{0,60}(tuần|tháng)|\d\s*(–\s*\d+\s*)?tuần|thuốc mỡ|sáp ong|ép lạnh|"
                r"ép dầu|chưng cất|sắc kép|lên men|đóng nang|glycerin|dầu ngâm|ngâm dầu|sấy|"
                r"(đun|liu riu|sắc)[^.;]{0,50}\d+\s*(–\s*\d+\s*)?giờ", re.I)
P2 = re.compile(r"tinh dầu|\bgiọt\b|\bđun\b|\bsắc\b|siro|đắp|xông|\bmg\b|viên nang|ngâm|nấu|khuếch tán|dầu nền|giã", re.I)


EASY = re.compile(r"(?<!\w)(ăn|nhai|ngậm|uống)\s[^.;]{0,25}(thìa|tép|lát|cốc|ly|nước ấm|nước nóng)", re.I)


def plain(s):
    return re.sub(r"<[^>]+>", " ", s)


OILS = re.compile(r"tinh dầu|\bgiọt\b|dầu nền", re.I)


def prep_level(txt):
    t = plain(txt)
    if P3.search(t):
        return 3
    if OILS.search(t):                     # cần mua tinh dầu; trộn từ 4 thứ trở lên thì tính là khó
        return 3 if t.count("+") >= 3 else 2
    if EASY.search(t):
        return 1
    if t.count("+") >= 3:
        return 3
    if P2.search(t):
        return 2
    return 1


FIRST_BUY = ["cam thảo", "táo gai", "tía tô đất", "hạt dẻ ngựa"]


def has(term, text):
    return re.search(r"(?<!\w)" + re.escape(term) + r"(?!\w)", text) is not None


def access_level(e, slug):
    name = e["t"].split("(")[0].lower()
    full = e["t"].lower()
    if any(has(c, name) for c in FIRST_BUY):
        return 2
    if any(has(c, name) for c in COMMON):
        return 1
    if any(has(c, full) for c in BUY):
        return 2
    return 3 if slug in WILD_BOOKS else 0       # 0 = không phải mục cây thuốc, xét theo nội dung


# ---------- tab "Tìm hiểu về tinh dầu" ----------
# Hồ sơ từng loại tinh dầu: công dụng + lưu ý (Worwood ch. 20), mức tối đa trên da
# và nguy cơ (Tisserand ch. 13), cùng các công thức thật trong thư viện có dùng nó.

OIL_LINE = re.compile(r"^- \*\*(.+?):\*\*\s*(.+)$")
TIS_LINE = re.compile(r"^- \*\*(.+?):\*\*\s*(.+)$")
DERMAL = re.compile(r"\*\*Mức tối đa trên da:\*\*\s*([^*]+?)(?:\s*$|\s*\*\*)")
HAZARD = re.compile(r"\*\*Nguy cơ:\*\*\s*(.+?)(?:\s*\*\*|$)")
CONTRA = re.compile(r"\*\*Chống chỉ định[^:]*:\*\*\s*(.+?)(?:\s*\*\*|$)")


def norm_name(s):
    """Rút gọn tên để so khớp giữa hai sách."""
    s = re.sub(r"\(.*?\)", " ", s)
    s = re.sub(r"[^0-9A-Za-zÀ-ỹ ]", " ", s)
    return re.sub(r"\s+", " ", s).strip().lower()


VIET_CHARS = re.compile(r"[\u0300-\u0323]|[đĐăâêôơưĂÂÊÔƠƯ]")


def is_viet(s):
    """Có dấu hoặc chữ riêng của tiếng Việt không?"""
    return bool(VIET_CHARS.search(unicodedata.normalize("NFD", s)))


def split_names(name):
    """Tách 'Tên chính (tên trong ngoặc)' thành (tiếng Việt, tiếng Anh).

    Sách viết theo hai kiểu: tiếng Việt trước ('Oải hương (lavender)') hoặc
    tên quốc tế trước ('Amyris (gỗ đàn hương Tây Ấn)'). Phân biệt bằng dấu tiếng Việt.
    """
    m = re.match(r"^(.*?)\s*\(([^)]*)\)\s*$", name)
    if not m:
        # không có ngoặc: có dấu tiếng Việt thì là tên Việt, không thì là tên quốc tế
        return (name, "") if is_viet(name) else ("", name)
    main, par = m.group(1).strip(), m.group(2).strip()
    if par.lower().startswith("absolute"):
        return (main, "") if is_viet(main) else ("", main)
    if is_viet(par):
        if not is_viet(main):
            return par, main                  # tên quốc tế trước, tiếng Việt trong ngoặc
        return main, ""                       # cả hai đều tiếng Việt: ngoặc là tên gọi khác
    return main, par                          # kiểu thường của sách: Việt (Anh)


def read_oil_profiles():
    """Đọc bảng tra nhanh tinh dầu của Worwood -> tên, công dụng, lưu ý."""
    names = {}
    npath = os.path.join(DATA, "oil_names.json")
    if os.path.exists(npath):
        names = json.load(open(npath, encoding="utf-8"))
    skip = set(names.get("_skip", []))
    oils = []
    for f in ("20a.md", "20b.md"):
        path = os.path.join(SUM, "worwood", f)
        if not os.path.exists(path):
            continue
        for ln in open(path, encoding="utf-8").read().split("\n"):
            m = OIL_LINE.match(ln)
            if not m:
                continue
            name, rest = m.group(1).strip(), m.group(2).strip()
            if name in skip or rest.startswith("xem "):
                continue                      # dòng tham chiếu hoặc không phải tinh dầu
            # tách ghi chú của app ra khỏi phần lưu ý
            note = ""
            mn = re.search(r"\*\[Ghi chú của app:\s*(.+?)\]\*\s*$", rest)
            if mn:
                note = mn.group(1).strip()
                rest = rest[:mn.start()].strip()
            uses, caution = rest, ""
            mc = re.search(r"\*Lưu ý:\*\s*(.+)$", rest)
            if mc:
                uses, caution = rest[:mc.start()].strip(), mc.group(1).strip()
            vi, en = split_names(name)
            fix = names.get(name) or {}
            vi, en = fix.get("vi", vi), fix.get("en", en)
            oils.append({"v": vi, "e": en, "f": name,
                         "u": uses.rstrip(". "), "c": caution.rstrip(". "), "a": note})
    return oils


def fill_english(oils):
    """Lấy tên tiếng Anh còn thiếu từ bản tóm tắt Tisserand (dạng 'Tiếng Việt — English')."""
    d = {}
    for path in sorted(glob.glob(os.path.join(SUM, "tisserand", "*.md"))):
        for ln in open(path, encoding="utf-8").read().split("\n"):
            m = TIS_LINE.match(ln)
            if m and "Nguy cơ" in m.group(2) and " — " in m.group(1):
                vi, en = m.group(1).split(" — ", 1)
                d.setdefault(norm_name(vi), en.strip())
    for o in oils:
        if not o["e"] and o["v"]:
            o["e"] = d.get(norm_name(o["v"]), "")


def read_oil_safety():
    """Đọc hồ sơ an toàn của Tisserand -> {tên chuẩn hoá: {mức da, nguy cơ, chống chỉ định}}."""
    saf = {}
    for path in sorted(glob.glob(os.path.join(SUM, "tisserand", "*.md"))):
        for ln in open(path, encoding="utf-8").read().split("\n"):
            m = TIS_LINE.match(ln)
            if not m or "Nguy cơ" not in m.group(2):
                continue
            body = m.group(2)
            d = {}
            for key, rx in (("d", DERMAL), ("h", HAZARD), ("k", CONTRA)):
                mm = rx.search(body)
                if mm:
                    v = mm.group(1).strip().rstrip(".")
                    if v and v.lower() not in ("chưa ghi nhận", "không"):
                        d[key] = v
            if not d:
                continue
            # tên có thể là "Tiếng Việt — English" hoặc chỉ một thứ tiếng
            for part in re.split(r"\s+—\s+", m.group(1)):
                k = norm_name(part)
                if k and k not in saf:
                    saf[k] = d
    return saf


def oil_recipes(oil, out, books):
    """Tìm các công thức thật trong thư viện có dùng tinh dầu này (tra cả tên Việt lẫn Anh)."""
    names = [n for n in (oil.get("v"), oil.get("e")) if n and len(n) >= 3]
    if not names:
        return []
    rx = re.compile(r"(?<![0-9A-Za-zÀ-ỹ])(?:" + "|".join(re.escape(n) for n in names) +
                    r")(?![0-9A-Za-zÀ-ỹ])\s*\d", re.I)
    hits = []
    for i, e in enumerate(out):
        if books[e[0]]["s"] in NO_OPTION_BOOKS:
            continue
        oilbook = books[e[0]]["s"] == "worwood"     # cả cuốn là công thức tinh dầu
        for j, li in enumerate(e[6]):
            t = plain(li)
            # ngoài Worwood, chỉ nhận dòng đang nói về tinh dầu, để không lẫn với thảo dược khô
            if (oilbook or "giọt" in t or "tinh dầu" in t) and rx.search(t):
                # mục dài gồm nhiều ý ngăn bằng <br> — chỉ lấy đúng ý có tinh dầu này
                frags = li.split("<br>")
                k = next((n for n, fr in enumerate(frags) if rx.search(plain(fr))), -1)
                hits.append([i, j] if len(frags) == 1 else [i, j, k])
                break                      # mỗi mục lấy một ví dụ là đủ
        if len(hits) >= 14:
            break
    return hits


def fold(s):
    """Bỏ dấu, chữ thường, chỉ giữ chữ-số và khoảng trắng — để so khớp khi tìm kiếm."""
    s = s.lower().replace("đ", "d")
    s = "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def oil_tags(oil, out, books):
    """Nhãn công dụng cho ô tìm kiếm: tiêu đề mục + nhãn đầu dòng của MỌI dòng trong thư viện
    có nhắc loại tinh dầu này (kể cả dòng không ghi số giọt, vd. "Xông và khuếch tán: …")."""
    names = [n for n in (oil.get("v"), oil.get("e")) if n and len(n) >= 3]
    if not names:
        return ""
    rx = re.compile(r"(?<![0-9A-Za-zÀ-ỹ])(?:" + "|".join(re.escape(n) for n in names) +
                    r")(?![0-9A-Za-zÀ-ỹ])", re.I)
    tags = []
    for e in out:
        slug = books[e[0]]["s"]
        # Tisserand là hồ sơ an toàn (không phải công dụng); chương 20 Worwood đã có trong o["u"]
        if slug in NO_OPTION_BOOKS or slug == "tisserand" or e[1].startswith("Chương 20"):
            continue
        for li in e[6]:
            for fr in li.split("<br>"):
                t = plain(fr)
                if not rx.search(t) or not (slug == "worwood" or "tinh dầu" in t.lower()):
                    continue
                m = re.match(r"\s*<(?:b|strong)>(.*?)</(?:b|strong)>", fr)
                for tag in (e[2], m.group(1) if m else ""):
                    f = re.sub(r"[^\w]+", " ", unicodedata.normalize("NFC", plain(tag).lower())).strip()
                    if f and f not in tags:
                        tags.append(f)
    return "|".join(tags)


# Cách dùng gọn cho người mới: rút từ bảng 2 của Worwood, ghi rõ liều và lượng nước/dầu.
QUICK_METHODS = [
    ["Xông hơi (bát nước nóng)", "3–5 giọt vào bát nước vừa sôi (khoảng 0,5 lít). Trùm khăn kín đầu, "
     "mặt cách mặt nước 30 cm, <b>nhắm mắt</b>, hít bằng mũi 2–3 giây mỗi hơi. Tối đa 5–10 phút."],
    ["Hít nhanh", "1–2 giọt lên khăn giấy, hít khi cần. Đây là cách đơn giản và an toàn nhất."],
    ["Máy khuếch tán", "3–5 giọt. Loại dùng nước thì giữ đủ nước để tinh dầu không bị cháy."],
    ["Xoa bóp", "10–30 giọt cho mỗi 30 ml dầu nền (dầu dừa, ô liu, hạnh nhân) — tức khoảng "
     "2–5 giọt cho 1 thìa cà phê. <b>Không bôi tinh dầu nguyên chất lên da.</b>"],
    ["Tắm bồn", "3–8 giọt, nhưng phải <b>pha trước</b> vào một thìa dầu nền, sữa hoặc muối rồi mới "
     "cho vào bồn — nhỏ thẳng vào nước thì dầu nổi váng và gây rát da."],
    ["Ngâm chân", "5–8 giọt trong một chậu nước ấm, ngâm tối đa 20 phút."],
    ["Xịt phòng", "8–10 giọt cho khoảng 0,5 lít nước để tạo hương (10–20 giọt nếu muốn làm sạch "
     "không khí). Lắc đều mỗi lần xịt."],
]


def read_methods():
    """Bảng 2 của Worwood: các cách dùng tinh dầu kèm liều."""
    path = os.path.join(SUM, "worwood", "01.md")
    if not os.path.exists(path):
        return []
    txt = open(path, encoding="utf-8").read()
    m = re.search(r"^## Các cách dùng tinh dầu.*?$(.*?)^## ", txt, re.S | re.M)
    if not m:
        return []
    out = []
    for ln in m.group(1).split("\n"):
        if ln.startswith("- "):
            out.append(md2html(ln[2:].strip()))
        elif ln.strip().startswith("- ") and out:       # dòng con thụt vào
            out[-1] += "<br>" + md2html(ln.strip()[2:])
    return out


LATIN = json.load(open(os.path.join(DATA, "oil_latin.json"), encoding="utf-8"))["latin"]
PICS = json.load(open(os.path.join(DATA, "oil_images.json"), encoding="utf-8"))["img"]
NOTES = json.load(open(os.path.join(DATA, "oil_notes.json"), encoding="utf-8"))


def build_oils(out, books):
    oils = read_oil_profiles()
    fill_english(oils)
    saf = read_oil_safety()
    for o in oils:
        o["n"] = (o["v"] or o["e"] or o["f"]).strip()
        o["n"] = o["n"][:1].upper() + o["n"][1:]   # tên hiển thị chính, viết hoa đầu
        if o["e"]:
            o["e"] = o["e"][:1].upper() + o["e"][1:]
        for cand in (o["v"], o["e"], o["f"]):
            d = saf.get(norm_name(cand)) if cand else None
            if d:
                o.update(d)
                break
        o["r"] = oil_recipes(o, out, books)
        o["tg"] = oil_tags(o, out, books)
        for k in ("u", "c", "a"):
            if o.get(k):
                o[k] = md2html(o[k])
        for k in ("h", "k"):                      # viết hoa sau dấu chấm cho dễ đọc
            if o.get(k):
                o[k] = re.sub(r"(\.\s+)([a-zà-ỹ])", lambda m: m.group(1) + m.group(2).upper(), o[k])
        oral = NOTES["oral"].get(o["n"], "")
        if oral.startswith("@"):                    # dùng chung ghi chú của loại khác
            oral = NOTES["oral"][oral[1:]]
        if oral:
            o["oral"] = oral
        if NOTES["alias"].get(o["n"]):
            o["al"] = " ".join(NOTES["alias"][o["n"]])
        la = LATIN.get(o["n"], "")
        if la:
            o["l"] = la
            pic = PICS.get(la)
            if pic:
                o["im"], o["ip"] = pic["u"], pic["p"]
        if o["e"] and norm_name(o["e"]) == norm_name(o["n"]):
            o["e"] = ""                            # tên hai thứ tiếng trùng nhau thì chỉ hiện một
        for k in ("v", "e", "c", "a", "f"):
            if not o.get(k):
                o.pop(k, None)
    oils.sort(key=lambda x: (fold(x["n"]), x["n"].lower()))   # thứ tự chữ cái kiểu Việt: "Đàn hương" cạnh chữ D
    return oils


def main():
    books, E = read_lib()
    out = []
    for e in E:
        slug = books[e["b"]]["s"]
        lis = [md2html(x) for x in e["li"]]
        herb = bool(re.search(r"\([^)]*[A-Za-z]{3}", e["t"])) and slug not in NO_OPTION_BOOKS
        meta = {
            "a": access_level(e, slug) if herb else 0,
            "r": [prep_level(x) for x in lis],
            "x": 1 if any(TOXIC.search(plain(x)) for x in lis) else 0,
            "h": 1 if herb else 0,
            "o": 0 if (slug in NO_OPTION_BOOKS or NO_OPTION_SECTIONS.search(e["s"])
                       or NO_OPTION_TITLES.search(e["t"])) else 1,
        }
        out.append([e["b"], e["s"], e["t"], e["p"], e["pg"], md2html(" ".join(e["intro"])), lis, meta])

    guide = json.load(open(os.path.join(DATA, "guide.json"), encoding="utf-8"))
    lex = json.load(open(os.path.join(DATA, "lexicon.json"), encoding="utf-8"))
    oils = build_oils(out, books)
    payload = {"lib": {"books": [{"t": b["t"]} for b in books], "E": out},
               "guide": guide["guide"], "gbooks": guide["books"], "redflag": guide["redflag"],
               "lex": lex["lex"], "herbs": lex["herbs"],
               "oils": oils, "omethods": read_methods(), "oquick": QUICK_METHODS,
               "osearch": json.load(open(os.path.join(DATA, "oil_search.json"), encoding="utf-8"))}
    raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    c = zlib.compressobj(9, zlib.DEFLATED, -15)
    z = c.compress(raw) + c.flush()
    z = bytes(b ^ KEY[i % len(KEY)] for i, b in enumerate(z))
    blob = base64.b64encode(z).decode()

    tpl = open(os.path.join(ROOT, "app", "app.tpl.html"), encoding="utf-8").read()
    html = tpl.replace("/*BLOB*/", blob, 1).replace("/*KEY*/", KEY.decode(), 1)
    open(os.path.join(ROOT, "app", "index.html"), "w", encoding="utf-8").write(html)
    print(len(books), "sách,", len(out), "mục; dữ liệu", len(raw), "→", len(blob), "byte; index.html", len(html))


if __name__ == "__main__":
    main()
