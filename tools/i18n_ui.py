#!/usr/bin/env python3
"""Dịch giao diện app theo từng câu chữ, không sửa cấu trúc mẫu app.

  python3 tools/i18n_ui.py extract nl   -> cập nhật i18n/nl/data/ui.json (thêm câu mới, giữ câu đã dịch)
  apply_ui(tpl, path, lang)             -> mẫu app đã thay chữ + danh sách câu còn thiếu

Tách 3 loại chữ: chữ giữa các thẻ HTML, giá trị thuộc tính (placeholder, title, aria-label, alt),
và chuỗi trong mã JavaScript ("…" hoặc '…'). Bỏ qua chú thích và biểu thức chính quy.
Chỉ nhận câu có chữ tiếng Việt (có dấu) hoặc nằm trong danh sách ASCII_VI bên dưới.
"""
import json, os, re, sys

VI = re.compile(r"[à-ỹÀ-ỸđĐ]")
# câu tiếng Việt không có dấu (hoặc viết tắt) vẫn phải dịch
ASCII_VI = {"Ho", " · tr. ", ", tr. ", " <small>· tr. ", "tr. ", "Thu gọn ▲"}
ATTRS = ("placeholder", "title", "aria-label", "alt", "content")


def _is_vi(s):
    return bool(VI.search(s)) or s in ASCII_VI


def tokens(tpl):
    """(đầu, cuối, nội dung) của mọi câu chữ có thể dịch."""
    out = []
    pos = 0
    for m in re.finditer(r"(<script\b[^>]*>)(.*?)(</script>)|(<style\b[^>]*>)(.*?)(</style>)", tpl, re.S):
        out += _html_tokens(tpl, pos, m.start())
        if m.group(1):
            out += _js_tokens(tpl, m.start(2), m.end(2))
        pos = m.end()
    out += _html_tokens(tpl, pos, len(tpl))
    return [t for t in out if _is_vi(t[2])]


def _html_tokens(tpl, a, b):
    res = []
    seg = tpl[a:b]
    for m in re.finditer(r">([^<>]+)<", seg):
        txt = m.group(1)
        if txt.strip():
            lead = len(txt) - len(txt.lstrip())
            core = txt.strip()
            s = a + m.start(1) + lead
            res.append((s, s + len(core), core))
    for m in re.finditer(r"\b(%s)=\"([^\"]*)\"" % "|".join(ATTRS), seg):
        if m.group(2):
            res.append((a + m.start(2), a + m.end(2), m.group(2)))
    return res


def _js_tokens(tpl, a, b):
    res = []
    i = a
    prev = ""                                   # ký tự có nghĩa gần nhất (để đoán biểu thức chính quy)
    while i < b:
        c = tpl[i]
        if c == "/" and tpl[i + 1:i + 2] == "/":
            i = tpl.find("\n", i)
            i = b if i < 0 else i
            continue
        if c == "/" and tpl[i + 1:i + 2] == "*":
            i = tpl.find("*/", i) + 2
            continue
        if c == "/" and (prev in "(,=:[!&|?{};+" or prev == "" or tpl[max(a, i - 7):i].rstrip().endswith("return")):
            j, cls = i + 1, False                # biểu thức chính quy: bỏ qua
            while j < b:
                if tpl[j] == "\\":
                    j += 2
                    continue
                if tpl[j] == "[":
                    cls = True
                elif tpl[j] == "]":
                    cls = False
                elif tpl[j] == "/" and not cls:
                    break
                j += 1
            i = j + 1
            prev = "/"
            continue
        if c in "\"'`":
            j = i + 1
            while j < b and tpl[j] != c:
                j += 2 if tpl[j] == "\\" else 1
            res.append((i + 1, j, tpl[i + 1:j]))
            i = j + 1
            prev = c
            continue
        if not c.isspace():
            prev = c
        i += 1
    return res


def extract(tpl):
    seen, lst = set(), []
    for _, _, t in tokens(tpl):
        if t not in seen:
            seen.add(t)
            lst.append(t)
    return lst


def apply_ui(tpl, path, lang):
    data = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {"pairs": []}
    mp = {a: b for a, b in data["pairs"] if b}
    left, parts, pos = [], [], 0
    for s, e, t in sorted(tokens(tpl)):
        if s < pos:
            continue
        parts.append(tpl[pos:s])
        if t in mp:
            parts.append(mp[t])
        else:
            parts.append(t)
            left.append(t)
        pos = e
    parts.append(tpl[pos:])
    out = "".join(parts).replace('<html lang="vi">', '<html lang="%s">' % lang, 1)
    return out, left


if __name__ == "__main__":
    cmd, lang = sys.argv[1], sys.argv[2]
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    tpl = open(os.path.join(root, "app", "app.tpl.html"), encoding="utf-8").read()
    path = os.path.join(root, "i18n", lang, "data", "ui.json")
    old = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {"pairs": []}
    have = {a: b for a, b in old["pairs"]}
    lst = extract(tpl)
    pairs = [[t, have.get(t, "")] for t in lst]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump({"_doc": "Câu chữ giao diện: [tiếng Việt, bản dịch]. Để trống = chưa dịch (app giữ tiếng Việt).",
               "pairs": pairs}, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(len(pairs), "câu;", sum(1 for p in pairs if not p[1]), "câu chưa dịch")
