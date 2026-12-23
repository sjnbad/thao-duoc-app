#!/usr/bin/env python3
"""Thống nhất chính tả và từ ngữ kiểu Mỹ cho bản tiếng Anh (chạy lại bao nhiêu lần cũng được).

  python3 tools/en_us.py        -> sửa i18n/en/summaries/**/*.md và quick/guide/oils.json
Không đụng tới từ điển tìm kiếm (lexicon.json, oil_search.json): ở đó giữ cả hai cách viết.
"""
import glob, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = [
 ("nappy rash", "diaper rash"), ("nappies", "diapers"), ("nappy", "diaper"), ("threadworms?", "pinworms"),
 ("flannels", "washcloths"), ("flannel", "washcloth"), ("hot flushes", "hot flashes"), ("hot flush", "hot flash"),
 ("aubergines", "eggplants"), ("aubergine", "eggplant"), ("courgettes", "zucchini"), ("courgette", "zucchini"),
 ("cornflour", "cornstarch"), ("bicarbonate of soda", "baking soda"),
 ("anti-ageing", "anti-aging"), ("ageing", "aging"), ("litres", "liters"), ("litre", "liter"),
 ("fizzy drinks", "soda"), ("fizzy drink", "soda"), ("tinned", "canned"), ("rapeseed", "canola"),
 ("glycerine", "glycerin"), ("physiotherapists?", "physical therapist"), ("physiotherapy", "physical therapy"),
 ("beetroots?", "beets"), ("recognis", "recogniz"), ("moisturis", "moisturiz"), ("sensitis", "sensitiz"),
 ("oxidis", "oxidiz"), ("sterilis", "steriliz"), ("neutralis", "neutraliz"), ("organisation", "organization"),
 ("organis(e|ed|es|ing)", r"organiz\1"), ("energis", "energiz"), ("deodoris", "deodoriz"), ("summaris", "summariz"),
 ("stabilis", "stabiliz"), ("minimis", "minimiz"), ("specialis(e|ed|es|ing)\\b", r"specializ\1"), ("normalis", "normaliz"), ("stimulis", "stimuliz"),
 ("crystallis", "crystalliz"), ("analysed", "analyzed"), ("paralysed", "paralyzed"), ("greyish", "grayish"), ("greying", "graying"), ("grey", "gray"),
 ("colour", "color"), ("flavour", "flavor"), ("odour", "odor"), ("tumour", "tumor"), ("neighbour", "neighbor"), ("favourite", "favorite"),
 ("mould", "mold"), ("fibre", "fiber"), ("oestr", "estr"), ("gynaec", "gynec"), ("haem", "hem"), ("anaem", "anem"), ("oedema", "edema"),
 ("sceptic", "skeptic"), ("sulph", "sulf"), ("aluminium", "aluminum"), ("liquorice", "licorice"), ("chillies", "chilies"), ("chilli", "chili"),
 ("cling film", "plastic wrap"), ("cotton wool", "cotton"), ("cotton buds?", "cotton swab"), ("icing sugar", "powdered sugar"),
 ("self-raising", "self-rising"), ("minced", "ground"), ("prawns", "shrimp"), ("washing-up liquid", "dish soap"),
 ("pass(ing)? water", lambda m: "urinating" if m.group(1) else "urinate"), ("wholemeal", "whole-wheat"),
 ("centre", "center"), ("metres", "meters"), ("metre", "meter"), ("apnoea", "apnea"), ("diarrhoea", "diarrhea"),
 ("programme", "program"), ("practise", "practice"), ("paediatric", "pediatric"), ("orthopaedic", "orthopedic"), ("leucorrhoea", "leukorrhea"),
 ("tyres?", "tire"), ("the fridge", "the refrigerator"), ("dummy", "pacifier"), ("cough mixture", "cough syrup"),
]
RX = [(re.compile(r"\b(?:%s)" % a if a[0] != "(" else r"\b" + a, re.I), b) for a, b in W]
def fix(s):
    for rx, b in RX:
        def rep(m, b=b):
            t = b(m) if callable(b) else m.expand(b)
            return t[0].upper() + t[1:] if m.group(0)[0].isupper() else t
        s = rx.sub(rep, s)
    return s
if __name__ == "__main__":
    n = 0
    fs = glob.glob(ROOT + "/i18n/en/summaries/**/*.md", recursive=True) + [ROOT + "/i18n/en/data/%s.json" % x for x in ("quick", "guide", "oils")]
    for f in fs:
        a = open(f, encoding="utf8").read(); b = fix(a)
        if a != b: open(f, "w", encoding="utf8").write(b); n += 1
    print("đã sửa", n, "file")
