#!/usr/bin/env python3
"""Dựng i18n/en/data/guide.json (tóm tắt nhanh + cờ đỏ + tên sách) từ bản tiếng Việt.

Các chuỗi dịch nằm trong danh sách G theo đúng thứ tự máy duyệt (xem lại bằng --list).
Số cấp cứu 115 của Việt Nam đổi thành 911 của Mỹ; thêm đường dây 988 nếu cần.
"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

BOOKS = [
    "The Lost Book of Herbal Remedies",
    "The Complete Book of Essential Oils and Aromatherapy",
    "Ancient Remedies",
    "Curing With Cayenne",
    "Survival Herbal Remedies",
    "The Lost Book of Remedies",
    "The Autoimmune Protocol",
    "The Lost Book of a Disease-Free Life",
    "The Lost Book of a Healthy Life",
    "The Lost Book of Youth",
    "The Lost Book of Superfoods",
    "The Lost Garden of Eden",
    "Clearing a sinus infection without medicine (newspaper article, Vietnam)",
]

REDFLAG = {
    "fever": "A temperature of 103°F (39.5°C) or higher, a fever lasting more than 3 days, any fever in a baby under 3 months, fits, a stiff neck, confusion, or a rash that does not fade when you press it.",
    "cough": "Coughing up blood, trouble breathing, blue lips, chest pain, or a cough that has lasted more than 3 weeks.",
    "bronchitis": "Trouble breathing, loud wheezing, blue lips, or chest pain.",
    "headache": "A sudden headache, the worst you have ever had, a headache with fever and a stiff neck, weakness or paralysis, trouble speaking, or a headache after a blow to the head.",
    "diarrhea": "Blood in the stool, signs of dehydration (dry mouth, hardly passing urine, floppiness), or diarrhea in a small child lasting more than a day.",
    "stomachache": "Severe pain, a rigid belly, vomiting blood, or black stools.",
    "burn": "A burn wider than the palm of your hand, burns to the face, hands or genitals, electrical or chemical burns, or a deep burn (white or charred skin).",
    "heartattack": "Chest pain and stroke are emergencies — call 911 right away.",
    "throat": "Trouble swallowing your own saliva, trouble breathing, or being unable to open your mouth.",
    "wound": "A deep wound, bleeding that does not stop after 10 minutes of firm pressure, or an animal bite.",
    "bleeding": "Bleeding that does not stop after 10 minutes of firm pressure.",
    "sinus": "Redness and swelling around the eye, blurred vision, a severe headache, or a high fever.",
    "ear": "Pus or blood from the ear, a high fever, or severe pain in a small child.",
    "uti": "Fever, pain in the flank or lower back, or blood in the urine.",
    "dizziness": "Dizziness with a drooping face, weakness down one side, or slurred speech (signs of a stroke).",
}

G = [
    # cold
    "Cold / flu",
    "Chicken bone broth with ginger and garlic",
    "Make a soup from chicken bone broth with warming spices such as garlic and ginger; drink plenty of warm fluids.",
    "Warm water + honey + cinnamon + lemon",
    "Stir honey, a little cinnamon and a squeeze of lemon into hot water and sip through the day.",
    "Echinacea",
    "The book gives 5 ml twice a day for 10 days, both to prevent and to treat a cold.",
    "App note: if you have an autoimmune condition, take immune-suppressing medicine, or react to the daisy family, ask your doctor first.",
    "Elderberry",
    "Shortens how long the illness lasts; use it as elderberry syrup.",
    "Essential oils in a diffuser",
    "Diffuse 3 drops of thyme, lemon, eucalyptus or clove in the room.",
    "Enough sleep, gentle movement",
    "Sleep 9–10 hours a night and walk or do gentle yoga. Skip sugar, fruit juice, milk and processed food.",
    # cough
    "Cough",
    "Dry cough — a rub for the chest and back",
    "Mix 3 drops eucalyptus radiata + 2 drops thyme (thyme linalool); take 4–5 drops of that blend in 1 teaspoon (5 ml) of carrier oil and rub it into the chest and back at least twice a day.",
    "Steam inhalation",
    "Put 3 drops lavender + 3 drops eucalyptus in a bowl of hot water, cover your head with a towel and breathe it in (eyes closed).",
    "Productive cough",
    "Steam as above; rub the chest and back with eucalyptus 2 drops, thyme 2, tea tree 1, geranium 1 (6 drops of the blend in 5 ml of carrier oil).",
    "Thyme, mullein and licorice tea",
    "Thyme tea for a sore throat and cough; mullein and licorice are the ones named for bronchitis.",
    "Eucalyptus steam (bronchitis)",
    "10 drops of eucalyptus oil in a pot of boiling water, head under a towel, breathe for 5–10 minutes. Run a humidifier at night to loosen the phlegm.",
    # fever
    "Fever",
    "Yarrow tea",
    "Yarrow tea or tincture brings on a sweat and drops the fever quickly; it also shortens a cold or fever.",
    "Boneset",
    "The classic herb for fever, chest colds and flu (as a tea).",
    "White willow bark tea",
    "Simmer 1–2 g of willow bark in a cup of water for about 10 minutes; it contains an aspirin-like compound that eases pain and lowers fever. NOT for children, not for anyone allergic to aspirin, and not for long-term use.",
    "App note: not for children, anyone allergic to aspirin, or anyone on blood thinners; not for long-term use.",
    "Cool the body down",
    "Keep the body cool by sponging it with lukewarm water; you can add a few drops of lavender oil to the water.",
    "Keep drinking",
    "Keep the fluids going; with a child the book stresses frequent drinks and keeping an eye on the temperature.",
    # runny
    "Runny nose",
    "Nettle",
    "A natural antihistamine that eases a running nose and sneezing.",
    "Local honey",
    "1–2 teaspoons of local honey (and local pollen) a day, so the body gets used to the pollen where you live.",
    "Rinse the nose with a neti pot",
    "Thins the mucus and clears the nasal passages.",
    "Essential oils in a diffuser",
    "3 drops of peppermint, eucalyptus, lemon or tea tree.",
    # stuffy
    "Stuffy nose",
    "Steam inhalation with oils",
    "Mix rosemary 2 drops, peppermint 1, tea tree 1, eucalyptus radiata 1, cardamom 2; use 3–4 drops in a bowl of hot water and breathe it in for at least 10 minutes (eyes shut tight).",
    "A rub for the chest and back",
    "Tea tree 2, rosemary 2, eucalyptus radiata 5, thyme 1 drop; use 3–5 drops in 5 ml of carrier oil or aloe vera gel.",
    "Oil on a tissue",
    "Put 2 drops of the blend on a tissue and breathe it in whenever you need to.",
    "Cayenne tea",
    "One reader describes starting with 1/4 teaspoon of cayenne in a cup of hot water, working up to 1 teaspoon 3 times a day, with the sinuses clearing over a few days (a personal account).",
    "App note: cayenne burns; not for anyone with stomach pain or reflux, and not for young children.",
    "Diffuse eucalyptus or peppermint",
    "5 drops in the room to open the sinuses; run a humidifier.",
    # sinus
    "Sinus infection",
    "Breath-holding practice (from the Vietnamese article)",
    "Three times a day on an empty stomach, somewhere quiet and airy, about 15 minutes each time: ten deep breaths, then breathe right in and hold it with your mouth closed; picture the air travelling down to the lower belly and out to your hands and feet. The author says his sinus trouble cleared after about half a winter of daily practice.",
    "App note: anyone with heart trouble, blood pressure problems or asthma, and anyone pregnant, should not hold the breath for long; stop at once if you feel dizzy or your chest tightens.",
    "Neti pot and a humidifier",
    "Clears the sinuses; sleep 9–10 hours and keep moving gently.",
    "Echinacea, nettle, bromelain + quercetin",
    "Echinacea 1,000 mg twice a day; nettle 300–500 mg three times a day (antihistamine); bromelain and quercetin for the inflammation.",
    "Steam inhalation with oils",
    "See the stuffy-nose section: rosemary, peppermint, tea tree, eucalyptus.",
    "What to eat",
    "Lean on leafy greens, bone broth, garlic, onion, thyme and ginger; skip sugar, milk and greasy food.",
    # throat
    "Sore throat / tonsillitis",
    "Warm lemon and honey",
    "Squeeze a lemon into a cup, add honey (manuka if you have it), top up with hot water and drink it once it has cooled to warm.",
    "Gargle with lemon or cayenne water",
    "One account describes gargling with warm lemon water and with warm water and cayenne, drinking cayenne tea, and taking vitamin C, which cleared the tonsillitis (a personal account).",
    "App note: no cayenne if your stomach hurts; for children, stick to a warm salt-water gargle.",
    "Gargle with herb tea",
    "Sage tea or another herb tea used as a gargle several times a day eases the pain and fights the bacteria.",
    "Steam for the throat (laryngitis)",
    "Roman chamomile 2 drops, lavender 3, thyme 2; 3–4 drops in a bowl of hot water, breathed in through the nose.",
    "An oil to rub on the neck",
    "Roman chamomile 5 drops, thyme 1, lemon 2; 3–5 drops in 5 ml of carrier oil, rubbed into the neck and behind the ears.",
    # headache
    "Headache / migraine",
    "Lavender + peppermint",
    "Rub 3 drops of each into the back of the neck and the temples.",
    "Feverfew",
    "Taken every day as a preventive for migraine (tea or tincture). Not in pregnancy.",
    "App note: not in pregnancy, not if you react to the daisy family, and not alongside blood thinners.",
    "Tension headache",
    "Massage around the base of the skull and along the hairline with diluted lavender oil.",
    "Marjoram",
    "Inhaled, or 2–3 drops in a diffuser or the bath, it relaxes the muscles and eases a tension headache.",
    "Magnesium, regular sleep",
    "The book suggests magnesium 500 mg a day; keep to regular sleeping hours and avoid alcohol, caffeine and sugar.",
    # diarrhea
    "Diarrhea",
    "Replace the fluids",
    "The real danger in diarrhea is dehydration — coconut water, bone broth, thin rice porridge.",
    "Ginger",
    "Calms inflammation in the gut: 500 mg one to three times a day, as a tea or in capsules.",
    "Wild strawberry leaf tea",
    "Strawberry leaf and root are astringent; the tea is used for diarrhea and dysentery.",
    "What to eat",
    "Banana, apple sauce, rice porridge, pumpkin, cooked carrot.",
    "An oil to rub on the belly",
    "2–3 drops of clove or ginger oil in 1 teaspoon of coconut oil, rubbed over the belly.",
    # constipation
    "Constipation",
    "Chia or flax seed",
    "2–3 tablespoons a day with water to lubricate the bowel.",
    "Slippery elm and marshmallow root",
    "They moisten the bowel; use as directed on the packet.",
    "Warm water and movement",
    "Drink plenty of warm water through the day; walk briskly or do yoga.",
    "Eat more fiber",
    "Leafy greens, okra, apples, bananas, prunes, figs, sweet potato.",
    "Ginger or fennel oil",
    "1–2 drops in water, twice a day (as the book gives it).",
    "App note: swallowing essential oil carries real risk, even in small amounts — only ever a product labelled food-grade, never for children or in pregnancy, and best checked with a practitioner first.",
    # heartburn
    "Heartburn / acid reflux",
    "Licorice",
    "Soothes the stomach: 500–1,000 mg a day.",
    "App note: licorice over a long stretch can raise blood pressure and lower potassium — avoid it with high blood pressure, heart or kidney disease, or in pregnancy.",
    "Ginger",
    "Balances the acid: 500 mg or a cup of tea twice a day.",
    "Apple cider vinegar or baking soda",
    "1 tablespoon of apple cider vinegar in water, or 1/4 teaspoon of baking soda in water; see which one suits you.",
    "Habits",
    "Smaller meals, chew well, nothing to eat in the 3 hours before bed; skip chocolate, alcohol, spicy and fried food.",
    # insomnia
    "Trouble sleeping",
    "Roman chamomile tea",
    "A cup before bed; it takes the edge off anxiety.",
    "Valerian root",
    "300–900 mg before bed.",
    "App note: not together with alcohol or sleeping pills, and do not drive after taking it.",
    "Diffuse lavender or chamomile",
    "5 drops in the bedroom.",
    "Habits",
    "Get morning daylight, exercise, no screens for 3 hours before bed, a dark quiet room, and the same bedtime every night.",
    # anxiety
    "Stress / anxiety",
    "Roman chamomile tea",
    "1–2 cups a day to settle the nerves.",
    "Ashwagandha",
    "300–500 mg a day helps keep cortisol in check.",
    "App note: not in pregnancy, with an overactive thyroid, or alongside sedatives.",
    "Lemon balm, valerian",
    "The other herbs the book names as support.",
    "Essential oils in a diffuser",
    "Lavender, chamomile or ylang ylang to unwind.",
    "Day to day",
    "Meditation, prayer, yoga, a walk in nature, and 8 hours of sleep.",
    # burn
    "Burns (small, first or second degree)",
    "Cool water",
    "Run cool (not cold) water over the burn for 20 minutes, then wash it with soap.",
    "Aloe vera gel",
    "A thin layer of pure aloe every day until it heals.",
    "Lavender oil",
    "2–5 drops three times a day helps it heal.",
    "Manuka honey",
    "A thin layer each day; it is naturally antibacterial. Do not burst the blisters.",
    # joint
    "Joint pain / arthritis",
    "Turmeric + black pepper",
    "1,000–3,000 mg of turmeric a day, taken with black pepper so you absorb it better.",
    "Frankincense (boswellia)",
    "500–1,500 mg a day to calm the inflammation.",
    "A rub of frankincense + myrrh",
    "3 drops of each in 1/4 teaspoon of coconut oil, rubbed into the painful joint.",
    "Comfrey ointment",
    "Rubbed on for knee pain, back pain and sprains. Not to be swallowed, and not in pregnancy.",
    "App note: comfrey goes on unbroken skin only, never on an open wound, and for no more than 10 days in a row.",
]


def main():
    src = json.load(open(os.path.join(ROOT, "tools", "app_data", "guide.json"), encoding="utf-8"))
    g = src["guide"]
    if "--list" in sys.argv:
        i = 0
        for code, v in g.items():
            if "ref" in v:
                continue
            print(i, "t", v["t"]); i += 1
            for it in v["items"]:
                for f in ("t", "d", "w"):
                    if it.get(f):
                        print(i, f, it[f]); i += 1
        return
    i, out = 0, {}
    for code, v in g.items():
        if "ref" in v:
            out[code] = dict(v)
            continue
        e = {"t": G[i], "items": []}; i += 1
        for it in v["items"]:
            ne = dict(it)
            for f in ("t", "d", "w"):
                if it.get(f):
                    ne[f] = G[i]; i += 1
            e["items"].append(ne)
        out[code] = e
    assert i == len(G), f"dùng {i} chuỗi nhưng danh sách có {len(G)}"
    data = {"_doc": "Bản tiếng Anh: tóm tắt nhanh (guide), cờ đỏ (redflag), tên sách (books).",
            "books": BOOKS, "redflag": REDFLAG, "guide": out}
    p = os.path.join(ROOT, "i18n", "en", "data", "guide.json")
    json.dump(data, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"{len(out)} nhóm triệu chứng, {sum(len(v.get('items', [])) for v in out.values())} mục, "
          f"{len(REDFLAG)} cờ đỏ, {len(BOOKS)} tên sách")


if __name__ == "__main__":
    main()
