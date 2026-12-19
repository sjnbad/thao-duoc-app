#!/usr/bin/env python3
"""Dựng i18n/en/data/oils.json từ dữ liệu tinh dầu bản tiếng Việt.

Các trường u/c/h/k/a/d gồm những đoạn ngắn lặp đi lặp lại, nên dịch theo bảng đoạn
(456 đoạn) rồi ghép lại, giữ nguyên dấu phân cách, thẻ HTML và nhãn trong ngoặc vuông.
Đoạn nào chưa có trong bảng thì in ra để bổ sung.

  python3 tools/mk_en_oils.py            # ghi file
  python3 tools/mk_en_oils.py --check    # chỉ báo đoạn còn thiếu
"""
import base64, json, os, re, sys, zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEY = b"thao-duoc/books-of-healing/2026"

# giữ nguyên, không cắt theo dấu phẩy / dấu chấm
PROTECT = ["H. pylori", "1,8-cineol", "8-cineol", "North American Herb & Spice"]

T = {
    # ---------- nhãn trong ngoặc vuông ----------
    "[tránh thai kỳ]": "[avoid in pregnancy]",
    "[tránh cho con bú]": "[avoid when breastfeeding]",
    "[thử da]": "[patch test]",
    "[nhiều thuốc]": "[interacts with medicines]",
    "[nhạy nắng]": "[photosensitive]",
    # ---------- u: công dụng ----------
    "bong gân": "sprains", "buồn nôn": "nausea", "bầm": "bruises", "bầm tím": "bruises",
    "bệnh da": "skin conditions", "bệnh da do stress": "stress-related skin conditions",
    "bệnh da do thần kinh": "nerve-related skin conditions", "bệnh da viêm": "inflamed skin conditions",
    "bệnh da viêm hoặc nhiễm khuẩn": "inflamed or infected skin conditions",
    "bệnh da đầu": "scalp conditions", "bệnh do stress": "stress-related complaints",
    "bệnh gan": "liver complaints", "bệnh lợi": "gum problems",
    "bệnh phế quản do stress": "stress-related bronchial trouble",
    "bỏng": "burns", "bốc hỏa": "hot flashes", "bồi bổ": "restorative tonic", "bồn chồn": "restlessness",
    "bổ": "tonic", "bổ tuần hoàn": "circulation tonic",
    "candida": "candida", "chai sần": "calluses", "chuột rút": "cramp", "chuột rút chân": "leg cramp",
    "chuột rút cơ": "muscle cramp", "chuột rút dạ dày": "stomach cramp", "chuột rút ruột": "intestinal cramp",
    "chuột rút và co thắt cơ": "muscle cramp and spasm",
    "chàm": "eczema", "chàm và vảy nến do căng thẳng": "stress-related eczema and psoriasis",
    "chán nản": "low spirits", "chán ăn": "poor appetite", "cháy nắng": "sunburn",
    "chân không yên": "restless legs", "chân lạnh tê": "cold numb feet", "chân nặng": "heavy legs",
    "chân nặng mỏi": "heavy tired legs", "chân nặng đau": "heavy aching legs",
    "chăm sóc da": "skin care", "chướng bụng": "a distended belly", "chấn thương": "injuries",
    "chấn thương cơ": "muscle injuries", "chấn thương dây chằng và gân": "ligament and tendon injuries",
    "chấy": "head lice", "chấy rận": "lice", "chống viêm": "inflammation",
    "co thắt": "spasm", "co thắt bụng": "abdominal spasm", "co thắt cơ": "muscle spasm",
    "co thắt cơ nhẹ": "mild muscle spasm", "co thắt dạ dày": "stomach spasm",
    "co thắt dạ dày do căng thẳng": "stress-related stomach spasm",
    "co thắt dạ dày ruột": "spasm of the stomach and gut", "co thắt phế quản": "bronchial spasm",
    "co thắt ruột": "intestinal spasm", "co thắt thần kinh và cơ": "nervous and muscular spasm",
    "co thắt tử cung": "uterine cramp", "co thắt và đau cơ": "muscle spasm and pain",
    "cáu kỉnh": "irritability", "cô đơn": "loneliness", "côn trùng cắn": "insect bites",
    "côn trùng đốt": "insect stings", "cúm": "flu", "căng cơ": "muscle tension",
    "căng thẳng": "tension", "căng thẳng thần kinh": "nervous tension",
    "căng thẳng thể chất": "physical tension", "cơ tập quá sức": "overworked muscles",
    "cước": "chilblains", "cảm": "colds", "cảm lạnh": "colds", "cầm máu": "stopping bleeding",
    "cứng khớp": "stiff joints", "cứng người": "stiffness",
    "da có vấn đề": "problem skin", "da có vấn đề (mụn": "problem skin (acne",
    "da kích ứng": "irritated skin", "da lão hóa": "ageing skin", "da lão hóa sớm": "prematurely ageing skin",
    "da mất nước": "dehydrated skin", "da viêm": "inflamed skin", "da đau rát": "sore skin",
    "dưỡng bệnh": "convalescence", "dưỡng bệnh sau nhiễm virus": "convalescence after a viral illness",
    "dạ dày căng thẳng": "a nervous stomach", "ghẻ": "scabies", "giun ruột": "intestinal worms",
    "giãn cơ": "muscle relaxation", "giãn tĩnh mạch": "varicose veins", "giảm ham muốn": "low libido",
    "giảm đau": "pain relief", "giữ nước": "fluid retention", "gout": "gout", "gàu": "dandruff",
    "gãy xương": "bone fractures", "hen": "asthma", "hen do căng thẳng": "stress-related asthma",
    "hen do stress": "stress-related asthma", "hen do thần kinh": "nervous asthma",
    "hiếm muộn": "infertility", "ho": "coughs", "ho có đờm": "a productive cough", "ho khan": "a dry cough",
    "ho mạn": "a chronic cough", "hoảng loạn": "panic", "hô hấp": "the airways",
    "hắc lào": "ringworm", "hội chứng Raynaud": "Raynaud's syndrome",
    "khó bày tỏ": "difficulty speaking up", "khó bày tỏ cảm xúc": "difficulty expressing feelings",
    "khó chịu dạ dày": "an unsettled stomach", "khó thở": "breathlessness", "khó tiêu": "indigestion",
    "khó tiêu do căng thẳng": "stress-related indigestion",
    "không thư giãn được": "being unable to unwind", "khả năng sinh sản": "fertility",
    "khủng hoảng cảm xúc": "emotional crisis", "kinh không đều": "irregular periods",
    "kiệt sức": "exhaustion", "kiệt sức cảm xúc": "emotional exhaustion",
    "kiệt sức thần kinh": "nervous exhaustion",
    "kiệt sức thể chất và tinh thần": "physical and mental exhaustion",
    "kém tập trung": "poor concentration", "kích ứng da": "skin irritation",
    "kích ứng đường hô hấp": "irritated airways", "ký sinh trùng": "parasites",
    "ký sinh trùng da": "skin parasites", "lo âu": "anxiety", "lo âu do sợ hãi": "fear-driven anxiety",
    "lo âu thời mãn kinh": "anxiety around menopause", "lo âu trầm cảm": "anxious depression",
    "loét": "ulcers", "loét do nằm": "bed sores", "loét miệng": "mouth ulcers",
    "luôn mệt mỏi": "constant tiredness", "làm dịu": "soothing", "lão hóa sớm": "premature ageing",
    "lạc nội mạc tử cung": "endometriosis", "lợi tiểu": "a diuretic", "mãn kinh": "menopause",
    "mạt": "mites", "mất ngủ": "insomnia", "mất ngủ do stress": "stress-related insomnia",
    "mắt cá chân": "corns", "mề đay": "hives", "mệt": "tiredness", "mệt do stress": "stress-related tiredness",
    "mệt khi mãn kinh": "tiredness around menopause", "mệt mạn tính": "chronic tiredness",
    "mệt mỏi": "fatigue", "mệt mỏi thần kinh": "nervous fatigue",
    "mệt mỏi thể chất và tinh thần": "physical and mental fatigue", "mệt mỏi tinh thần": "mental fatigue",
    "mệt mỏi tinh thần và cảm xúc": "mental and emotional fatigue", "mọc răng": "teething",
    "mỏi cơ": "tired muscles", "mỏi và yếu cơ": "tired, weak muscles", "mụn": "acne",
    "mụn cóc": "warts", "mụn do stress": "stress-related acne", "mụn rộp": "cold sores",
    "nghiện việc": "workaholism", "nghẹt ngực": "chest congestion", "nghẹt phế quản": "bronchial congestion",
    "nghẹt xoang": "sinus congestion", "nghẹt đờm": "congestion with phlegm", "ngứa": "itching",
    "nhiều đờm": "heavy phlegm", "nhiễm khuẩn": "bacterial infections",
    "nhiễm khuẩn da": "bacterial skin infections",
    "nhiễm khuẩn da và da đầu": "bacterial infections of the skin and scalp",
    "nhiễm khuẩn và ký sinh trùng da": "bacterial and parasitic skin infections",
    "nhiễm khuẩn và nấm": "bacterial and fungal infections",
    "nhiễm khuẩn và virus da": "bacterial and viral skin infections",
    "nhiễm trùng": "infections", "nhiễm trùng da": "skin infections",
    "nhiễm trùng da đầu": "scalp infections", "nhiễm trùng hô hấp": "respiratory infections",
    "nhiễm trùng hô hấp do vi khuẩn và virus": "bacterial and viral respiratory infections",
    "nhiễm trùng hô hấp và tiêu hóa": "respiratory and digestive infections",
    "nhiễm trùng ngực": "chest infections", "nhiễm trùng phế quản": "bronchial infections",
    "nhiễm trùng ruột": "gut infections",
    "nhiễm trùng ruột và hô hấp": "gut and respiratory infections",
    "nhiễm trùng răng": "tooth infections", "nhiễm trùng tiết niệu": "urinary infections",
    "nhiễm trùng tử cung": "uterine infections", "nhiễm virus": "viral infections",
    "nhiễm virus da": "viral skin infections", "nhọt": "boils", "nhọt)": "boils)",
    "nước hoa": "perfume", "nấm": "fungal infections", "nấm candida": "candida",
    "nấm chân": "athlete's foot", "nấm da": "skin fungus", "nấm khó trị": "stubborn fungal infections",
    "nấm móng": "nail fungus", "nổi mẩn": "blotchy skin", "phát ban": "rashes", "phù": "swelling",
    "phế quản": "the bronchi", "ra nhiều mồ hôi": "heavy sweating", "run": "trembling",
    "ruột kích thích": "irritable bowel", "rách dây chằng": "torn ligaments", "rôm sảy": "prickly heat",
    "rạn da": "stretch marks", "rối loạn kinh nguyệt": "menstrual problems",
    "rối loạn sinh sản nữ": "female reproductive problems", "rối loạn tiêu hóa": "digestive upsets",
    "rối loạn tiêu hóa do stress": "stress-related digestive upsets",
    "rối loạn tuần hoàn": "circulation problems", "rụng tóc": "hair loss", "say tàu xe": "travel sickness",
    "stress": "stress", "suy nhược": "debility", "suy nhược thần kinh": "nervous debility",
    "sưng": "swelling", "sần vỏ cam": "cellulite", "sẹo": "scars", "sốt": "fever", "sốt nhẹ": "a mild fever",
    "sợ hãi": "fear", "tay chân lạnh": "cold hands and feet", "thiếu tự tin": "low self-confidence",
    "thư giãn": "relaxation", "thải độc": "detoxing", "thấp khớp": "rheumatism", "thờ ơ": "apathy",
    "tiêu chảy": "diarrhea", "tiêu hóa": "digestion", "tiền kinh nguyệt": "premenstrual complaints",
    "trĩ": "hemorrhoids", "trầm cảm": "depression", "trầy xước": "grazes", "tuần hoàn": "circulation",
    "tuần hoàn kém": "poor circulation", "tái tạo da": "skin repair", "táo bón": "constipation",
    "tâm trí rối bời": "a crowded mind", "tâm trạng thất thường": "mood swings", "tê bì": "numbness",
    "tăng huyết áp": "high blood pressure", "tăng trí nhớ": "memory", "tự ti": "poor self-esteem",
    "uể oải": "lethargy", "vi khuẩn": "bacteria", "virus": "viruses", "viêm": "inflammation",
    "viêm amidan": "tonsillitis", "viêm bàng quang": "cystitis", "viêm da": "dermatitis",
    "viêm gân": "tendonitis", "viêm họng": "a sore throat", "viêm khớp": "arthritis",
    "viêm khớp dạng thấp": "rheumatoid arthritis", "viêm mô mềm": "soft-tissue inflammation",
    "viêm mũi": "rhinitis", "viêm mũi dị ứng": "hay fever", "viêm nhiễm âm đạo": "vaginal infections",
    "viêm phế quản": "bronchitis", "viêm thanh quản": "laryngitis", "viêm xoang": "sinusitis",
    "viêm đại tràng": "colitis", "vảy nến": "psoriasis", "vết cắt": "cuts", "vết loét": "sores",
    "vết thương": "wounds", "vết thương chảy dịch": "weeping wounds",
    "vệ sinh răng miệng": "mouth hygiene", "xoang": "the sinuses", "xua côn trùng": "repelling insects",
    "yếu cơ": "weak muscles", "yếu sinh lý": "impotence", "zona": "shingles",
    "ám ảnh sợ hãi": "phobias", "áp-xe": "abscesses", "đau bụng": "stomach ache",
    "đau bụng kinh": "period pain", "đau cơ": "muscle pain",
    "đau cơ do tập quá sức": "muscle pain from overdoing it", "đau cơ viêm": "inflamed, painful muscles",
    "đau cơ xương": "muscle and bone pain", "đau dây thần kinh": "nerve pain", "đau dạ dày": "stomach pain",
    "đau họng": "a sore throat", "đau khớp": "joint pain", "đau lưng": "back pain",
    "đau mỏi cơ": "aching muscles", "đau nhức": "aches and pains", "đau nửa đầu": "migraine",
    "đau nửa đầu do căng thẳng": "tension migraine", "đau nửa đầu do dạ dày": "stomach-related migraine",
    "đau nửa đầu do stress": "stress-related migraine", "đau quặn": "colic", "đau răng": "toothache",
    "đau thần kinh": "nerve pain", "đau thần kinh tọa": "sciatica", "đau và mỏi cơ": "aching, tired muscles",
    "đau và viêm cơ": "painful, inflamed muscles", "đau đầu": "headache",
    "đau đầu do căng thẳng": "tension headache", "đau đầu do stress": "stress headache",
    "đau đầu do tiêu hóa": "digestion-related headache", "đau đầu do xoang": "sinus headache",
    "đầu óc không nghỉ": "a mind that will not switch off", "đầy hơi": "bloating", "đờm": "phlegm",
    "đờm mạn": "chronic phlegm", "ống cổ tay": "carpal tunnel", "ớn lạnh": "chills",
    "H": "H", "pylori": "pylori",
    # ---------- c: lưu ý khi dùng ----------
    "chưa ghi nhận chống chỉ định": "no contraindications on record",
    "Dịu": "Gentle", "Dịu hơn bạc hà": "Gentler than peppermint",
    "dịu nhất": "the gentlest of them", "Loại cỏ xạ hương dịu": "The gentle thyme",
    "Mùi rất nồng — dùng ít": "Very strong scent — use sparingly",
    "buồn nôn (c)": "nausea", "cho con bú": "breastfeeding",
    "chỉ dùng ngắn ngày": "short courses only",
    "có thể gây đau đầu ở người nhạy cảm": "may bring on a headache in sensitive people",
    "có thể kích ứng": "may irritate", "có thể kích ứng da": "may irritate the skin",
    "có thể kích ứng da nhạy cảm": "may irritate sensitive skin",
    "dùng cho bệnh cấp": "for short, acute illness", "dùng thận trọng": "use with care",
    "hay co giật": "a tendency to seizures", "hợp trẻ em": "suits children",
    "không bôi nguyên chất": "do not apply undiluted",
    "không cho nguyên chất vào bồn tắm hay khi tắm vòi sen":
        "do not use undiluted in the bath or shower",
    "không dùng khi mang thai": "not in pregnancy", "không dùng khi tắm": "not in the bath",
    "không dùng long não nâu hoặc vàng": "do not use brown or yellow camphor",
    "không dùng lâu": "not for long spells", "không dùng nếu động kinh": "not if you have epilepsy",
    "không khuyến khích người không chuyên dùng": "not advised for non-professionals",
    "liều thấp": "low doses", "luôn pha loãng": "always dilute",
    "người cao tuổi và người đang dưỡng bệnh nên dùng khuynh diệp radiata thay thế":
        "older people and anyone convalescing should use eucalyptus radiata instead",
    "người có bệnh hô hấp nên tránh": "avoid if you have a respiratory condition",
    "người có bệnh thận nên tránh": "avoid if you have kidney disease",
    "người dễ dị ứng [thử da]": "allergy-prone skin [patch test]",
    "nhiều quá có thể gây đau đầu": "too much can bring on a headache",
    "như savory mùa hè": "like summer savory",
    "nhạy nắng mức thấp — không bôi trước khi ra nắng":
        "mildly photosensitive — do not apply before going out in the sun",
    "pha thật loãng": "dilute heavily", "tránh bôi da khi mang thai": "avoid on the skin in pregnancy",
    "tránh dùng kéo dài": "avoid long-term use",
    "tránh nếu đang dùng thuốc an thần hoặc chống trầm cảm":
        "avoid if you take sedatives or antidepressants",
    "tuyệt đối không dùng khi mang thai": "never use in pregnancy",
    "Đây là loại khuynh diệp dịu nhất": "This is the gentlest eucalyptus",
    "Đây là tinh dầu đa năng": "This is the all-rounder",
    "(Gỗ hồng đang bị khai thác quá mức": "(Rosewood is over-harvested",
    "có thể thay bằng ho wood.)": "ho wood is a good substitute.)",
    "chanh xanh ép lạnh [nhạy nắng] (loại chưng cất thì không)":
        "cold-pressed lime [photosensitive] (the distilled oil is not)",
    "chanh ép lạnh [nhạy nắng] (chanh chưng cất thì không)":
        "cold-pressed lemon [photosensitive] (distilled lemon is not)",
    "[nhạy nắng] — loại bergamot FCF không gây nhạy nắng":
        "[photosensitive] — bergamot FCF is not",
    ")": ")",
    # ---------- h: nguy cơ (Tisserand) ----------
    "dị ứng da": "skin allergy", "dị ứng da (nguy cơ thấp)": "skin allergy (low risk)",
    "dị ứng da (nguy cơ trung bình)": "skin allergy (moderate risk)",
    "gây dị ứng da khi bị oxy hóa": "causes skin allergy once oxidised",
    "kích ứng da (nguy cơ thấp)": "skin irritation (low risk)",
    "kích ứng da (nguy cơ trung bình)": "skin irritation (moderate risk)",
    "kích ứng niêm mạc (nguy cơ thấp)": "mucous membrane irritation (low risk)",
    "kích ứng niêm mạc (nguy cơ trung bình)": "mucous membrane irritation (moderate risk)",
    "gây độc khi ra nắng": "phototoxic", "gây độc khi ra nắng (nguy cơ thấp)": "phototoxic (low risk)",
    "gây độc khi ra nắng (nguy cơ trung bình)": "phototoxic (moderate risk)",
    "có thể gây ung thư da khi ra nắng": "may cause skin cancer with sun exposure",
    "hiếm khi nhưng đã từng gây phản ứng da": "rare, but skin reactions have been reported",
    "tương tác thuốc": "drug interactions", "ức chế đông máu": "slows blood clotting",
    "có thể ức chế đông máu": "may slow blood clotting",
    "có khả năng gây ung thư": "possibly carcinogenic",
    "có khả năng gây ung thư (do chứa estragole và methyleugenol)":
        "possibly carcinogenic (estragole and methyleugenol)",
    "có khả năng gây ung thư (do chứa estragole)": "possibly carcinogenic (estragole)",
    "có khả năng gây ung thư (do chứa safrole và methyleugenol)":
        "possibly carcinogenic (safrole and methyleugenol)",
    "có thể chứa estragole": "may contain estragole", "có thể chứa isoeugenol": "may contain isoeugenol",
    "có thể chứa methyleugenol": "may contain methyleugenol", "có thể chứa safrole": "may contain safrole",
    "có thể gây dị tật thai": "may cause birth defects",
    "có thể tác động tâm thần khi liều cao": "may affect the mind at high doses",
    "có thể tăng tiết mật": "may increase bile flow",
    "có thể độc cho thai (do chứa b-elemene và furanodiene)":
        "may be toxic to the unborn child (b-elemene and furanodiene)",
    "có thể độc thần kinh (do chứa camphor)": "may be neurotoxic (camphor)",
    "có thể độc thần kinh (do chứa long não)": "may be neurotoxic (camphor)",
    "có thể ảnh hưởng thai kỳ": "may affect pregnancy", "hơi độc thần kinh": "mildly neurotoxic",
    "độc cho phôi thai": "toxic to the embryo", "độc mức trung bình": "moderately toxic",
    "độc thần kinh": "neurotoxic", "độc tính": "toxicity",
    "ảnh hưởng hormon sinh sản": "affects reproductive hormones",
    "tinh dầu nhiều 1": "an oil high in 1",
    "8-cineol có thể gây rối loạn thần kinh trung ương và hô hấp ở trẻ nhỏ":
        "8-cineole can disturb the central nervous system and breathing in young children",
    # ---------- k: chống chỉ định ----------
    "Mang thai": "Pregnancy", "mang thai": "pregnancy",
    "Không bôi lên hoặc gần mặt trẻ sơ sinh": "Do not apply on or near the face of a baby",
    "không bôi lên hoặc gần mặt trẻ sơ sinh": "do not apply on or near the face of a baby",
    "Không dùng cho người nhạy cảm salicylate (thường gặp ở trẻ tăng động giảm chú ý)":
        "Not for anyone sensitive to salicylates (common in children with ADHD)",
    "Không dùng cho trẻ em dưới mọi hình thức": "Not for children in any form",
    "không được uống": "do not take internally",
    "không để da ra nắng hoặc tắm nắng nhân tạo trong 12 giờ":
        "keep the skin out of the sun and off sunbeds for 12 hours",
    "máu khó đông và các rối loạn chảy máu khác (xem nhóm \"chống đông\")":
        "haemophilia and other bleeding disorders (see the \"anticoagulant\" group)",
    "nếu bôi vượt mức tối đa": "if you go over the maximum on the skin",
    "rung tim": "atrial fibrillation", "sắp hoặc vừa đại phẫu": "major surgery coming up or just past",
    "thiếu men G6PD": "G6PD deficiency", "trẻ dưới 5 tuổi": "children under 5",
    "trẻ nhỏ": "young children", "trẻ nhỏ dưới 10 tuổi": "children under 10",
    "ung thư phụ thuộc estrogen": "estrogen-dependent cancer",
    "đang dùng thuốc chống đông": "taking anticoagulants",
    # ---------- a: ghi chú thêm ----------
    "chứa long não — không dùng cho trẻ nhỏ": "contains camphor — not for young children",
    "chứa nhiều 1": "high in 1",
    "chứa nhiều methyl salicylate — nguy hiểm nếu nuốt":
        "high in methyl salicylate — dangerous if swallowed",
    "có tính chống đông — người dùng thuốc chống đông":
        "acts as an anticoagulant — anyone on blood thinners",
    "dùng trong hạn": "use within its shelf life", "không dùng cho trẻ em": "not for children",
    "không dùng cho trẻ nhỏ": "not for young children", "không dùng cùng rượu": "not together with alcohol",
    "không dùng gần mặt trẻ dưới 6 tuổi": "not near the face of a child under 6",
    "không dùng gần mặt trẻ nhỏ": "not near the face of a young child",
    "liều cao gây ảo giác": "high doses cause hallucinations",
    "loại hyssop officinalis thường có thể gây co giật — tránh cho người động kinh":
        "ordinary hyssop officinalis can trigger seizures — avoid if you have epilepsy",
    "loại thymol rất mạnh — không dùng cho trẻ em":
        "the thymol type is very strong — not for children",
    "người dùng thuốc chống đông tránh": "avoid if you take anticoagulants",
    "người dị ứng aspirin tránh": "avoid if you are allergic to aspirin",
    "người dị ứng họ Cúc nên thử da": "patch test if you react to the daisy family",
    "người dị ứng họ Cúc thận trọng": "take care if you react to the daisy family",
    "người động kinh": "anyone with epilepsy", "phụ nữ mang thai": "pregnant women",
    "rất mạnh — luôn pha rất loãng": "very strong — always dilute well",
    "sắp phẫu thuật nên hỏi bác sĩ": "ask your doctor if surgery is coming up",
    "tràm trà để lâu bị oxy hóa dễ gây dị ứng da — đậy kín":
        "old oxidised tea tree causes skin allergy — keep it tightly closed",
    "tránh nếu có bệnh liên quan estrogen": "avoid with an estrogen-related condition",
    "tránh nếu động kinh hoặc tăng huyết áp chưa kiểm soát":
        "avoid with epilepsy or uncontrolled high blood pressure",
    "trẻ em dùng cỏ xạ hương linalol": "for children use thyme linalool",
    "tuyệt đối để xa trẻ em": "keep well away from children",
    "yuzu ép lạnh có thể gây nhạy nắng": "cold-pressed yuzu can be photosensitive",
    "đây là loại hyssop dịu": "this is the gentle hyssop",
    "độc — chỉ dùng lượng nhỏ": "toxic — only ever small amounts", "động kinh": "epilepsy",
    "8-cineol — không dùng gần mặt trẻ nhỏ": "8-cineole — not near the face of a young child",
    # ---------- d: mức tối đa trên da ----------
    "4% (theo IFRA)": "4% (per IFRA)",
    "0,4% (để tránh độc tính ánh sáng)": "0.4% (to avoid phototoxicity)",
}

# cả câu, thay trước khi cắt theo dấu
FULL = {
    "tinh dầu nhiều 1,8-cineol có thể gây rối loạn thần kinh trung ương và hô hấp ở trẻ nhỏ":
        "an oil high in 1,8-cineole can disturb the central nervous system and breathing in young children",
    "chứa nhiều 1,8-cineol — không dùng gần mặt trẻ nhỏ":
        "high in 1,8-cineole — not near the face of a young child",
    "1,8-cineol — không dùng gần mặt trẻ nhỏ":
        "1,8-cineole — not near the face of a young child",
    "1,8-cineol — không dùng gần mặt trẻ dưới 6 tuổi":
        "1,8-cineole — not near the face of a child under 6",
    "chứa nhiều methyl salicylate — nguy hiểm nếu nuốt":
        "high in methyl salicylate — dangerous if swallowed",
    "có tính chống đông — người dùng thuốc chống đông tránh":
        "acts as an anticoagulant — avoid if you take blood thinners",
    "[nhạy nắng] — loại <strong>bergamot FCF</strong> không gây nhạy nắng":
        "[photosensitive] — <strong>bergamot FCF</strong> is not",
}
ORAL = '<p><b>The one oil you can take by mouth: Oreganol P73</b> (North American Herb &amp; Spice). This is <b>not a neat essential oil</b>: wild oregano oil already <b>blended into olive oil</b>, sold as a food supplement, labelled for internal use (73% natural carvacrol, "Healthy immune support").</p><p><b>What the label says:</b> 2 drops under the tongue or stirred into water or juice, once a day. It is fiercely hot, so start with <b>1 drop</b>. The <i>Super Strength</i> version is 3 times as concentrated as the regular one. The European label is for adults and children over 12; keep it away from the eyes and private parts, and out of reach of small children.</p><p><b>Do not use it</b> in pregnancy or while breastfeeding. <b>Ask your doctor first</b> if you take diabetes medicine or blood thinners, if major surgery is coming up or just past, or if you have a stomach ulcer or a bleeding disorder (Tisserand).</p><p>A bottle of <b>neat oregano essential oil</b> (the kind for steam and diffusers) is <b>not for swallowing</b>, not even 1 drop.</p>'

SPLIT = re.compile(r"([,;.]\s+|<[^>]+>)")
DASH = re.compile(r"\s+—\s+")


def _one(core, miss):
    """Dịch một đoạn đã tách; thử nguyên đoạn, bỏ dấu chấm cuối, rồi tách theo gạch ngang."""
    if core in T:
        return T[core]
    if core.endswith(".") and core[:-1] in T:
        return T[core[:-1]] + "."
    if DASH.search(core):
        parts = DASH.split(core)
        done = [_one(p, miss) for p in parts]
        return " — ".join(done)
    if not re.search(r"[à-ỹĐđ]", core):            # đã là chữ Latin không dấu: giữ nguyên
        return core
    miss.append(core)
    return core


def tr_dermal(s):
    """Mức tối đa trên da: đổi dấu thập phân và dịch mấy chữ cố định."""
    s = re.sub(r"(\d),(\d)", r"\1.\2", s)
    s = s.replace("không giới hạn", "no limit").replace("theo IFRA", "per IFRA")
    s = s.replace("để tránh độc tính ánh sáng", "to avoid phototoxicity")
    return s


def tr_text(s, miss):
    if not s:
        return s
    for a, b in FULL.items():
        s = s.replace(a, b)
    keep = {}
    for i, p in enumerate(PROTECT):
        tok = "\u0001%d\u0001" % i
        if p in s:
            keep[tok] = p
            s = s.replace(p, tok)
    out = []
    for part in SPLIT.split(s):
        if not part or SPLIT.fullmatch(part):
            out.append(part)
            continue
        core = part.strip()
        pre = part[:len(part) - len(part.lstrip())]
        post = part[len(part.rstrip()):]
        out.append(pre + _one(core, miss) + post)
    s = "".join(out)
    for tok, p in keep.items():
        s = s.replace(tok, p)
    return s


def main():
    h = open(os.path.join(ROOT, "app", "index.html"), encoding="utf-8").read()
    b = re.search(r'id="dat"[^>]*>([A-Za-z0-9+/=]+)<', h).group(1)
    z = base64.b64decode(b)
    z = bytes(c ^ KEY[i % len(KEY)] for i, c in enumerate(z))
    oils = json.loads(zlib.decompress(z, -15).decode("utf-8"))["oils"]
    out, miss = {}, []
    for o in oils:
        name = o["n"]
        e = {}
        en = (o.get("e") or "").strip()
        e["n"] = en if en else name
        for f in ("u", "c", "h", "k", "a"):
            if o.get(f):
                e[f] = tr_text(o[f], miss)
        if o.get("d"):
            e["d"] = tr_dermal(o["d"])
        if o.get("al"):
            e["al"] = o["al"]
        if o.get("oral"):
            e["oral"] = ORAL
        out[name] = e
    if miss:
        seen = []
        for m in miss:
            if m not in seen:
                seen.append(m)
        print(f"CHƯA DỊCH {len(seen)} đoạn:")
        for m in seen:
            print("   ", repr(m))
    if "--check" not in sys.argv:
        p = os.path.join(ROOT, "i18n", "en", "data", "oils.json")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        json.dump(out, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
        print(f"{len(out)} loại tinh dầu -> {p}")


if __name__ == "__main__":
    main()
