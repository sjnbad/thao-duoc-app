#!/usr/bin/env python3
"""Dựng bản tiếng Anh cho 3 file bảng hồ sơ an toàn của Tisserand (06a, 06b, 06c).

399 dòng tinh dầu dùng đi dùng lại khoảng 330 đoạn chữ, nên dịch theo bảng đoạn rồi ghép.
Tên tinh dầu: bản Việt viết "Tên Việt — English", bản tiếng Anh chỉ giữ phần tiếng Anh.
Chạy xong phải kiểm bằng: python3 tools/check_i18n.py en tisserand
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# đoạn dài thay trước đoạn ngắn
T = {
    # nhãn
    "tinh dầu nhiều 1,8-cineol có thể gây rối loạn thần kinh trung ương và hô hấp ở trẻ nhỏ":
        "an oil high in 1,8-cineole can disturb the central nervous system and breathing in young children",
    "có thể gây độc khi ra nắng": "may be phototoxic",
    "có thể tăng tiết mật": "may increase bile flow",
    "tắc mật": "blocked bile ducts",
    "Nguy cơ:": "Risks:",
    "Chống chỉ định (mọi đường dùng):": "Contraindications (all routes):",
    "Chống chỉ định (ngoài da):": "Contraindications (skin):",
    "Chống chỉ định (đường uống):": "Contraindications (oral):",
    "Chống chỉ định (loại 1,8-cineol):": "Contraindications (the 1,8-cineole type):",
    "Chống chỉ định:": "Contraindications:",
    "Thận trọng (đường uống):": "Cautions (oral):",
    "Thận trọng (ngoài da):": "Cautions (skin):",
    "Thận trọng (mọi đường dùng):": "Cautions (all routes):",
    "Thận trọng:": "Cautions:",
    "Mức tối đa trên da (theo hàm lượng methyleugenol):": "Maximum on the skin (by methyleugenol content):",
    "Mức tối đa trên da (theo hàm lượng estragole):": "Maximum on the skin (by estragole content):",
    "Mức tối đa trên da (theo hàm lượng carcinogen):": "Maximum on the skin (by carcinogen content):",
    "Mức tối đa trên da (theo hàm lượng eugenol):": "Maximum on the skin (by eugenol content):",
    "Mức tối đa trên da (theo hàm lượng safrole):": "Maximum on the skin (by safrole content):",
    "Mức tối đa trên da (theo hàm lượng geraniol):": "Maximum on the skin (by geraniol content):",
    "Mức tối đa trên da (theo dị ứng da):": "Maximum on the skin (for skin allergy):",
    "Mức tối đa trên da khi mang thai, cho con bú:": "Maximum on the skin in pregnancy and breastfeeding:",
    "Mức tối đa trên da (loại Đông Ấn):": "Maximum on the skin (East Indian type):",
    "Mức tối đa trên da (loại Tây Ấn):": "Maximum on the skin (West Indian type):",
    "Mức tối đa trên da (loại Ấn Độ):": "Maximum on the skin (Indian type):",
    "Mức tối đa trên da (loại Java, Trung Quốc, Brazil, Mexico):":
        "Maximum on the skin (Java, Chinese, Brazilian and Mexican types):",
    "Mức tối đa trên da (cascarilla Bahamas):": "Maximum on the skin (Bahamian cascarilla):",
    "Mức tối đa trên da (winter savory oil):": "Maximum on the skin (winter savory oil):",
    "Mức tối đa trên da (summer savory oil):": "Maximum on the skin (summer savory oil):",
    "Mức tối đa trên da :": "Maximum on the skin:",
    "Mức tối đa trên da:": "Maximum on the skin:",
    "Mức tối đa:": "Maximum:",
    "trên da 16,5%": "on the skin 16.5%",
    # nhóm chống đông
    "đang dùng thuốc chống đông, sắp hoặc vừa đại phẫu, loét dạ dày, máu khó đông và các rối loạn chảy máu khác (xem nhóm \"chống đông\")":
        "taking anticoagulants, major surgery coming up or just past, a stomach ulcer, haemophilia or another bleeding disorder (see the \"anticoagulant\" group)",
    "đang dùng thuốc chống đông, sắp hoặc vừa đại phẫu, máu khó đông và các rối loạn chảy máu khác (xem nhóm \"chống đông\")":
        "taking anticoagulants, major surgery coming up or just past, haemophilia or another bleeding disorder (see the \"anticoagulant\" group)",
    "đang dùng thuốc chống đông, sắp hoặc vừa đại phẫu, máu khó đông và các rối loạn chảy máu khác":
        "taking anticoagulants, major surgery coming up or just past, haemophilia or another bleeding disorder",
    "huyết áp thấp, đang dùng thuốc chống đông": "low blood pressure, taking anticoagulants",
    "đang dùng thuốc tiểu đường, đang dùng thuốc chống đông": "taking diabetes medicine, taking anticoagulants",
    # nguy cơ
    "có khả năng gây ung thư (do chứa estragole, safrole và methyleugenol)":
        "possibly carcinogenic (estragole, safrole and methyleugenol)",
    "có khả năng gây ung thư (do chứa estragole và methyleugenol)":
        "possibly carcinogenic (estragole and methyleugenol)",
    "có khả năng gây ung thư (do chứa safrole và methyleugenol)":
        "possibly carcinogenic (safrole and methyleugenol)",
    "có khả năng gây ung thư (do chứa estragole và safrole)": "possibly carcinogenic (estragole and safrole)",
    "có khả năng gây ung thư (do chứa methyleugenol)": "possibly carcinogenic (methyleugenol)",
    "có khả năng gây ung thư (do chứa estragole)": "possibly carcinogenic (estragole)",
    "có khả năng gây ung thư (do chứa safrole)": "possibly carcinogenic (safrole)",
    "có khả năng gây ung thư (do chứa b-asarone)": "possibly carcinogenic (b-asarone)",
    "có khả năng gây ung thư (do chứa a-asarone)": "possibly carcinogenic (a-asarone)",
    "có khả năng gây ung thư, (do chứa benzo[a]pyren)": "possibly carcinogenic (benzo[a]pyrene)",
    "có khả năng gây ung thư": "possibly carcinogenic",
    "unrectified oils may be gây ung thư": "unrectified oils may be carcinogenic",
    "gây ung thư": "carcinogenic",
    "có thể chứa estragole và methyleugenol": "may contain estragole and methyleugenol",
    "có thể chứa safrole và methyleugenol": "may contain safrole and methyleugenol",
    "có thể chứa methyleugenol": "may contain methyleugenol",
    "có thể chứa estragole": "may contain estragole",
    "có thể chứa safrole": "may contain safrole",
    "có thể chứa isoeugenol": "may contain isoeugenol",
    "có thể chứa ascaridole": "may contain ascaridole",
    "có thể chứa benzyl cyanide": "may contain benzyl cyanide",
    "có chứa benzyl cyanide": "contains benzyl cyanide",
    "có chứa estragole": "contains estragole",
    "có chứa coumarin": "contains coumarin",
    "gây dị ứng da khi bị oxy hóa": "causes skin allergy once oxidised",
    "tránh dùng tinh dầu đã cũ hoặc bị oxy hóa": "do not use old or oxidised oil",
    "tương tác thuốc có thể ức chế đông máu": "drug interactions; may inhibit blood clotting",
    "tương tác thuốc": "drug interactions",
    "có thể ức chế đông máu kích ứng da (nguy cơ thấp)":
        "may inhibit blood clotting; skin irritation (low risk)",
    "có thể ức chế đông máu": "may inhibit blood clotting",
    "ức chế đông máu": "inhibits blood clotting",
    "dị ứng da (nguy cơ cao)": "skin allergy (high risk)",
    "dị ứng da (nguy cơ trung bình)": "skin allergy (moderate risk)",
    "dị ứng da (nguy cơ thấp)": "skin allergy (low risk)",
    "có thể gây dị ứng da": "may cause skin allergy",
    "một số dầu lá nguyệt quế có thể gây dị ứng da": "some laurel leaf oils may cause skin allergy",
    "dị ứng da": "skin allergy",
    "kích ứng da (nguy cơ cao)": "skin irritation (high risk)",
    "kích ứng da (nguy cơ trung bình)": "skin irritation (moderate risk)",
    "kích ứng da (nguy cơ thấp)": "skin irritation (low risk)",
    "có thể kích ứng da": "may irritate the skin",
    "kích ứng da": "skin irritation",
    "kích ứng niêm mạc (nguy cơ cao)": "mucous membrane irritation (high risk)",
    "kích ứng niêm mạc (nguy cơ trung bình)": "mucous membrane irritation (moderate risk)",
    "kích ứng niêm mạc (nguy cơ thấp)": "mucous membrane irritation (low risk)",
    "kích ứng hoặc dị ứng da và niêm mạc (nguy cơ thấp – trung bình)":
        "irritation or allergy of skin and mucous membrane (low to moderate risk)",
    "kích ứng hoặc dị ứng da (nguy cơ cao)": "skin irritation or allergy (high risk)",
    "kích ứng hoặc dị ứng da (nguy cơ trung bình)": "skin irritation or allergy (moderate risk)",
    "hiếm khi nhưng đã từng gây phản ứng da": "rare, but skin reactions have been reported",
    "gây độc khi ra nắng (nguy cơ cao)": "phototoxic (high risk)",
    "gây độc khi ra nắng (nguy cơ trung bình)": "phototoxic (moderate risk)",
    "gây độc khi ra nắng (nguy cơ thấp)": "phototoxic (low risk)",
    "gây độc khi ra nắng": "phototoxic",
    "có thể gây ung thư da khi ra nắng": "may cause skin cancer with sun exposure",
    "chưa được thử về độc tính ánh sáng": "not tested for phototoxicity",
    "có thể độc thần kinh (do chứa camphor và thujone)": "may be neurotoxic (camphor and thujone)",
    "có thể độc thần kinh (do chứa camphor)": "may be neurotoxic (camphor)",
    "có thể độc thần kinh (do chứa long não)": "may be neurotoxic (camphor)",
    "có thể độc thần kinh (do chứa thujone) dị ứng da (nguy cơ thấp)":
        "may be neurotoxic (thujone); skin allergy (low risk)",
    "có thể độc thần kinh (do chứa thujone)": "may be neurotoxic (thujone)",
    "độc thần kinh mức trung bình (do chứa long não)": "moderately neurotoxic (camphor)",
    "hơi độc thần kinh": "mildly neurotoxic",
    "độc thần kinh": "neurotoxic",
    "có thể độc cho thai (do chứa b-elemene và furanodiene)":
        "may be toxic to the unborn child (b-elemene and furanodiene)",
    "có thể độc cho thai (do chứa b-elemenevà b-eudesmol)":
        "may be toxic to the unborn child (b-elemene and b-eudesmol)",
    "có thể độc cho thai (do chứa b-eudesmol)": "may be toxic to the unborn child (b-eudesmol)",
    "độc cho thai (do chứa thymoquinone)": "toxic to the unborn child (thymoquinone)",
    "độc cho thai (do chứa costunolide và dehydrocostus lactone)":
        "toxic to the unborn child (costunolide and dehydrocostus lactone)",
    "có thể gây dị tật thai": "may cause birth defects",
    "liều cao có thể gây dị tật thai": "high doses may cause birth defects",
    "có thể ảnh hưởng thai kỳ": "may affect pregnancy",
    "có thể gây sảy thai": "may cause miscarriage",
    "độc cho phôi thai": "toxic to the embryo",
    "có thể độc cho sinh sản": "may be toxic to reproduction",
    "ảnh hưởng hormon sinh sản": "affects reproductive hormones",
    "độc gan (nguy cơ thấp)": "liver toxicity (low risk)",
    "độc gan": "liver toxicity",
    "độc thận": "kidney toxicity",
    "giả định độc mức trung bình (do chứa benzyl cyanide)":
        "presumed moderately toxic (benzyl cyanide)",
    "độc mức trung bình": "moderately toxic",
    "độc (mức trung bình)": "toxic (moderate)",
    "độc tính": "toxicity",
    "dùng thận trọng vì độc tính chưa rõ": "use with care, the toxicity is not established",
    "có thể tác động tâm thần khi liều cao": "may affect the mind at high doses",
    "có thể tác động tâm thần": "may affect the mind",
    "một số loại tía tô có thể độc cho phổi": "some perilla oils may be toxic to the lungs",
    "hít lâu dài có thể gây hen": "breathing it in over long spells may cause asthma",
    "nhiều hợp chất lưu huỳnh nên có thể gây dị ứng hoặc kích ứng":
        "rich in sulfur compounds, so it may cause allergy or irritation",
    "có thể gây tác dụng phụ khó chịu ở một số phụ nữ":
        "may cause unpleasant side effects in some women",
    # chống chỉ định / thận trọng
    "không dùng, cả uống lẫn bôi ngoài": "do not use, either internally or on the skin",
    "không được uống": "do not take internally",
    "unrectified oils should not be used": "unrectified oils should not be used",
    "không dùng trên da": "do not use on the skin",
    "không dùng trên niêm mạc": "do not use on mucous membranes",
    "không dùng cho trẻ em dưới mọi hình thức": "not for children in any form",
    "không dùng cho người nhạy cảm salicylate (thường gặp ở trẻ tăng động giảm chú ý)":
        "not for anyone sensitive to salicylates (common in children with ADHD)",
    "không bôi lên hoặc gần mặt trẻ sơ sinh, trẻ nhỏ dưới 10 tuổi":
        "do not apply on or near the face of a baby or a child under 10",
    "không bôi lên hoặc gần mặt trẻ sơ sinh, trẻ nhỏ":
        "do not apply on or near the face of a baby or young child",
    "nếu bôi vượt mức tối đa, không để da ra nắng hoặc tắm nắng nhân tạo trong 12 giờ":
        "if you go over the maximum, keep the skin out of the sun and off sunbeds for 12 hours",
    "da quá nhạy cảm, da đang bệnh hoặc tổn thương, trẻ dưới 2 tuổi":
        "hypersensitive, diseased or damaged skin, and children under 2",
    "thận trọng khi bôi da và niêm mạc, nhất là da quá nhạy cảm, đang bệnh hoặc tổn thương":
        "take care on skin and mucous membrane, hypersensitive, diseased or damaged skin above all",
    "thận trọng khi bôi da, nhất là da quá nhạy cảm, đang bệnh hoặc tổn thương":
        "take care on the skin, hypersensitive, diseased or damaged skin above all",
    "mang thai, cho con bú, lạc nội mạc tử cung, ung thư phụ thuộc estrogen, trẻ dưới 5 tuổi":
        "pregnancy, breastfeeding, endometriosis, estrogen-dependent cancer, children under 5",
    "mang thai, cho con bú, trẻ dưới 2 tuổi": "pregnancy, breastfeeding, children under 2",
    "mang thai và cho con bú": "pregnancy and breastfeeding",
    "mang thai, cho con bú": "pregnancy, breastfeeding",
    "đang dùng progesteron, mang thai, cho con bú, trẻ chưa dậy thì":
        "taking progesterone, pregnancy, breastfeeding, children before puberty",
    "thuốc chuyển hóa qua enzym CYP1A2, CYP2C9 or CYP3A4":
        "medicines metabolised by CYP1A2, CYP2C9 or CYP3A4",
    "thuốc chuyển hóa qua enzym CYP1A2 or CYP3A4": "medicines metabolised by CYP1A2 or CYP3A4",
    "thuốc chuyển hóa qua enzym CYP2B6, mang thai": "medicines metabolised by CYP2B6, pregnancy",
    "thuốc chuyển hóa qua enzym CYP2B6": "medicines metabolised by CYP2B6",
    "thuốc chuyển hóa qua enzym CYP2D6, liệu pháp thay thế estrogen, thuốc tránh thai":
        "medicines metabolised by CYP2D6, estrogen replacement therapy, the contraceptive pill",
    "thuốc chuyển hóa qua enzym CYP2D6": "medicines metabolised by CYP2D6",
    "thuốc chuyển hóa qua enzym CYP2E1": "medicines metabolised by CYP2E1",
    "huyết áp thấp, thuốc chuyển hóa qua enzym CYP2D6":
        "low blood pressure, medicines metabolised by CYP2D6",
    "có thể tương tác với pethidin, thuốc chống trầm cảm nhóm IMAO hoặc SSRI":
        "may interact with pethidine and with MAOI or SSRI antidepressants",
    "có thể tương tác với thuốc chống trầm cảm IMAO hoặc SSRI":
        "may interact with MAOI or SSRI antidepressants",
    "đang dùng thuốc tiểu đường, thuốc chuyển hóa qua enzym CYP2B6, mang thai":
        "taking diabetes medicine, medicines metabolised by CYP2B6, pregnancy",
    "đang dùng thuốc tiểu đường, thuốc chuyển hóa qua enzym CYP2B6":
        "taking diabetes medicine, medicines metabolised by CYP2B6",
    "đang dùng thuốc tiểu đường": "taking diabetes medicine",
    "thuốc lợi tiểu, suy thận, bệnh gây phù": "diuretics, kidney failure, conditions causing oedema",
    "trào ngược dạ dày – thực quản": "acid reflux",
    "rung tim, thiếu men G6PD": "atrial fibrillation, G6PD deficiency",
    "huyết áp thấp": "low blood pressure",
    "dùng đường uống": "taken internally",
    "chưa ghi nhận": "none on record",
    # linh tinh
    "không giới hạn theo luật": "no legal limit",
    "không giới hạn": "no limit",
    "(để tránh độc tính ánh sáng)": "(to avoid phototoxicity)",
    "(for độc tính ánh sáng)": "(for phototoxicity)",
    "(theo IFRA)": "(per IFRA)",
    "loại β-thujone 0,4% (không có liều uống an toàn)":
        "the β-thujone type 0.4% (no safe oral dose)",
    "loại β-thujone/(Z)-epoxy-ocimene": "the β-thujone/(Z)-epoxy-ocimene type",
    "loại (Z)-epoxy-ocimene": "the (Z)-epoxy-ocimene type",
    "loại sabinyl acetate": "the sabinyl acetate type",
    "loại long não": "the camphor type",
    "loại α-pinene": "the α-pinene type",
    "loại verbenone": "the verbenone type",
    "*Tinh dầu:*": "*Essential oil:*",
    "*Absolute:*": "*Absolute:*",
}

# những dòng không phải bảng: dịch tay
LINES = {
 "# Chương 13 — Hồ sơ an toàn của từng loại tinh dầu":
   "# Chapter 13 — The safety profile of each oil",
 "*Bảng dưới đây tóm tắt phần \"Tóm tắt an toàn\" của gần 400 loại tinh dầu và absolute trong sách: **nguy cơ**, **chống chỉ định**, **thận trọng** và **mức tối đa nên dùng trên da** (tính theo % tinh dầu trong sản phẩm bôi). Khi sách ghi nhiều mức, app ghi mức của Tisserand & Young trước, mức của Liên minh châu Âu (EU) và Hiệp hội Hương liệu Quốc tế (IFRA) trong ngoặc. Tên tinh dầu ghi tiếng Việt (nếu có) kèm tên tiếng Anh.*":
   "*The table below summarises the \"safety summary\" for the nearly 400 essential oils and absolutes in the book: the **risks**, the **contraindications**, the **cautions** and the **maximum level on the skin** (as a % of essential oil in whatever goes on the skin). Where the book gives several figures, the app puts Tisserand & Young's first, with the European Union (EU) and International Fragrance Association (IFRA) levels in brackets.*",
 '*Cách đọc nhanh: "chưa ghi nhận" nghĩa là sách không tìm thấy nguy cơ đáng kể khi dùng đúng cách. "Không được uống", "không dùng, cả uống lẫn bôi ngoài" là những cảnh báo nghiêm trọng nhất. Nhóm "chống đông" gồm: đang dùng thuốc chống đông (aspirin, heparin, warfarin…), máu khó đông, loét dạ dày, chảy máu trong, bệnh gan thận nặng, bệnh võng mạc do tăng huyết áp hoặc tiểu đường, giảm tiểu cầu, viêm mạch, cho con bú, trong vòng 1 tuần trước hoặc sau đại phẫu hay sinh nở.*':
   '*How to read it quickly: "none on record" means the book found no significant risk when it is used properly. "Do not take internally" and "do not use, either internally or on the skin" are the most serious warnings of all. The "anticoagulant" group means: taking an anticoagulant (aspirin, heparin, warfarin…), haemophilia, a stomach ulcer, internal bleeding, serious liver or kidney disease, retinopathy from high blood pressure or diabetes, a low platelet count, vasculitis, breastfeeding, and the 1 week before or after major surgery or childbirth.*',
 "*[Ghi chú của app: các mức tối đa trên da áp dụng cho người lớn; trẻ em, người già, da bệnh cần mức thấp hơn nhiều (xem chương 4). Sách này viết cho người hành nghề — việc **uống tinh dầu** chỉ nên làm khi có người được phép kê đơn hướng dẫn.]*":
   "*[App note: these skin maximums are for adults; children, older people and diseased skin need far lower levels (see chapter 4). This book is written for practitioners — **swallowing an essential oil** is only for someone guided by a person licensed to prescribe.]*",
}


def tr_body(s):
    for a in sorted(T, key=len, reverse=True):
        s = s.replace(a, T[a])
    # dấu thập phân kiểu Mỹ
    s = re.sub(r"(\d),(\d)", r"\1.\2", s)
    return s


def tr_name(n):
    """Bản Việt: "Tên Việt (chú thích) — English name" -> giữ phần tiếng Anh."""
    if "—" in n:
        n = n.split("—")[-1].strip()
    return n


def main():
    for f in ("06a", "06b", "06c"):
        src = os.path.join(ROOT, "summaries", "tisserand", f + ".md")
        dst = os.path.join(ROOT, "i18n", "en", "summaries", "tisserand", f + ".md")
        out = []
        for ln in open(src, encoding="utf-8").read().split("\n"):
            m = re.match(r"^(- \*\*)(.+?)(:\*\*\s*)(.*)$", ln)
            if m:
                out.append(m.group(1) + tr_name(m.group(2)) + m.group(3) + tr_body(m.group(4)))
            elif ln in LINES:
                out.append(LINES[ln])
            elif ln.startswith("## Vần "):
                out.append(ln.replace("## Vần ", "## ").replace("— tr. ", "— p. "))
            else:
                out.append(tr_body(ln))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, "w", encoding="utf-8").write("\n".join(out))
        print("đã dựng", dst)


if __name__ == "__main__":
    main()
