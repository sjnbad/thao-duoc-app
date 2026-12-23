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


def read_lib(sum_dir=None, only=None):
    """only = tập slug cần đọc (bản dịch: chỉ những cuốn đã có thư mục)."""
    sum_dir = sum_dir or SUM
    books, E = [], []
    for slug, title in BOOKS:
        if only is not None and slug not in only:
            continue
        parts = sorted(glob.glob(os.path.join(sum_dir, slug, "*.md")))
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
                m = re.match(r"## (.+?)(?:\s+—\s+(?:tr|p)\.\s*([\d–\-, ]+))?\s*$", ln)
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


def oil_tag_pos(oil, out, books):
    """Vị trí các dòng trong thư viện có nhắc loại tinh dầu này: (mục, dòng, ý) — kể cả dòng không ghi
    số giọt (vd. "Xông và khuếch tán: …"). Dùng để lấy nhãn công dụng cho ô tìm kiếm, ở mọi thứ tiếng."""
    names = [n for n in (oil.get("v"), oil.get("e")) if n and len(n) >= 3]
    if not names:
        return []
    rx = re.compile(r"(?<![0-9A-Za-zÀ-ỹ])(?:" + "|".join(re.escape(n) for n in names) +
                    r")(?![0-9A-Za-zÀ-ỹ])", re.I)
    pos = []
    for i, e in enumerate(out):
        slug = books[e[0]]["s"]
        # Tisserand là hồ sơ an toàn (không phải công dụng); chương 20 Worwood đã có trong o["u"]
        if slug in NO_OPTION_BOOKS or slug == "tisserand" or e[1].startswith("Chương 20"):
            continue
        for j, li in enumerate(e[6]):
            for k, fr in enumerate(li.split("<br>")):
                t = plain(fr)
                if rx.search(t) and (slug == "worwood" or "tinh dầu" in t.lower()):
                    pos.append((i, j, k))
    return pos


def oil_tags(pos, out):
    """Nhãn công dụng: tiêu đề mục + nhãn đậm đầu ý, chữ thường, GIỮ dấu."""
    tags = []
    for i, j, k in pos:
        e = out[i]
        frs = e[6][j].split("<br>")
        fr = frs[k] if k < len(frs) else e[6][j]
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
        o["tp"] = oil_tag_pos(o, out, books)
        o["tg"] = oil_tags(o["tp"], out)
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
        # cờ an toàn tính từ chữ tiếng Việt, để bản dịch dùng lại (không dò chữ trên trang)
        cka = (o.get("c") or "") + " " + (o.get("k") or "") + " " + (o.get("a") or "")
        if re.search(r"tránh thai kỳ|không dùng|nhạy nắng|nhiều thuốc", o.get("c") or "", re.I):
            o["x"] = 1
        if re.search(r"không dùng|tránh thai kỳ", o.get("c") or "", re.I):
            o["hd"] = 1
        w = [code for code, rx in (("sun", r"nhạy nắng|ra nắng"), ("preg", r"tránh thai kỳ|mang thai"),
                                   ("bf", r"cho con bú"), ("child", r"trẻ sơ sinh|trẻ nhỏ|trẻ em|trẻ dưới"),
                                   ("bath", r"bồn tắm|vòi sen"), ("irrit", r"kích ứng")) if re.search(rx, cka, re.I)]
        if w:
            o["w"] = w
        if o["e"] and norm_name(o["e"]) == norm_name(o["n"]):
            o["e"] = ""                            # tên hai thứ tiếng trùng nhau thì chỉ hiện một
        for k in ("v", "e", "c", "a", "f"):
            if not o.get(k):
                o.pop(k, None)
    oils.sort(key=lambda x: (fold(x["n"]), x["n"].lower()))   # thứ tự chữ cái kiểu Việt: "Đàn hương" cạnh chữ D
    return oils


def to_out(books, E):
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
    return out


def load(path, default=None):
    if not os.path.exists(path):
        return default
    return json.load(open(path, encoding="utf-8"))


def build_vi():
    books, E = read_lib()
    out = to_out(books, E)
    guide = load(os.path.join(DATA, "guide.json"))
    lex = load(os.path.join(DATA, "lexicon.json"))
    oils = build_oils(out, books)
    payload = {"lib": {"books": [{"t": b["t"]} for b in books], "E": out},
               "guide": guide["guide"], "gbooks": guide["books"], "redflag": guide["redflag"],
               "lex": lex["lex"], "herbs": lex["herbs"],
               "oils": oils, "omethods": read_methods(), "oquick": QUICK_METHODS,
               "osearch": load(os.path.join(DATA, "oil_search.json")),
               "fb": load(os.path.join(DATA, "feedback.json")),
               "L": load(os.path.join(DATA, "lang_vi.json")), "lang": "vi"}
    tone = load(os.path.join(DATA, "vi_tone.json"))
    tone.pop("_doc", None)
    payload["L"]["tone"] = dict(tone, hv=payload["L"]["hv"])
    return books, out, payload


def node_precompute(payload):
    """Chạy chính bộ máy tìm triệu chứng tiếng Việt (Lib trong app.tpl.html) bằng Node:
    PRE[mã triệu chứng][số mục] = [điểm, các dòng gọi đúng tên bệnh]; K[mục][dòng] = 1 công thức, 2 cảnh báo.
    Bản dịch dùng lại hai bảng này nên ra đúng cùng kết quả với bản Việt."""
    import subprocess, tempfile
    tpl = open(os.path.join(ROOT, "app", "app.tpl.html"), encoding="utf-8").read()
    a = tpl.index("var Lib = (function () {")
    b = tpl.index("if (typeof module !== \"undefined\") module.exports = Lib;", a)
    with tempfile.TemporaryDirectory() as d:
        open(os.path.join(d, "lib.js"), "w", encoding="utf-8").write(tpl[a:b] + "module.exports = Lib;\n")
        json.dump({"lib": payload["lib"], "L": payload["L"], "ids": [c["id"] for c in payload["lex"]]},
                  open(os.path.join(d, "in.json"), "w", encoding="utf-8"), ensure_ascii=False)
        js = r"""
const fs = require("fs"), Lib = require(process.argv[2] + "/lib.js");
const G = JSON.parse(fs.readFileSync(process.argv[2] + "/in.json", "utf8"));
Lib.init(G.lib, G.L, null);
const pre = {};
for (const id of G.ids) {
  const m = {};
  for (let i = 0; i < G.lib.E.length; i++) { const r = Lib.scoreOne(i, id); if (r[0] > 0) m[i] = [Math.round(r[0] * 1000) / 1000, r[1]]; }
  pre[id] = m;
}
const K = G.lib.E.map((e, i) => e[6].map((li, j) => Lib.isWarn(li) ? 2 : (Lib.isRecipe(li) ? 1 : 0)));
fs.writeFileSync(process.argv[2] + "/out.json", JSON.stringify({ pre, K }));
"""
        open(os.path.join(d, "run.js"), "w").write(js)
        subprocess.run(["node", os.path.join(d, "run.js"), d], check=True)
        res = json.load(open(os.path.join(d, "out.json"), encoding="utf-8"))
    return res["pre"], res["K"]


def build_lang(lang, books, out_vi, payload_vi):
    """Bản dịch: cấu trúc, mức dễ/khó, cờ an toàn, kết quả tìm theo triệu chứng lấy từ bản Việt;
    chữ lấy từ i18n/<lang>/. Cuốn nào chưa dịch thì tạm giữ chữ tiếng Việt (in cảnh báo)."""
    LD = os.path.join(ROOT, "i18n", lang)
    sdir = os.path.join(LD, "summaries")
    # chỉ dùng bản dịch của cuốn đã dịch ĐỦ mọi file; cuốn dịch dở thì tạm giữ tiếng Việt
    done, partial = set(), []
    for slug, _ in BOOKS:
        vi_files = sorted(os.path.basename(p) for p in glob.glob(os.path.join(ROOT, "summaries", slug, "*.md")))
        have = [f for f in vi_files if os.path.exists(os.path.join(sdir, slug, f))]
        if have and len(have) == len(vi_files):
            done.add(slug)
        elif have:
            partial.append(f"{slug} {len(have)}/{len(vi_files)}")
    if partial:
        print(f"[{lang}] đang dịch dở (tạm dùng tiếng Việt): " + ", ".join(partial))
    tb, TE = read_lib(sdir, only=done)
    # gom mục bản dịch theo cuốn để ghép theo thứ tự
    by_book = {}
    for e in TE:
        by_book.setdefault(tb[e["b"]]["s"], []).append(e)
    out = []
    missing = []
    vi_by_book = {}
    for i, e in enumerate(out_vi):
        vi_by_book.setdefault(books[e[0]]["s"], []).append(i)
    for slug, idxs in vi_by_book.items():
        tr = by_book.get(slug)
        if tr is None:
            missing.append(slug)
        elif len(tr) != len(idxs):
            raise SystemExit(f"[{lang}] {slug}: bản dịch có {len(tr)} mục, bản Việt có {len(idxs)} — kiểm tra lại bằng tools/check_i18n.py")
    for i, e in enumerate(out_vi):
        slug = books[e[0]]["s"]
        tr = by_book.get(slug)
        if tr is None:
            out.append(e)
            continue
        k = vi_by_book[slug].index(i)
        t = tr[k]
        lis = [md2html(x) for x in t["li"]]
        if len(lis) != len(e[6]) or (t["pg"] or "") != (e[4] or ""):
            raise SystemExit(f"[{lang}] {slug} › “{t['t']}”: {len(lis)} dòng / tr. {t['pg']} — bản Việt {len(e[6])} dòng / tr. {e[4]}")
        out.append([e[0], t["s"], t["t"], e[3], e[4], md2html(" ".join(t["intro"])), lis, e[7]])
    pre, K = node_precompute(payload_vi)
    ui_books = load(os.path.join(LD, "data", "books.json"), {})
    oils = []
    otr = load(os.path.join(LD, "data", "oils.json"), {})
    for o in payload_vi["oils"]:
        o = dict(o)
        t = otr.get(o["n"], {})
        for k2 in ("u", "c", "h", "k", "a", "d", "e", "al", "oral"):
            if k2 in t:
                o[k2] = t[k2]
        o["vn"] = o["n"]                              # tên tiếng Việt, để đối chiếu
        if t.get("n"):
            o["n"] = t["n"]
        if o.get("e") and norm_name(o["e"]) == norm_name(o["n"]):
            o["e"] = ""                               # bản tiếng Anh: tên chính trùng tên Anh thì bỏ dòng nhỏ
        o["tg"] = oil_tags(o.get("tp", []), out)
        oils.append(o)
    oils.sort(key=lambda x: (fold(x["n"]), x["n"].lower()))
    # bảng cách dùng (Worwood ch.1, bảng 2): lấy đúng mục tương ứng trong bản dịch
    mi = next((i for i, e in enumerate(out_vi) if e[2].startswith("Các cách dùng tinh dầu")), None)
    methods = payload_vi["omethods"]
    if mi is not None and out[mi] is not out_vi[mi]:
        methods = out[mi][6]
    lexd = load(os.path.join(LD, "data", "lexicon.json"), {})
    guide = load(os.path.join(LD, "data", "guide.json"), {})
    payload = dict(payload_vi)
    payload.update({
        "lib": {"books": [{"t": ui_books.get(b["s"], b["t"])} for b in books], "E": out, "K": K},
        "guide": guide.get("guide", payload_vi["guide"]), "redflag": guide.get("redflag", payload_vi["redflag"]),
        "gbooks": guide.get("books", payload_vi["gbooks"]),
        "lex": lexd.get("lex", payload_vi["lex"]), "herbs": lexd.get("herbs", payload_vi["herbs"]),
        "oils": oils, "omethods": methods,
        "oquick": load(os.path.join(LD, "data", "quick.json"), payload_vi["oquick"]),
        "osearch": load(os.path.join(LD, "data", "oil_search.json"), payload_vi["osearch"]),
        "L": load(os.path.join(LD, "data", "lang.json"), payload_vi["L"]),
        "lang": lang, "pre": pre,
    })
    return payload, missing


def write_app(payload, path, tpl):
    for o in payload["oils"]:
        for k in ("tp", "v", "f", "vn"):          # chỉ dùng lúc dựng app, trang không đọc
            o.pop(k, None)
    for v in payload.values():                    # ghi chú của người làm, không cần gửi tới máy người dùng
        if isinstance(v, dict):
            v.pop("_doc", None)
    raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    c = zlib.compressobj(9, zlib.DEFLATED, -15)
    z = c.compress(raw) + c.flush()
    z = bytes(b ^ KEY[i % len(KEY)] for i, b in enumerate(z))
    blob = base64.b64encode(z).decode()
    html = tpl.replace("/*BLOB*/", blob, 1).replace("/*KEY*/", KEY.decode(), 1)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(html)
    return len(raw), len(blob), len(html)


def main():
    import sys, copy
    langs = [a for a in sys.argv[1:] if not a.startswith("-")] or ["vi"]
    books, out, payload = build_vi()
    tpl = open(os.path.join(ROOT, "app", "app.tpl.html"), encoding="utf-8").read()
    for lang in langs:
        if lang == "vi":
            p = copy.deepcopy(payload)
            r = write_app(p, os.path.join(ROOT, "app", "index.html"), tpl)
            print(f"[vi] {len(books)} sách, {len(out)} mục; dữ liệu {r[0]} → {r[1]} byte; index.html {r[2]}")
            continue
        from i18n_ui import apply_ui
        p, missing = build_lang(lang, books, out, copy.deepcopy(payload))
        tpl_l, left = apply_ui(tpl, os.path.join(ROOT, "i18n", lang, "data", "ui.json"), lang)
        r = write_app(p, os.path.join(ROOT, "app", lang, "index.html"), tpl_l)
        print(f"[{lang}] dữ liệu {r[0]} → {r[1]} byte; index.html {r[2]}"
              + (f"; CHƯA DỊCH: {', '.join(missing)}" if missing else "; đủ 13 sách")
              + (f"; {len(left)} câu giao diện chưa dịch" if left else ""))


if __name__ == "__main__":
    main()
