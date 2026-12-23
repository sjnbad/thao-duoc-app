#!/usr/bin/env python3
"""Kiểm tra bản dịch tóm tắt có khớp với bản tiếng Việt từng dòng một.

  python3 tools/check_i18n.py nl            # mọi file đã dịch
  python3 tools/check_i18n.py nl cayenne    # chỉ một cuốn

Mỗi dòng bản dịch phải cùng LOẠI với dòng tiếng Việt cùng số thứ tự: trống, "# ", "## ", gạch đầu dòng
(cùng độ thụt), danh sách số, chữ thường. Dòng "## " phải cùng số trang ("— tr. 40" ↔ "— p. 40").
Mọi con số trên dòng phải còn đủ (liều, giọt, ml, ngày…); riêng số cấp cứu 115 → 112 ở bản Hà Lan.
Ghi chú của app và gợi ý ngoài sách phải còn đủ.
"""
import glob, os, re, sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARK = {  # dấu hiệu bắt buộc giữ: tiếng Việt -> bản dịch
    "nl": {"app": ("Ghi chú của app", "Opmerking van de app"),
           "tip": ("Gợi ý thực hành (không có trong sách)", "Praktische tip (niet uit het boek)"),
           "emerg": {"115": "112"}, "page": "p.",
           # số chỉ có ở bản Hà Lan (đường dây 113 Zelfmoordpreventie: 113 hoặc 0800-0113)
           "extra_ok": {"113", "0800", "0113"},
           # "tháng 5" có số, "mei" thì không: đổi tên tháng ra số trước khi so con số
           "months": ["januari", "februari", "maart", "april", "mei", "juni", "juli", "augustus",
                      "september", "oktober", "november", "december"]},
    "en": {"app": ("Ghi chú của app", "App note"),
           "tip": ("Gợi ý thực hành (không có trong sách)", "Practical tip (not from the book)"),
           "emerg": {"115": "911"}, "page": "p.",
           # số chỉ có ở bản tiếng Anh (đường dây 988 Suicide & Crisis Lifeline của Mỹ)
           "extra_ok": {"988"},
           # tên tháng tiếng Anh luôn viết hoa, so đúng chữ hoa để "may" (có thể) không bị coi là tháng 5
           "months_cs": True,
           # chữ chỉ số lượng viết bằng chữ trong tiếng Anh -> đổi ra số trước khi so
           "words": [(r"\b(\d{1,2}):00\b", r"\1"),          # giờ kiểu 20:00 = 20 giờ
                     (r"\bonce\b(?=\s+(?:a|an|each|every|daily|per|in|or)\b)", " 1 "), (r"\btwice\b", " 2 "),
                     (r"\b(?:a|one)[- ]third\b", " 1 3 "), (r"\btwo[- ]thirds\b", " 2 3 "),
                     (r"\b(?:a|one)[- ]quarter\b", " 1 4 "), (r"\bthree[- ]quarters\b", " 3 4 "),
                     (r"\bthree times\b", " 3 times "), (r"\bfour times\b", " 4 times "),
                     (r"\bfive times\b", " 5 times "), (r"\bsix times\b", " 6 times "),
                     (r"\bseven times\b", " 7 times "), (r"\beight times\b", " 8 times "),
                     (r"\bnine times\b", " 9 times "), (r"\bten times\b", " 10 times ")],
           # đổi đơn vị sang hệ Mỹ được phép thêm số, miễn là số gốc vẫn còn: "2 inches (5 cm)"
           "unit_ok": r"(?:inch|inches|foot|feet|ft|ounce|ounces|oz|pound|pounds|lb|lbs|pint|pints|"
                      r"quart|quarts|gallon|gallons|fl ?oz|fluid ounces|cup|cups|tsp|tbsp|teaspoon|tablespoon|°F|F\b|"
                      r"sq ?ft|square feet|sq ?in|square inches|yard|yards|mile|miles)",
           "months": ["January", "February", "March", "April", "May", "June", "July", "August",
                      "September", "October", "November", "December"]},
}


def kind(ln):
    if not ln.strip():
        return "blank"
    if ln.startswith("## "):
        return "h2"
    if ln.startswith("# "):
        return "h1"
    m = re.match(r"^(\s*)(- |\d+\. |> )", ln)
    if m:
        return "li:" + m.group(1) + m.group(2).strip()[:1].replace("1", "n")
    m = re.match(r"^(\s*)", ln)
    return "text:" + str(len(m.group(1)))


NUM = re.compile(r"\d+(?:[.,]\d+)?")


def nums(ln, emerg=None):
    out = []
    for m in NUM.finditer(ln):
        n = m.group(0).replace(".", ",")
        # số cấp cứu (115 → 112), nhưng "115 g", "115–140 g" là khối lượng thì giữ nguyên
        if emerg and n in emerg and not re.match(r"\s*(g\b|–|-)", ln[m.end():]):
            n = emerg[n]
        out.append(n)
    return Counter(out)


def page(ln):
    m = re.search(r"—\s+(?:tr|p)\.\s*([\d–\-, ]+)\s*$", ln)
    return m.group(1).strip() if m else ""


def check_file(vi_path, tr_path, lang):
    M = MARK[lang]
    a = open(vi_path, encoding="utf-8").read().split("\n")
    b = open(tr_path, encoding="utf-8").read().split("\n")
    errs = []
    if len(a) != len(b):
        errs.append(f"số dòng {len(b)} ≠ bản Việt {len(a)}")
    for i, (x, y) in enumerate(zip(a, b), 1):
        if kind(x) != kind(y):
            errs.append(f"dòng {i}: loại {kind(y)} ≠ {kind(x)} | {y[:70]}")
            continue
        if kind(x) == "h2" and page(x) != page(y):
            errs.append(f"dòng {i}: số trang “{page(y)}” ≠ “{page(x)}”")
        if " — tr. " in y:
            errs.append(f"dòng {i}: còn “tr.” (bản dịch dùng “{M['page']}”)")
        yy = y
        for rx, rep in M.get("words", []):
            yy = re.sub(rx, rep, yy, flags=re.I)
        for mi, mname in enumerate(M.get("months", [])):
            # tên tháng chỉ tính khi đứng trong ngữ cảnh ngày tháng ("early May", "26 February",
            # "May–June") — để "Cape May", "June Ziegler" không bị coi là tháng
            rx = (r"(\b(?:early|mid|late|in|from|to|until|by|through)\s+|\d\s+|[–-]|\*\*|\A)"
                  + mname + r"\b(?! ?[a-z])")   # "May chang" không phải tháng 5
            if not M.get("months_cs"):     # tiếng Hà Lan: tên tháng không trùng từ thường nào
                rx = r"(\b)" + mname + r"\b"
            yy = re.sub(rx, lambda m: m.group(1) + " %d " % (mi + 1), yy,
                        flags=0 if M.get("months_cs") else re.I)
        xs, ys = x, yy
        if kind(x) == "h2":   # số trang đã so riêng ở trên — bỏ khỏi phép so con số (tr. 113–115 không phải số cấp cứu)
            xs = re.sub(r"—\s+(?:tr|p)\.\s*[\d–\-, ]+\s*$", "", xs)
            ys = re.sub(r"—\s+(?:tr|p)\.\s*[\d–\-, ]+\s*$", "", ys)
        nx, ny = nums(xs, M["emerg"]), nums(ys)
        if nx != ny:
            lost = nx - ny
            extra = ny - nx
            for k in M.get("extra_ok", ()):
                extra.pop(k, None)
            if M.get("unit_ok") and extra:
                # cụm đổi đơn vị: "2 inches", "7.5 × 7.5 cm (3 × 3 inch)", "1/4 inch" — số trong đó được phép thêm
                conv = " ".join(m.group(0) for m in re.finditer(
                    r"[\d][\d.,/–\-×x ]*" + M["unit_ok"], ys, re.I))
                for k, c in nums(conv).items():
                    if k in extra:
                        extra[k] -= min(c, extra[k])
                        if extra[k] <= 0:
                            extra.pop(k)
        if nx != ny and (lost or extra):
            errs.append(f"dòng {i}: con số lệch" + (f" — thiếu {dict(lost)}" if lost else "")
                        + (f" — thừa {dict(extra)}" if extra else "") + f" | {y[:80]}")
        for key in ("app", "tip"):
            if (M[key][0] in x) != (M[key][1] in y):
                errs.append(f"dòng {i}: thiếu dấu “{M[key][1]}”")
        # chữ còn dấu tiếng Việt: chỉ được phép nếu là tên riêng chép y nguyên từ dòng tiếng Việt
        left = [w for w in re.findall(r"[\wÀ-ỹ]+", y) if re.search(r"[ăâêôơưàìòùỳãĩõũỹạảấầẩẫậắằẳẵặẹẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỵỷđĐ]", w, re.I)
                and w not in x]
        if left:
            errs.append(f"dòng {i}: còn chữ tiếng Việt {left[:4]} | {y[:70]}")
    return errs


def main():
    lang = sys.argv[1]
    only = sys.argv[2] if len(sys.argv) > 2 else None
    base = os.path.join(ROOT, "i18n", lang, "summaries")
    total, bad = 0, 0
    for tr in sorted(glob.glob(os.path.join(base, "*", "*.md"))):
        slug = os.path.basename(os.path.dirname(tr))
        if only and slug != only:
            continue
        vi = os.path.join(ROOT, "summaries", slug, os.path.basename(tr))
        if not os.path.exists(vi):
            print(f"✗ {slug}/{os.path.basename(tr)}: không có file tiếng Việt tương ứng")
            bad += 1
            continue
        total += 1
        errs = check_file(vi, tr, lang)
        if errs:
            bad += 1
            print(f"✗ {slug}/{os.path.basename(tr)}: {len(errs)} lỗi")
            for e in errs[:12]:
                print("   ", e)
        else:
            print(f"✓ {slug}/{os.path.basename(tr)}")
    # file tiếng Việt chưa có bản dịch
    if only:
        miss = [p for p in sorted(glob.glob(os.path.join(ROOT, "summaries", only, "*.md")))
                if not os.path.exists(os.path.join(base, only, os.path.basename(p)))]
        for p in miss:
            print(f"… chưa dịch: {only}/{os.path.basename(p)}")
    print(f"{total} file đã kiểm, {bad} file có lỗi")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
