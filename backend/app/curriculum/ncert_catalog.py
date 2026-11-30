from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List


@dataclass(frozen=True)
class CurriculumStepTemplate:
    cue_id: str
    highlight_ids: List[str]
    formula_or_key_term: str
    duration_hint_ms: int
    title: Dict[str, str]
    narration: Dict[str, str]
    display: Dict[str, str]


@dataclass(frozen=True)
class QuizQuestionTemplate:
    id: str
    concept_tag: str
    correct_index: int
    prompt: Dict[str, str]
    options: Dict[str, List[str]]
    hint: Dict[str, str]
    explanation: Dict[str, str]


@dataclass(frozen=True)
class CurriculumTopic:
    slug: str
    title: str
    subject: str
    class_level: int
    keywords: List[str]
    visual_component: str
    alternate_visual_component: str
    renderer: str
    visual_subtitle: Dict[str, str]
    visual_props: Dict[str, Any]
    summary: Dict[str, str]
    steps: List[CurriculumStepTemplate]
    check_question: Dict[str, str]
    expected_concepts: List[str]
    simple_explanation: Dict[str, str]
    example_explanation: Dict[str, str]
    sample_questions: List[str]
    quiz: List[QuizQuestionTemplate] = field(default_factory=list)


TOPICS: List[CurriculumTopic] = [
    CurriculumTopic(
        slug="photosynthesis",
        title="Photosynthesis: How Plants Make Food",
        subject="Science",
        class_level=7,
        keywords=[
            "photosynthesis",
            "prakash sanshleshan",
            "plant food",
            "chlorophyll",
            "stomata",
            "leaves",
            "sunlight",
            "oxygen",
            "glucose",
            "प्रकाश संश्लेषण",
            "पौधे",
            "भोजन",
        ],
        visual_component="photosynthesis",
        alternate_visual_component="water_cycle",
        renderer="svg",
        visual_subtitle={
            "en": "Interactive Leaf Factory: Sunlight + Water + CO₂ -> Glucose + Oxygen",
            "hi": "सजीव पौधा प्रक्रिया: सूर्य का प्रकाश + पानी + CO₂ -> ग्लूकोज़ + ऑक्सीजन",
            "hinglish": "Interactive Plant Lab: Sunlight + Paani + CO₂ -> Glucose + Oxygen",
        },
        visual_props={"showEquation": True, "process": "photosynthesis"},
        summary={
            "en": "Plants prepare their own food (glucose) in green leaves using sunlight, water from roots, and carbon dioxide from air, releasing oxygen.",
            "hi": "हरे पौधे सूर्य के प्रकाश, जड़ों से मिलने वाले पानी और हवा से कार्बन डाइऑक्साइड की मदद से पत्तियों में अपना भोजन (ग्लूकोज़) बनाते हैं और ऑक्सीजन छोड़ते हैं।",
            "hinglish": "Hare paudhe sunlight, roots se paani, aur hawa se CO₂ lekar apni green leaves mein food (glucose) banate hain aur oxygen chhodte hain.",
        },
        steps=[
            CurriculumStepTemplate(
                cue_id="step-1",
                highlight_ids=["sun", "sun-rays", "chlorophyll"],
                formula_or_key_term="Chlorophyll + Sunlight",
                duration_hint_ms=4200,
                title={
                    "en": "1. Sunlight Reaches the Leaves",
                    "hi": "1. सूर्य का प्रकाश पत्तियों तक पहुँचता है",
                    "hinglish": "1. Sunlight Leaves Tak Pahunchti Hai",
                },
                narration={
                    "en": "First, sunlight falls on the green leaves. A green pigment called chlorophyll traps this solar energy.",
                    "hi": "सबसे पहले, सूर्य का प्रकाश हरी पत्तियों पर पड़ता है। पत्तियों में मौजूद हरा रंग क्लोरोफिल इस सौर ऊर्जा को पकड़ लेता है।",
                    "hinglish": "Sabse pehle, sunlight green leaves par padti hai. Leaves mein jo green chlorophyll hota hai, woh is energy ko trap kar leta hai.",
                },
                display={
                    "en": "Sunlight hits the leaves; green chlorophyll absorbs light energy.",
                    "hi": "क्लोरोफिल सूर्य की ऊर्जा को अवशोषित करता है।",
                    "hinglish": "Chlorophyll sunlight ki energy absorb karta hai.",
                },
            ),
            CurriculumStepTemplate(
                cue_id="step-2",
                highlight_ids=["roots", "water-stream", "stem"],
                formula_or_key_term="H₂O via Xylem",
                duration_hint_ms=4200,
                title={
                    "en": "2. Roots Absorb Water",
                    "hi": "2. जड़ें मिट्टी से पानी सोखती हैं",
                    "hinglish": "2. Roots Mitti Se Paani Absorb Karti Hain",
                },
                narration={
                    "en": "Next, roots absorb water and minerals from the soil and send them upward through the stem to every leaf.",
                    "hi": "इसके बाद, जड़ें मिट्टी से पानी और खनिज सोखती हैं और तने के ज़रिए ऊपर पत्तियों तक भेजती हैं।",
                    "hinglish": "Phir roots soil se paani aur minerals absorb karke stem ke through upar leaves tak pahunchati hain.",
                },
                display={
                    "en": "Roots draw water (H₂O) from soil up through the stem.",
                    "hi": "जड़ें मिट्टी से पानी (H₂O) तने से पत्तियों तक ले जाती हैं।",
                    "hinglish": "Roots soil se H₂O stem ke through leaves tak laati hain.",
                },
            ),
            CurriculumStepTemplate(
                cue_id="step-3",
                highlight_ids=["co2-in", "stomata"],
                formula_or_key_term="CO₂ via Stomata",
                duration_hint_ms=4200,
                title={
                    "en": "3. Carbon Dioxide Enters Leaves",
                    "hi": "3. कार्बन डाइऑक्साइड पत्तियों में प्रवेश करती है",
                    "hinglish": "3. Carbon Dioxide Leaves Mein Enter Karti Hai",
                },
                narration={
                    "en": "Tiny pores on the underside of leaves called stomata take in carbon dioxide gas from the surrounding air.",
                    "hi": "पत्तियों की निचली सतह पर छोटे-छोटे छिद्र होते हैं जिन्हें रंध्र या स्टोमेटा कहते हैं। ये हवा से कार्बन डाइऑक्साइड अंदर लेते हैं।",
                    "hinglish": "Leaves ke neeche chhote pores hote hain jinhe stomata kehte hain. Yeh hawa se carbon dioxide (CO₂) andar lete hain.",
                },
                display={
                    "en": "Stomata pores absorb CO₂ gas from the air.",
                    "hi": "स्टोमेटा हवा से कार्बन डाइऑक्साइड (CO₂) ग्रहण करते हैं।",
                    "hinglish": "Stomata hawa se CO₂ andar lete hain.",
                },
            ),
            CurriculumStepTemplate(
                cue_id="step-4",
                highlight_ids=["leaf-factory", "glucose-badge"],
                formula_or_key_term="6CO₂ + 6H₂O -> C₆H₁₂O₆ + 6O₂",
                duration_hint_ms=4500,
                title={
                    "en": "4. Glucose Production in the Leaf",
                    "hi": "4. पत्तियों में ग्लूकोज़ (भोजन) बनता है",
                    "hinglish": "4. Leaf Mein Glucose (Food) Banta Hai",
                },
                narration={
                    "en": "Inside the leaf, chlorophyll uses sunlight energy to combine water and carbon dioxide into glucose—the plant's sugar food!",
                    "hi": "पत्ती के अंदर, सौर ऊर्जा की मदद से पानी और कार्बन डाइऑक्साइड मिलकर ग्लूकोज़ यानी पौधे का भोजन बनाते हैं।",
                    "hinglish": "Leaf ke andar sunlight ki energy se paani aur CO₂ milkar glucose banate hain—yahi plant ka food hai!",
                },
                display={
                    "en": "Water + CO₂ + Sunlight -> Glucose (C₆H₁₂O₆) stored as food.",
                    "hi": "पानी + CO₂ + सूर्य का प्रकाश -> ग्लूकोज़ (भोजन)।",
                    "hinglish": "Paani + CO₂ + Sunlight -> Glucose (Plant Food).",
                },
            ),
            CurriculumStepTemplate(
                cue_id="step-5",
                highlight_ids=["oxygen-out", "stomata"],
                formula_or_key_term="O₂ Released!",
                duration_hint_ms=4200,
                title={
                    "en": "5. Oxygen Is Released",
                    "hi": "5. ऑक्सीजन गैस बाहर निकलती है",
                    "hinglish": "5. Oxygen Gas Bahar Nikalti Hai",
                },
                narration={
                    "en": "Finally, the leaves release fresh oxygen gas through the stomata into the air—the very oxygen we breathe!",
                    "hi": "अंत में, पत्तियाँ रंध्रों से ताज़ी ऑक्सीजन गैस हवा में छोड़ती हैं, जिससे हम और सभी जीव साँस लेते हैं।",
                    "hinglish": "Finally, leaves stomata se fresh oxygen (O₂) air mein release karti hain—wahi oxygen jisse hum saans lete hain!",
                },
                display={
                    "en": "Oxygen (O₂) exits through stomata into the air.",
                    "hi": "ऑक्सीजन (O₂) हवा में मुक्त होती है।",
                    "hinglish": "Oxygen (O₂) stomata se hawa mein release hoti hai.",
                },
            ),
        ],
        check_question={
            "en": "Quick check! Which three ingredients does a green leaf need to make glucose during photosynthesis, and what gas does it release?",
            "hi": "चलिए जाँचते हैं! प्रकाश संश्लेषण के लिए हरी पत्ती को किन तीन चीज़ों की ज़रूरत होती है, और कौन-सी गैस बाहर निकलती है?",
            "hinglish": "Chalo check karte hain! Photosynthesis mein green leaf ko food banane ke liye kaun si 3 cheezein chahiye, aur kaun si gas release hoti hai?",
        },
        expected_concepts=["sunlight", "water", "carbon dioxide", "oxygen"],
        simple_explanation={
            "en": "Think of a green leaf as a tiny kitchen! Sunlight is the stove heat, roots bring water through pipes, air gives CO₂, and the leaf cooks sweet glucose while giving us fresh oxygen.",
            "hi": "हरी पत्ती को एक छोटी रसोई समझिए! सूरज की रोशनी चूल्हे की आँच है, जड़ें पाइप से पानी लाती हैं, हवा से CO₂ मिलती है, और पत्ती मीठा भोजन (ग्लूकोज़) बनाकर हमें ताज़ी ऑक्सीजन देती है।",
            "hinglish": "Green leaf ko ek chhota kitchen samjho! Sunlight gas stove ki heat hai, roots pipe se paani laati hain, hawa se CO₂ milti hai, aur leaf glucose banakar humein fresh oxygen deti hai.",
        },
        example_explanation={
            "en": "Like a tulsi or money plant on your balcony: when kept in bright morning sunlight and watered at the soil, its green leaves stay healthy because they can make food; in a dark cupboard, leaves turn pale.",
            "hi": "जैसे घर की बालकनी में तुलसी का पौधा: जब उसे धूप और मिट्टी में पानी मिलता है, तो वह हरा-भरा रहता है क्योंकि पत्तियाँ भोजन बना पाती हैं; अंधेरे कमरे में पत्ते पीले पड़ जाते हैं।",
            "hinglish": "Jaise ghar ki balcony mein Tulsi ka paudha: jab dhoop aur paani milta hai toh woh healthy rehta hai kyunki leaves food bana paati hain; dark room mein leaves peeli pad jaati hain.",
        },
        sample_questions=[
            "Explain photosynthesis in Hindi",
            "How do plants make food using sunlight?",
            "Prakash sanshleshan kya hota hai?",
        ],
        quiz=[
            QuizQuestionTemplate(
                id="photo-q1",
                concept_tag="chlorophyll",
                correct_index=1,
                prompt={
                    "en": "Which green pigment in leaves traps sunlight energy for photosynthesis?",
                    "hi": "पत्तियों में कौन-सा हरा वर्णक सूर्य के प्रकाश की ऊर्जा को पकड़ता है?",
                    "hinglish": "Leaves mein kaun sa green pigment sunlight energy ko trap karta hai?",
                },
                options={
                    "en": ["Haemoglobin", "Chlorophyll", "Starch", "Nitrogen"],
                    "hi": ["हीमोग्लोबिन", "क्लोरोफिल", "स्टार्च", "नाइट्रोजन"],
                    "hinglish": ["Haemoglobin", "Chlorophyll", "Starch", "Nitrogen"],
                },
                hint={
                    "en": "It is the pigment that gives leaves their green colour.",
                    "hi": "इसी के कारण पत्तियों का रंग हरा होता है।",
                    "hinglish": "Isi ki wajah se leaves green dikhti hain.",
                },
                explanation={
                    "en": "Chlorophyll absorbs solar energy in green leaves; haemoglobin carries oxygen in human blood.",
                    "hi": "क्लोरोफिल हरी पत्तियों में सौर ऊर्जा सोखता है।",
                    "hinglish": "Chlorophyll green leaves mein sunlight energy absorb karta hai.",
                },
            ),
            QuizQuestionTemplate(
                id="photo-q2",
                concept_tag="stomata",
                correct_index=2,
                prompt={
                    "en": "Through which tiny pores on leaves does carbon dioxide enter?",
                    "hi": "पत्तियों के किन छोटे छिद्रों से कार्बन डाइऑक्साइड अंदर जाती है?",
                    "hinglish": "Leaves ke kin chhote pores se carbon dioxide (CO₂) andar aati hai?",
                },
                options={
                    "en": ["Root hairs", "Xylem tubes", "Stomata", "Petals"],
                    "hi": ["मूल रोम", "जाइलम नलिकाएँ", "स्टोमेटा (रंध्र)", "पंखुड़ियाँ"],
                    "hinglish": ["Root hairs", "Xylem tubes", "Stomata", "Petals"],
                },
                hint={
                    "en": "They are microscopic openings mostly on the underside of leaves.",
                    "hi": "ये पत्ती की निचली सतह पर पाए जाने वाले सूक्ष्म छिद्र हैं।",
                    "hinglish": "Yeh leaf ke neeche wale hisse par microscopic pores hote hain.",
                },
                explanation={
                    "en": "Stomata allow CO₂ gas to enter and oxygen gas to exit the leaf.",
                    "hi": "स्टोमेटा (रंध्र) से CO₂ अंदर आती है और ऑक्सीजन बाहर निकलती है।",
                    "hinglish": "Stomata se CO₂ andar jaati hai aur oxygen bahar nikalti hai.",
                },
            ),
            QuizQuestionTemplate(
                id="photo-q3",
                concept_tag="products",
                correct_index=0,
                prompt={
                    "en": "What are the two main products of photosynthesis?",
                    "hi": "प्रकाश संश्लेषण के दो मुख्य उत्पाद क्या हैं?",
                    "hinglish": "Photosynthesis ke 2 main products kya hote hain?",
                },
                options={
                    "en": ["Glucose and Oxygen", "Water and Salt", "Carbon dioxide and Nitrogen", "Soil and Minerals"],
                    "hi": ["ग्लूकोज़ और ऑक्सीजन", "पानी और नमक", "कार्बन डाइऑक्साइड और नाइट्रोजन", "मिट्टी और खनिज"],
                    "hinglish": ["Glucose aur Oxygen", "Water aur Salt", "CO₂ aur Nitrogen", "Soil aur Minerals"],
                },
                hint={
                    "en": "One feeds the plant, and the other helps humans and animals breathe.",
                    "hi": "एक पौधे का भोजन है और दूसरी गैस हम साँस में लेते हैं।",
                    "hinglish": "Ek plant ka food hai aur doosri gas hum breathe karte hain.",
                },
                explanation={
                    "en": "Plants produce glucose (food) and release oxygen (O₂) during photosynthesis.",
                    "hi": "पौधे भोजन के रूप में ग्लूकोज़ बनाते हैं और ऑक्सीजन छोड़ते हैं।",
                    "hinglish": "Plants glucose (food) banate hain aur oxygen release karte hain.",
                },
            ),
            QuizQuestionTemplate(
                id="photo-q4",
                concept_tag="roots_water",
                correct_index=3,
                prompt={
                    "en": "Which part of the plant absorbs water from the soil for photosynthesis?",
                    "hi": "पौधे का कौन-सा भाग मिट्टी से पानी सोखता है?",
                    "hinglish": "Plant ka kaun sa part soil se paani absorb karta hai?",
                },
                options={
                    "en": ["Flowers", "Stomata", "Seeds", "Roots"],
                    "hi": ["फूल", "रंध्र", "बीज", "जड़ें"],
                    "hinglish": ["Flowers", "Stomata", "Seeds", "Roots"],
                },
                hint={
                    "en": "This part grows underground in the soil.",
                    "hi": "यह भाग ज़मीन के अंदर मिट्टी में होता है।",
                    "hinglish": "Yeh hissa zameen ke andar soil mein hota hai.",
                },
                explanation={
                    "en": "Roots absorb water and minerals from soil and send them up through the stem.",
                    "hi": "जड़ें मिट्टी से पानी सोखकर तने के ज़रिए पत्तियों तक भेजती हैं।",
                    "hinglish": "Roots soil se paani soak karke stem ke through leaves tak bhejti hain.",
                },
            ),
        ],
    ),
    CurriculumTopic(
        slug="fractions-and-ratios",
        title="Fractions & Equivalent Parts",
        subject="Mathematics",
        class_level=6,
        keywords=[
            "fraction",
            "fractions",
            "numerator",
            "denominator",
            "equivalent",
            "bhinn",
            "ansh",
            "har",
            "math",
            "pizza",
            "half",
            "quarter",
            "भिन्न",
            "अंश",
        ],
        visual_component="fraction_visualizer",
        alternate_visual_component="grammar_sentence",
        renderer="svg",
        visual_subtitle={
            "en": "Interactive Fraction Bar & Circle: Explore Numerator and Denominator",
            "hi": "इंटरैक्टिव भिन्न मॉडल: अंश (Numerator) और हर (Denominator) समझें",
            "hinglish": "Interactive Fraction Lab: Numerator aur Denominator live dekho",
        },
        visual_props={"numerator": 3, "denominator": 4},
        summary={
            "en": "A fraction represents equal parts of a whole. The denominator (bottom) tells total equal parts, and the numerator (top) tells how many parts are selected.",
            "hi": "भिन्न किसी पूरी वस्तु के बराबर भागों को दिखाती है। नीचे का हर (Denominator) कुल बराबर हिस्से बताता है और ऊपर का अंश (Numerator) चुने गए हिस्से।",
            "hinglish": "Fraction kisi whole cheez ke equal parts dikhata hai. Neeche wala denominator total equal parts batata hai aur upar wala numerator selected parts.",
        },
        steps=[
            CurriculumStepTemplate(
                cue_id="step-1",
                highlight_ids=["whole-bar", "denominator-box"],
                formula_or_key_term="Denominator = Total Equal Parts",
                duration_hint_ms=4200,
                title={
                    "en": "1. Divide the Whole into Equal Parts",
                    "hi": "1. पूरी वस्तु को बराबर हिस्सों में बाँटें",
                    "hinglish": "1. Whole Ko Equal Parts Mein Baanto",
                },
                narration={
                    "en": "Suppose we have one whole roti or chocolate bar and cut it into 4 equal pieces. The bottom number, 4, is the denominator.",
                    "hi": "मान लीजिए हमारे पास एक पूरी रोटी या चॉकलेट है और हम उसके 4 बराबर टुकड़े करते हैं। नीचे लिखा 4 हर या डिनॉमिनेटर कहलाता है।",
                    "hinglish": "Maan lo hamare paas ek poori chocolate bar hai aur hum uske 4 equal pieces karte hain. Neeche wala number 4 denominator hota hai.",
                },
                display={
                    "en": "Denominator (4) = total equal parts in 1 whole.",
                    "hi": "हर (4) = एक पूरी वस्तु के कुल बराबर हिस्से।",
                    "hinglish": "Denominator (4) = 1 whole ke total equal pieces.",
                },
            ),
            CurriculumStepTemplate(
                cue_id="step-2",
                highlight_ids=["shaded-slices", "numerator-box"],
                formula_or_key_term="Numerator = Selected Parts",
                duration_hint_ms=4200,
                title={
                    "en": "2. Count the Selected Parts",
                    "hi": "2. चुने हुए हिस्सों को गिनें",
                    "hinglish": "2. Selected Parts Count Karo",
                },
                narration={
                    "en": "If you eat or shade 3 of those 4 pieces, the top number becomes 3. This top number is the numerator, giving us three-fourths: 3/4.",
                    "hi": "अगर आप उन 4 में से 3 टुकड़े लेते हैं, तो ऊपर की संख्या 3 होगी। इसे अंश या न्यूमरेटर कहते हैं, यानी 3/4।",
                    "hinglish": "Agar aap un 4 mein se 3 pieces lete ho, toh upar wala number 3 hoga. Isse numerator kehte hain, aur fraction bana 3/4.",
                },
                display={
                    "en": "Numerator (3) out of 4 equal parts -> 3/4.",
                    "hi": "4 बराबर हिस्सों में से 3 हिस्से -> 3/4।",
                    "hinglish": "4 equal parts mein se 3 parts -> 3/4.",
                },
            ),
            CurriculumStepTemplate(
                cue_id="step-3",
                highlight_ids=["equivalent-bar"],
                formula_or_key_term="3/4 = 6/8 (Equivalent!)",
                duration_hint_ms=4500,
                title={
                    "en": "3. Equivalent Fractions Cover the Same Size",
                    "hi": "3. तुल्य भिन्न बराबर हिस्सा दिखाती हैं",
                    "hinglish": "3. Equivalent Fractions Same Size Hoti Hain",
                },
                narration={
                    "en": "Notice that if each piece is split in half, 3 out of 4 becomes 6 out of 8! Both 3/4 and 6/8 cover the exact same amount.",
                    "hi": "देखिए, अगर हर टुकड़े को आधा कर दें तो 3/4, 6/8 बन जाता है, पर कुल हिस्सा बिल्कुल बराबर रहता है! इन्हें तुल्य भिन्न कहते हैं।",
                    "hinglish": "Dekho, agar har piece ko half kar dein toh 3/4 ban jaata hai 6/8, par total quantity bilkul same rehti hai! Inhe equivalent fractions kehte hain.",
                },
                display={
                    "en": "Multiply top & bottom by 2: 3/4 = 6/8.",
                    "hi": "अंश और हर दोनों को 2 से गुणा करने पर: 3/4 = 6/8।",
                    "hinglish": "Top aur bottom ko 2 se multiply karo: 3/4 = 6/8.",
                },
            ),
        ],
        check_question={
            "en": "Your turn! If a pizza is cut into 8 equal slices and you share 4 slices, what fraction is that—and what simpler fraction is it equal to?",
            "hi": "अब आपकी बारी! अगर एक पिज़्ज़ा के 8 बराबर टुकड़े हैं और आप 4 टुकड़े खाते हैं, तो यह कौन-सी भिन्न है और इसका सरल रूप क्या होगा?",
            "hinglish": "Ab aapki baari! Agar ek pizza ke 8 equal slices hain aur aap 4 slices lete ho, toh fraction kya hoga aur iska simple equivalent kya hai?",
        },
        expected_concepts=["4/8", "1/2", "half", "equal"],
        simple_explanation={
            "en": "A fraction is just 'how many pieces you took' over 'how many equal pieces the whole was cut into'.",
            "hi": "भिन्न का सीधा मतलब है: ऊपर 'जितने टुकड़े आपने लिए', और नीचे 'कुल कितने बराबर टुकड़े थे'।",
            "hinglish": "Fraction ka simple rule: upar 'kitne pieces liye' aur neeche 'total kitne equal pieces the'.",
        },
        example_explanation={
            "en": "Think of a 1-litre bottle filled halfway: 500 ml out of 1000 ml is 500/1000, which equals 1/2 a litre!",
            "hi": "1 लीटर की आधी भरी बोतल सोचिए: 1000 मिली में से 500 मिली मतलब 500/1000, जो 1/2 लीटर के बराबर है!",
            "hinglish": "1 litre ki half-filled bottle socho: 1000 ml mein se 500 ml matlab 500/1000, jo 1/2 litre ke barabar hai!",
        },
        sample_questions=[
            "Explain fractions and numerator denominator",
            "What are equivalent fractions?",
            "Bhinn aur ansh har samjhao Hinglish mein",
        ],
        quiz=[
            QuizQuestionTemplate(
                id="frac-q1",
                concept_tag="denominator",
                correct_index=1,
                prompt={
                    "en": "In the fraction 5/8, what does the number 8 tell us?",
                    "hi": "भिन्न 5/8 में संख्या 8 क्या बताती है?",
                    "hinglish": "Fraction 5/8 mein number 8 kya batata hai?",
                },
                options={
                    "en": ["Parts eaten", "Total equal parts in the whole", "Number of wholes", "Remainder"],
                    "hi": ["खाए गए हिस्से", "कुल बराबर हिस्से", "पूरी वस्तुओं की संख्या", "शेषफल"],
                    "hinglish": ["Selected parts", "Total equal parts in 1 whole", "Whole objects", "Remainder"],
                },
                hint={
                    "en": "8 is the denominator at the bottom.",
                    "hi": "8 नीचे लिखा गया हर (Denominator) है।",
                    "hinglish": "8 neeche wala denominator hai.",
                },
                explanation={
                    "en": "The denominator (bottom number) always tells the total equal parts that make 1 whole.",
                    "hi": "हर (नीचे की संख्या) हमेशा कुल बराबर हिस्सों को दर्शाता है।",
                    "hinglish": "Denominator hamesha 1 whole ke total equal parts batata hai.",
                },
            ),
            QuizQuestionTemplate(
                id="frac-q2",
                concept_tag="equivalent",
                correct_index=2,
                prompt={
                    "en": "Which fraction is equivalent to 1/2?",
                    "hi": "निम्नलिखित में से कौन-सी भिन्न 1/2 के तुल्य (बराबर) है?",
                    "hinglish": "Inmein se kaun sa fraction 1/2 ke equivalent hai?",
                },
                options={
                    "en": ["2/5", "3/4", "4/8", "5/6"],
                    "hi": ["2/5", "3/4", "4/8", "5/6"],
                    "hinglish": ["2/5", "3/4", "4/8", "5/6"],
                },
                hint={
                    "en": "Look for a fraction where the top number is half of the bottom number.",
                    "hi": "वह भिन्न चुनें जिसमें ऊपर की संख्या नीचे की संख्या की ठीक आधी हो।",
                    "hinglish": "Woh fraction dhoondho jisme numerator denominator ka exactly half ho.",
                },
                explanation={
                    "en": "4 is half of 8, so multiplying 1/2 by 4/4 gives 4/8.",
                    "hi": "4, 8 का आधा है, इसलिए 4/8 = 1/2।",
                    "hinglish": "4, 8 ka half hai, isliye 4/8 = 1/2.",
                },
            ),
            QuizQuestionTemplate(
                id="frac-q3",
                concept_tag="addition_like",
                correct_index=0,
                prompt={
                    "en": "What is 2/7 + 3/7?",
                    "hi": "2/7 + 3/7 का मान क्या होगा?",
                    "hinglish": "2/7 + 3/7 kitna hota hai?",
                },
                options={
                    "en": ["5/7", "5/14", "6/7", "1/7"],
                    "hi": ["5/7", "5/14", "6/7", "1/7"],
                    "hinglish": ["5/7", "5/14", "6/7", "1/7"],
                },
                hint={
                    "en": "When denominators are the same, add only the numerators!",
                    "hi": "जब हर समान हों, तो केवल अंशों को जोड़ें और हर वही रखें।",
                    "hinglish": "Jab denominators same hon, sirf numerators add karte hain!",
                },
                explanation={
                    "en": "With like fractions, keep denominator 7 and add 2 + 3 = 5, giving 5/7.",
                    "hi": "समान हर होने पर हर 7 रहेगा और अंश 2 + 3 = 5 होगा, यानी 5/7।",
                    "hinglish": "Same denominator 7 rakho aur 2 + 3 = 5, toh answer 5/7.",
                },
            ),
        ],
    ),
    CurriculumTopic(
        slug="water-cycle",
        title="The Water Cycle (Evaporation to Rain)",
        subject="Science",
        class_level=6,
        keywords=[
            "water cycle",
            "evaporation",
            "condensation",
            "precipitation",
            "rain",
            "clouds",
            "jal chakra",
            "barish",
            "जल चक्र",
            "वाष्पीकरण",
            "संघनन",
        ],
        visual_component="water_cycle",
        alternate_visual_component="photosynthesis",
        renderer="svg",
        visual_subtitle={
            "en": "Animated Nature Loop: Sun -> Evaporation -> Clouds -> Rain -> Rivers",
            "hi": "जल चक्र: सूर्य की गर्मी -> वाष्पीकरण -> बादल -> वर्षा -> नदियाँ",
            "hinglish": "Water Cycle Loop: Sun Heat -> Evaporation -> Clouds -> Barish -> Rivers",
        },
        visual_props={"showLabels": True},
        summary={
            "en": "The water cycle continuously moves Earth's water through evaporation, condensation into clouds, precipitation as rain, and collection back into rivers and oceans.",
            "hi": "जल चक्र में पृथ्वी का पानी सूर्य की गर्मी से भाप बनकर ऊपर उठता है, बादल बनता है, बारिश के रूप में गिरता है और फिर नदियों व समुद्र में लौट आता है।",
            "hinglish": "Water cycle mein dhoop se paani bhap (vapour) bankar upar jaata hai, clouds bante hain, barish hoti hai, aur paani wapas rivers/oceans mein aata hai.",
        },
        steps=[
            CurriculumStepTemplate(
                cue_id="step-1",
                highlight_ids=["sun", "evaporation-arrows", "ocean"],
                formula_or_key_term="Evaporation (Liquid -> Vapour)",
                duration_hint_ms=4200,
                title={
                    "en": "1. Evaporation by Sun's Heat",
                    "hi": "1. सूर्य की गर्मी से वाष्पीकरण",
                    "hinglish": "1. Dhoop Se Evaporation",
                },
                narration={
                    "en": "The sun heats water in rivers, lakes, and oceans, turning liquid water into invisible water vapour that rises into the sky.",
                    "hi": "सूर्य की गर्मी से नदियों, तालाबों और समुद्र का पानी भाप (जलवाष्प) बनकर ऊपर आकाश में उठता है। इसे वाष्पीकरण कहते हैं।",
                    "hinglish": "Sun ki heat se rivers aur oceans ka paani water vapour bankar upar aasman mein jaata hai. Isse evaporation kehte hain.",
                },
                display={
                    "en": "Heat turns liquid water into rising water vapour.",
                    "hi": "गर्मी से पानी भाप बनकर ऊपर उठता है।",
                    "hinglish": "Heat se liquid water vapour bankar upar uthta hai.",
                },
            ),
            CurriculumStepTemplate(
                cue_id="step-2",
                highlight_ids=["clouds", "condensation-droplets"],
                formula_or_key_term="Condensation (Vapour -> Droplets)",
                duration_hint_ms=4200,
                title={
                    "en": "2. Condensation Forms Clouds",
                    "hi": "2. संघनन से बादल बनते हैं",
                    "hinglish": "2. Condensation Se Clouds Bante Hain",
                },
                narration={
                    "en": "High in the cool sky, water vapour cools down and condenses into millions of tiny water droplets that group together as clouds.",
                    "hi": "ऊपर ठंडी हवा में जाकर यह भाप ठंडी होती है और पानी की नन्ही बूँदों में बदलकर बादल बनाती है। इसे संघनन कहते हैं।",
                    "hinglish": "Upar thandi hawa mein yeh vapour cool hokar tiny water droplets banata hai, jo milkar clouds banate hain. Isse condensation kehte hain.",
                },
                display={
                    "en": "Cooling vapour condenses into cloud droplets.",
                    "hi": "ठंडी भाप बूँदों में बदलकर बादल बनाती है।",
                    "hinglish": "Vapour thanda hokar cloud droplets banta hai.",
                },
            ),
            CurriculumStepTemplate(
                cue_id="step-3",
                highlight_ids=["raindrops", "clouds"],
                formula_or_key_term="Precipitation (Rain / Snow)",
                duration_hint_ms=4200,
                title={
                    "en": "3. Precipitation (Rain Falls)",
                    "hi": "3. वर्षण — बारिश का गिरना",
                    "hinglish": "3. Precipitation — Barish Girna",
                },
                narration={
                    "en": "When cloud droplets join and become too heavy to float, they fall back to Earth as rain, hail, or snow—this is precipitation.",
                    "hi": "जब बादल की बूँदें मिलकर भारी हो जाती हैं, तो वे बारिश या बर्फ के रूप में धरती पर गिरती हैं।",
                    "hinglish": "Jab cloud droplets milkar heavy ho jaati hain, toh woh barish ya snow bankar neeche girti hain—isse precipitation kehte hain.",
                },
                display={
                    "en": "Heavy droplets fall as rain (precipitation).",
                    "hi": "भारी बूँदें वर्षा के रूप में धरती पर गिरती हैं।",
                    "hinglish": "Heavy droplets barish bankar zameen par girti hain.",
                },
            ),
            CurriculumStepTemplate(
                cue_id="step-4",
                highlight_ids=["river-flow", "ocean"],
                formula_or_key_term="Collection & Continuous Cycle",
                duration_hint_ms=4000,
                title={
                    "en": "4. Collection Back to Rivers & Seas",
                    "hi": "4. नदियों और समुद्र में जल संग्रह",
                    "hinglish": "4. Collection — Wapas Rivers Aur Oceans Mein",
                },
                narration={
                    "en": "Rainwater flows through streams and rivers back into lakes, groundwater, and oceans—ready for the cycle to repeat!",
                    "hi": "बारिश का पानी नदियों से बहकर फिर झीलों, भूजल और समुद्र में जमा हो जाता है, और जल चक्र चलता रहता है।",
                    "hinglish": "Barish ka paani rivers aur groundwater se hokar wapas oceans mein mil jaata hai, aur yeh cycle chalta rehta hai!",
                },
                display={
                    "en": "Rivers carry rainwater back to oceans.",
                    "hi": "नदियाँ बारिश का पानी वापस समुद्र में लाती हैं।",
                    "hinglish": "Rivers barish ka paani wapas ocean tak le jaati hain.",
                },
            ),
        ],
        check_question={
            "en": "Think carefully! When water vapour cools high up in the sky to form clouds, what is that process called?",
            "hi": "ध्यान से बताइए! जब आकाश में ऊपर जाकर भाप ठंडी होकर बादल बनाती है, तो उस प्रक्रिया को क्या कहते हैं?",
            "hinglish": "Dhyan se batao! Jab aasman mein upar jaakar water vapour cool hokar clouds banata hai, us process ko kya kehte hain?",
        },
        expected_concepts=["condensation", "cool", "clouds", "droplets"],
        simple_explanation={
            "en": "Water goes UP as warm steam, cools into clouds, falls DOWN as rain, and runs back to rivers!",
            "hi": "पानी गर्मी से भाप बनकर ऊपर जाता है, ठंडा होकर बादल बनता है, बारिश बनकर नीचे आता है और नदियों में मिल जाता है!",
            "hinglish": "Paani garmi se bhap bankar upar jaata hai, cool hokar cloud banta hai, aur barish bankar wapas neeche aata hai!",
        },
        example_explanation={
            "en": "Just like a cold steel glass of nimbu-pani gets tiny water drops on the outside—air vapour touches the cold surface and condenses!",
            "hi": "जैसे ठंडे नींबू-पानी के गिलास के बाहर पानी की नन्ही बूँदें जम जाती हैं—वही संघनन (condensation) है!",
            "hinglish": "Jaise thande nimbu-paani ke glass ke bahar chhoti water drops aa jaati hain—wahi condensation hai!",
        },
        sample_questions=[
            "Explain the water cycle step by step",
            "What is condensation in the water cycle?",
            "Jal chakra aur barish kaise hoti hai?",
        ],
        quiz=[
            QuizQuestionTemplate(
                id="water-q1",
                concept_tag="evaporation",
                correct_index=0,
                prompt={
                    "en": "Which process turns liquid river water into rising water vapour?",
                    "hi": "नदी के पानी को भाप में बदलने वाली प्रक्रिया क्या कहलाती है?",
                    "hinglish": "River ke paani ko water vapour mein badalne wali process kya hai?",
                },
                options={
                    "en": ["Evaporation", "Condensation", "Precipitation", "Filtration"],
                    "hi": ["वाष्पीकरण", "संघनन", "वर्षण", "छानना"],
                    "hinglish": ["Evaporation", "Condensation", "Precipitation", "Filtration"],
                },
                hint={
                    "en": "Wet clothes drying in the sun is the same process!",
                    "hi": "धूप में गीले कपड़ों का सूखना इसी प्रक्रिया का उदाहरण है।",
                    "hinglish": "Dhoop mein geele kapde sukhna isi process ka example hai!",
                },
                explanation={
                    "en": "Evaporation happens when heat turns liquid water into water vapour.",
                    "hi": "सूर्य की गर्मी से पानी का भाप बनना वाष्पीकरण कहलाता है।",
                    "hinglish": "Heat se liquid water ka vapour banna evaporation kehlata hai.",
                },
            ),
            QuizQuestionTemplate(
                id="water-q2",
                concept_tag="condensation",
                correct_index=1,
                prompt={
                    "en": "How do clouds form in the sky?",
                    "hi": "आकाश में बादल कैसे बनते हैं?",
                    "hinglish": "Sky mein clouds kaise bante hain?",
                },
                options={
                    "en": ["Smoke from factories", "Water vapour cools and condenses into tiny droplets", "Ocean waves splash up", "Ice melts in space"],
                    "hi": ["कारखानों के धुएँ से", "भाप के ठंडे होकर नन्ही बूँदों में बदलने से", "समुद्र की लहरों से", "अंतरिक्ष में बर्फ पिघलने से"],
                    "hinglish": ["Factory smoke se", "Water vapour cool hokar tiny droplets mein condense hota hai", "Ocean waves se", "Ice melt hone se"],
                },
                hint={
                    "en": "Air gets colder higher up in the atmosphere.",
                    "hi": "ऊँचाई पर जाने पर हवा ठंडी होती जाती है।",
                    "hinglish": "Upar jaane par hawa thandi hoti hai.",
                },
                explanation={
                    "en": "Rising water vapour cools at high altitudes and condenses into tiny droplets forming clouds.",
                    "hi": "ऊपर जाकर जलवाष्प ठंडी होती है और संघनन से बादल बनते हैं।",
                    "hinglish": "Upar jaakar vapour cool hota hai aur condense hokar clouds banata hai.",
                },
            ),
        ],
    ),
    CurriculumTopic(
        slug="electric-circuit",
        title="Electric Circuits & Current Flow",
        subject="Science",
        class_level=7,
        keywords=[
            "electric circuit",
            "circuit",
            "bulb",
            "battery",
            "switch",
            "current",
            "electricity",
            "conductor",
            "bijli",
            "विद्युत परिपथ",
        ],
        visual_component="electric_circuit",
        alternate_visual_component="photosynthesis",
        renderer="svg",
        visual_subtitle={
            "en": "Interactive Circuit Lab: Toggle the Switch to See Electron Flow & Bulb Glow",
            "hi": "विद्युत परिपथ प्रयोगशाला: स्विच बंद करें और धारा प्रवाह देखें",
            "hinglish": "Interactive Circuit Lab: Switch ON/OFF karke bulb glow dekho",
        },
        visual_props={"initialClosed": True},
        summary={
            "en": "An electric current flows only through a complete (closed) circuit from a cell/battery through wires and a switch to light up a bulb.",
            "hi": "विद्युत धारा केवल एक पूर्ण (बंद) परिपथ में बैटरी से तारों और स्विच के रास्ते प्रवाहित होकर बल्ब को जलाती है।",
            "hinglish": "Electric current sirf ek complete (closed) circuit mein hi flow karta hai—battery se wire aur switch ke through bulb tak.",
        },
        steps=[
            CurriculumStepTemplate(
                cue_id="step-1",
                highlight_ids=["battery"],
                formula_or_key_term="Cell / Battery = Energy Source",
                duration_hint_ms=4000,
                title={
                    "en": "1. The Battery Provides Electrical Push",
                    "hi": "1. बैटरी विद्युत ऊर्जा देती है",
                    "hinglish": "1. Battery Power Deti Hai",
                },
                narration={
                    "en": "Every simple circuit starts with an electric cell or battery, which has a positive (+) and negative (-) terminal to push charges.",
                    "hi": "हर सरल परिपथ की शुरुआत एक सेल या बैटरी से होती है, जिसके धनात्मक (+) और ऋणात्मक (-) सिरे धारा को आगे बढ़ाते हैं।",
                    "hinglish": "Har simple circuit ek cell ya battery se start hota hai, jisme positive (+) aur negative (-) terminals hote hain.",
                },
                display={
                    "en": "Battery (+ / -) supplies electrical energy.",
                    "hi": "बैटरी (+ / -) विद्युत ऊर्जा का स्रोत है।",
                    "hinglish": "Battery (+ / -) electric push deti hai.",
                },
            ),
            CurriculumStepTemplate(
                cue_id="step-2",
                highlight_ids=["switch", "wires"],
                formula_or_key_term="Closed Switch = Complete Path",
                duration_hint_ms=4200,
                title={
                    "en": "2. Switch Closes the Conducting Path",
                    "hi": "2. स्विच परिपथ को पूरा (बंद) करता है",
                    "hinglish": "2. Switch Path Ko Complete Karta Hai",
                },
                narration={
                    "en": "Copper wires carry current cleanly. When the switch is closed (ON), the loop has no gap so charges can travel all the way around.",
                    "hi": "ताँबे के तार धारा को आसानी से ले जाते हैं। जब स्विच बंद (ON) होता है, तो रास्ता पूरा हो जाता है और कहीं कोई रुकावट नहीं रहती।",
                    "hinglish": "Copper wires conductor hoti hain. Jab switch closed (ON) hota hai, toh loop complete ho jaata hai aur gap nahi rehta.",
                },
                display={
                    "en": "Closed switch completes the conducting loop.",
                    "hi": "बंद स्विच (ON) परिपथ को जोड़ता है।",
                    "hinglish": "Closed switch (ON) loop ko complete karta hai.",
                },
            ),
            CurriculumStepTemplate(
                cue_id="step-3",
                highlight_ids=["bulb", "current-dots"],
                formula_or_key_term="Closed Loop -> Bulb Glows",
                duration_hint_ms=4200,
                title={
                    "en": "3. Current Flows and Lights the Bulb",
                    "hi": "3. धारा प्रवाहित होती है और बल्ब जलता है",
                    "hinglish": "3. Current Flow Hota Hai Aur Bulb Glow Karta Hai",
                },
                narration={
                    "en": "As electric current passes through the bulb's thin filament, electrical energy changes into light and heat—making the bulb glow!",
                    "hi": "जब विद्युत धारा बल्ब के पतले फिलामेंट से गुज़रती है, तो वह प्रकाश और ऊष्मा में बदल जाती है और बल्ब चमक उठता है!",
                    "hinglish": "Jab current bulb ke filament se guzarta hai, toh woh light aur heat mein badal jaata hai aur bulb glow karta hai!",
                },
                display={
                    "en": "Complete circuit -> current flows -> bulb lights up!",
                    "hi": "पूर्ण परिपथ -> धारा प्रवाह -> बल्ब चमकता है!",
                    "hinglish": "Complete circuit -> current flow -> bulb ON!",
                },
            ),
        ],
        check_question={
            "en": "What happens if a wire breaks or the switch is opened in our circuit—will the bulb still glow, and why?",
            "hi": "अगर परिपथ का कोई तार टूट जाए या स्विच खुला (OFF) हो, तो क्या बल्ब जलेगा? क्यों?",
            "hinglish": "Agar circuit ka ek wire break ho jaye ya switch open (OFF) ho, toh kya bulb chalega aur kyun?",
        },
        expected_concepts=["no", "open", "broken", "incomplete", "gap"],
        simple_explanation={
            "en": "Think of electricity like cars on a circular bridge: if the bridge is open in the middle, cars stop and the bulb stays off!",
            "hi": "बिजली को एक गोल पुल पर चलती गाड़ियों जैसा समझें: अगर पुल बीच से खुला हो, तो गाड़ियाँ रुक जाएँगी और बल्ब नहीं जलेगा।",
            "hinglish": "Current ko ek circular bridge par cars jaisa samjho: agar bridge beech mein open hai toh cars ruk jayengi aur bulb nahi jalega!",
        },
        example_explanation={
            "en": "Just like a torchlight: pressing the torch slider pushes a metal strip to touch the battery contact, closing the circuit so the LED glows.",
            "hi": "बिल्कुल टॉर्च की तरह: बटन खिसकाने पर अंदर की धातु की पट्टी जुड़ती है, परिपथ पूरा होता है और टॉर्च जलती है।",
            "hinglish": "Jaise ghar ki torch: button ON karne par andar metal strip contact banati hai, circuit close hota hai aur light chalti hai.",
        },
        sample_questions=[
            "How does an electric circuit work?",
            "Why does a bulb not glow in an open circuit?",
            "Electric circuit aur switch kaise kaam karta hai?",
        ],
        quiz=[
            QuizQuestionTemplate(
                id="elec-q1",
                concept_tag="closed_circuit",
                correct_index=2,
                prompt={
                    "en": "When will a bulb glow in a simple circuit?",
                    "hi": "एक सरल परिपथ में बल्ब कब जलेगा?",
                    "hinglish": "Ek simple circuit mein bulb kab glow karega?",
                },
                options={
                    "en": ["When the switch is open", "When one wire is disconnected", "When the circuit is closed and complete", "Without any cell/battery"],
                    "hi": ["जब स्विच खुला हो", "जब एक तार अलग हो", "जब परिपथ बंद और पूर्ण हो", "बिना बैटरी के"],
                    "hinglish": ["Jab switch open ho", "Jab ek wire disconnected ho", "Jab circuit closed aur complete ho", "Bina battery ke"],
                },
                hint={
                    "en": "Current needs an unbroken path from + to - terminal.",
                    "hi": "विद्युत धारा को बिना टूटे पूरे रास्ते की ज़रूरत होती है।",
                    "hinglish": "Current ko ek unbroken complete path chahiye.",
                },
                explanation={
                    "en": "Only a closed, unbroken circuit allows electric current to flow through the bulb.",
                    "hi": "केवल बंद और पूर्ण परिपथ में ही धारा प्रवाहित हो सकती है।",
                    "hinglish": "Sirf closed circuit mein hi current flow hota hai.",
                },
            ),
            QuizQuestionTemplate(
                id="elec-q2",
                concept_tag="conductors",
                correct_index=0,
                prompt={
                    "en": "Which material is a good conductor of electricity used inside wires?",
                    "hi": "तारों के अंदर बिजली ले जाने के लिए कौन-सा सुचालक उपयोग होता है?",
                    "hinglish": "Wires ke andar current flow ke liye kaun sa conductor use hota hai?",
                },
                options={
                    "en": ["Copper", "Rubber", "Plastic", "Dry wood"],
                    "hi": ["ताँबा (कॉपर)", "रबर", "प्लास्टिक", "सूखी लकड़ी"],
                    "hinglish": ["Copper", "Rubber", "Plastic", "Dry wood"],
                },
                hint={
                    "en": "Plastic covers the outside for safety, while a metal sits inside.",
                    "hi": "प्लास्टिक सुरक्षा के लिए बाहर होता है, अंदर धातु का तार होता है।",
                    "hinglish": "Plastic safety ke liye bahar hota hai, andar ek metal hota hai.",
                },
                explanation={
                    "en": "Copper is a metal conductor that lets electric current flow easily; rubber and plastic are insulators.",
                    "hi": "ताँबा एक अच्छा सुचालक है जबकि रबर और प्लास्टिक कुचालक हैं।",
                    "hinglish": "Copper ek conductor hai, aur rubber/plastic insulators hote hain.",
                },
            ),
        ],
    ),
    CurriculumTopic(
        slug="solar-system",
        title="The Solar System & Planetary Orbits",
        subject="Social Science",
        class_level=6,
        keywords=[
            "solar system",
            "planets",
            "sun",
            "earth",
            "orbit",
            "mars",
            "jupiter",
            "saur mandal",
            "grah",
            "सौर मंडल",
            "पृथ्वी",
            "सूर्य",
        ],
        visual_component="solar_system_3d",
        alternate_visual_component="water_cycle",
        renderer="threejs",
        visual_subtitle={
            "en": "3D Solar System Explorer: Drag to Orbit Planets Around the Sun",
            "hi": "3D सौर मंडल: सूर्य के चारों ओर ग्रहों की कक्षाएँ देखें",
            "hinglish": "3D Solar System: Drag karke dekho planets Sun ke around kaise ghoomte hain",
        },
        visual_props={"focusPlanet": "Earth"},
        summary={
            "en": "Our Solar System has the Sun at the center and eight planets—Mercury, Venus, Earth, Mars, Jupiter, Saturn, Uranus, and Neptune—revolving around it in elliptical orbits.",
            "hi": "हमारे सौर मंडल के केंद्र में सूर्य है और आठों ग्रह—बुध, शुक्र, पृथ्वी, मंगल, बृहस्पति, शनि, अरुण और वरुण—अपनी कक्षाओं में उसकी परिक्रमा करते हैं।",
            "hinglish": "Hamare Solar System ke center mein Sun hai aur 8 planets apni fixed orbits mein Sun ke around revolve karte hain.",
        },
        steps=[
            CurriculumStepTemplate(
                cue_id="step-1",
                highlight_ids=["sun-core"],
                formula_or_key_term="Sun = Gravitational Center",
                duration_hint_ms=4200,
                title={
                    "en": "1. The Sun Holds the System Together",
                    "hi": "1. सूर्य सौर मंडल के केंद्र में है",
                    "hinglish": "1. Sun Center Mein Hai Aur Sabko Kheenchta Hai",
                },
                narration={
                    "en": "The Sun is a huge star at the center of our solar system. Its strong gravity keeps all eight planets moving in steady orbits around it.",
                    "hi": "सूर्य हमारे सौर मंडल के केंद्र में स्थित एक विशाल तारा है। इसका गुरुत्वाकर्षण सभी आठ ग्रहों को अपनी कक्षा में बाँधे रखता है।",
                    "hinglish": "Sun hamare solar system ke center mein ek bada star hai. Iski gravity sabhi 8 planets ko apni orbits mein rakhti hai.",
                },
                display={
                    "en": "Sun's gravity anchors all 8 planetary orbits.",
                    "hi": "सूर्य का गुरुत्वाकर्षण सभी ग्रहों को कक्षा में रखता है।",
                    "hinglish": "Sun ki gravity sabhi 8 planets ko orbit mein rakhti hai.",
                },
            ),
            CurriculumStepTemplate(
                cue_id="step-2",
                highlight_ids=["inner-planets", "earth"],
                formula_or_key_term="Mercury, Venus, Earth, Mars",
                duration_hint_ms=4400,
                title={
                    "en": "2. Inner Rocky Planets & Earth",
                    "hi": "2. आंतरिक चट्टानी ग्रह और पृथ्वी",
                    "hinglish": "2. Inner Rocky Planets Aur Hamari Earth",
                },
                narration={
                    "en": "Close to the Sun are the four rocky planets: Mercury, Venus, our blue home Earth (third from the Sun), and red Mars.",
                    "hi": "सूर्य के पास चार चट्टानी ग्रह हैं: बुध, शुक्र, हमारी नीली पृथ्वी (तीसरे स्थान पर), और लाल मंगल ग्रह।",
                    "hinglish": "Sun ke paas 4 rocky planets hain: Mercury, Venus, hamari blue Earth (3rd planet), aur red Mars.",
                },
                display={
                    "en": "Earth is the 3rd planet—unique for liquid water & life.",
                    "hi": "पृथ्वी तीसरे स्थान पर है और जीवन के लिए अनूठी है।",
                    "hinglish": "Earth 3rd planet hai jahan paani aur life dono hain.",
                },
            ),
            CurriculumStepTemplate(
                cue_id="step-3",
                highlight_ids=["outer-planets", "saturn"],
                formula_or_key_term="Jupiter, Saturn, Uranus, Neptune",
                duration_hint_ms=4400,
                title={
                    "en": "3. Outer Gas & Ice Giants",
                    "hi": "3. बाहरी विशाल ग्रह",
                    "hinglish": "3. Outer Giant Planets",
                },
                narration={
                    "en": "Farther out are the giant planets: massive Jupiter, ringed Saturn, and icy Uranus and Neptune—taking many Earth years to finish one orbit.",
                    "hi": "बाहर की ओर विशाल ग्रह हैं: सबसे बड़ा बृहस्पति, छल्लों वाला शनि, तथा अरुण और वरुण—जो एक चक्कर लगाने में कई साल लेते हैं।",
                    "hinglish": "Bahar ke orbits mein giant planets hain: sabse bada Jupiter, rings wala Saturn, aur thande Uranus & Neptune.",
                },
                display={
                    "en": "Outer planets have wider orbits and longer years.",
                    "hi": "बाहरी ग्रहों की कक्षाएँ बड़ी और वर्ष लंबे होते हैं।",
                    "hinglish": "Outer planets ki orbits badi hoti hain.",
                },
            ),
        ],
        check_question={
            "en": "Which planet is the third from the Sun, and what keeps all planets moving in their orbits instead of flying off into space?",
            "hi": "सूर्य से तीसरे स्थान पर कौन-सा ग्रह है, और कौन-सी शक्ति सभी ग्रहों को अपनी कक्षा में रखती है?",
            "hinglish": "Sun se 3rd number par kaun sa planet hai, aur kaun si force sabhi planets ko unki orbit mein rakhti hai?",
        },
        expected_concepts=["earth", "gravity", "sun"],
        simple_explanation={
            "en": "Imagine swinging a ball on a string: the Sun's invisible gravity acts like the string pulling the planets in smooth circular paths.",
            "hi": "कल्पना करें कि आप डोरी से बँधी गेंद घुमा रहे हैं: सूर्य का गुरुत्वाकर्षण उसी डोरी की तरह ग्रहों को घूमने देता है।",
            "hinglish": "Socho ek rassi se bandhi ball ghooma rahe ho: Sun ki gravity usi rassi ki tarah planets ko orbit mein rakhti hai.",
        },
        example_explanation={
            "en": "Earth takes 365 days (1 year) for one trip around the Sun, while Mercury—much closer—takes only 88 days!",
            "hi": "पृथ्वी को सूर्य का एक चक्कर लगाने में 365 दिन लगते हैं, जबकि पास होने के कारण बुध सिर्फ 88 दिन में चक्कर पूरा कर लेता है!",
            "hinglish": "Earth ko Sun ka ek chakkar lagane mein 365 days lagte hain, jabki Mercury paas hone ke karan sirf 88 days mein complete kar leta hai!",
        },
        sample_questions=[
            "Show the solar system in 3D",
            "Explain planets and their orbits around the sun",
            "Saur mandal ke grahon ke baare mein batao",
        ],
        quiz=[
            QuizQuestionTemplate(
                id="solar-q1",
                concept_tag="earth_position",
                correct_index=2,
                prompt={
                    "en": "Which planet is third from the Sun and known as the Blue Planet?",
                    "hi": "सूर्य से तीसरा और 'नीला ग्रह' किसे कहा जाता है?",
                    "hinglish": "Sun se 3rd planet kaun sa hai jisse Blue Planet bhi kehte hain?",
                },
                options={
                    "en": ["Venus", "Mars", "Earth", "Jupiter"],
                    "hi": ["शुक्र", "मंगल", "पृथ्वी", "बृहस्पति"],
                    "hinglish": ["Venus", "Mars", "Earth", "Jupiter"],
                },
                hint={
                    "en": "Over 70% of its surface is covered by water!",
                    "hi": "इसकी 70% से अधिक सतह पानी से ढकी है।",
                    "hinglish": "Iska 70% se zyada surface paani se dhaka hai!",
                },
                explanation={
                    "en": "Earth is the 3rd planet from the Sun and appears blue from space due to its oceans.",
                    "hi": "पृथ्वी सूर्य से तीसरा ग्रह है और महासागरों के कारण नीली दिखती है।",
                    "hinglish": "Earth 3rd planet hai aur oceans ki wajah se blue dikhta hai.",
                },
            ),
            QuizQuestionTemplate(
                id="solar-q2",
                concept_tag="largest_planet",
                correct_index=1,
                prompt={
                    "en": "Which is the largest planet in our Solar System?",
                    "hi": "हमारे सौर मंडल का सबसे बड़ा ग्रह कौन-सा है?",
                    "hinglish": "Hamare Solar System ka sabse bada planet kaun sa hai?",
                },
                options={
                    "en": ["Saturn", "Jupiter", "Neptune", "Mars"],
                    "hi": ["शनि", "बृहस्पति", "वरुण", "मंगल"],
                    "hinglish": ["Saturn", "Jupiter", "Neptune", "Mars"],
                },
                hint={
                    "en": "It is the fifth planet from the Sun, right before ringed Saturn.",
                    "hi": "यह सूर्य से पाँचवाँ ग्रह है, शनि से ठीक पहले।",
                    "hinglish": "Yeh 5th planet hai, Saturn se bilkul pehle.",
                },
                explanation={
                    "en": "Jupiter is the largest planet in our Solar System.",
                    "hi": "बृहस्पति सौर मंडल का सबसे बड़ा ग्रह है।",
                    "hinglish": "Jupiter sabse bada planet hai.",
                },
            ),
        ],
    ),
    CurriculumTopic(
        slug="grammar-sentence-structure",
        title="English Grammar: Subject, Verb & Tense",
        subject="English",
        class_level=6,
        keywords=[
            "english",
            "grammar",
            "sentence",
            "subject",
            "verb",
            "object",
            "tense",
            "noun",
            "vyakaran",
            "वाक्य",
            "काल",
        ],
        visual_component="grammar_sentence",
        alternate_visual_component="fraction_visualizer",
        renderer="svg",
        visual_subtitle={
            "en": "Interactive Sentence Builder: Subject + Verb + Object & Tenses",
            "hi": "वाक्य निर्माण: कर्ता (Subject) + क्रिया (Verb) + कर्म (Object)",
            "hinglish": "Sentence Builder: Subject + Verb + Object aur Tenses samjho",
        },
        visual_props={"sentence": "Aarav reads a science book."},
        summary={
            "en": "Every clear English sentence needs a Subject (who does the action) and a Verb (the action or state), often followed by an Object. Changing the verb shows Past, Present, or Future tense.",
            "hi": "अंग्रेज़ी के हर स्पष्ट वाक्य में कर्ता (Subject) और क्रिया (Verb) होते हैं, और अक्सर कर्म (Object) भी। क्रिया का रूप बदलने से काल (Tense) बदलता है।",
            "hinglish": "Har English sentence mein Subject (kaam karne wala) aur Verb (action) zaroori hota hai, aur aksar Object bhi. Verb change karne se Tense badalta hai.",
        },
        steps=[
            CurriculumStepTemplate(
                cue_id="step-1",
                highlight_ids=["subject-block"],
                formula_or_key_term="Subject = Who performs the action",
                duration_hint_ms=4000,
                title={
                    "en": "1. Identify the Subject",
                    "hi": "1. कर्ता (Subject) पहचानें",
                    "hinglish": "1. Subject Pehchano",
                },
                narration={
                    "en": "Look at the sentence: 'Aarav reads a science book.' Ask 'Who is doing the action?' Aarav! So Aarav is the Subject.",
                    "hi": "वाक्य देखें: 'Aarav reads a science book.' पूछें 'काम कौन कर रहा है?' आरव! इसलिए Aarav Subject है।",
                    "hinglish": "Sentence dekho: 'Aarav reads a science book.' Poocho 'action kaun kar raha hai?' Aarav! Toh Aarav Subject hai.",
                },
                display={
                    "en": "[Aarav] -> Subject (doer of the action).",
                    "hi": "[Aarav] -> कर्ता (Subject)।",
                    "hinglish": "[Aarav] -> Subject (kaam karne wala).",
                },
            ),
            CurriculumStepTemplate(
                cue_id="step-2",
                highlight_ids=["verb-block", "tense-switcher"],
                formula_or_key_term="Verb = Action + Time (Tense)",
                duration_hint_ms=4200,
                title={
                    "en": "2. Verb Shows Action and Tense",
                    "hi": "2. क्रिया (Verb) काम और समय बताती है",
                    "hinglish": "2. Verb Action Aur Tense Batata Hai",
                },
                narration={
                    "en": "Next, 'reads' is the Verb. Watch how it shifts tense: 'reads' (Present), 'read' yesterday (Past), and 'will read' tomorrow (Future)!",
                    "hi": "अब 'reads' क्रिया (Verb) है। यह समय बताती है: 'reads' (वर्तमान), 'read' (भूतकाल), और 'will read' (भविष्य)।",
                    "hinglish": "Ab 'reads' Verb hai. Dekho tense kaise change hota hai: 'reads' (Present), 'read' kal (Past), aur 'will read' (Future)!",
                },
                display={
                    "en": "[reads] -> Verb (Present / Past / Future).",
                    "hi": "[reads] -> क्रिया (काल बताती है)।",
                    "hinglish": "[reads] -> Verb (Present / Past / Future).",
                },
            ),
            CurriculumStepTemplate(
                cue_id="step-3",
                highlight_ids=["object-block"],
                formula_or_key_term="Subject + Verb + Object",
                duration_hint_ms=4000,
                title={
                    "en": "3. Object Receives the Action",
                    "hi": "3. कर्म (Object) जिस पर काम हो",
                    "hinglish": "3. Object Jis Par Action Ho",
                },
                narration={
                    "en": "Finally, ask 'What does Aarav read?' 'a science book!' That is the Object receiving the action.",
                    "hi": "अंत में पूछें 'आरव क्या पढ़ता है?' 'a science book!' यही वाक्य का कर्म या Object है।",
                    "hinglish": "Finally poocho 'Aarav kya padhta hai?' 'a science book!' Yahi Object hai.",
                },
                display={
                    "en": "[a science book] -> Object.",
                    "hi": "[a science book] -> कर्म (Object)।",
                    "hinglish": "[a science book] -> Object.",
                },
            ),
        ],
        check_question={
            "en": "Try changing this sentence to Future tense: 'Meera writes a letter.' What will the verb become?",
            "hi": "इस वाक्य को भविष्य काल (Future tense) में बदलें: 'Meera writes a letter.' क्रिया क्या बनेगी?",
            "hinglish": "Is sentence ko Future tense mein badlo: 'Meera writes a letter.' Verb kya banega?",
        },
        expected_concepts=["will write", "future", "meera"],
        simple_explanation={
            "en": "Every sentence has three easy building blocks: WHO (Subject) + DOES WHAT (Verb) + TO WHAT (Object).",
            "hi": "हर वाक्य के तीन आसान हिस्से हैं: कौन (Subject) + क्या करता है (Verb) + किस पर (Object)।",
            "hinglish": "Har sentence mein 3 simple blocks hote hain: KAUN (Subject) + KYA KARTA HAI (Verb) + KIS PAR (Object).",
        },
        example_explanation={
            "en": "'Priya plays cricket.' Priya = Subject, plays = Verb (Present), cricket = Object. Yesterday: 'Priya played cricket.'",
            "hi": "'Priya plays cricket.' प्रिया = Subject, plays = Verb, cricket = Object. कल के लिए: 'Priya played cricket.'",
            "hinglish": "'Priya plays cricket.' Priya = Subject, plays = Verb, cricket = Object. Kal ke liye: 'Priya played cricket.'",
        },
        sample_questions=[
            "Explain subject verb object in English grammar",
            "How do tenses change a verb?",
            "Subject verb object aur tense Hinglish mein samjhao",
        ],
        quiz=[
            QuizQuestionTemplate(
                id="eng-q1",
                concept_tag="svo",
                correct_index=1,
                prompt={
                    "en": "In 'Rohan kicked the football', which word is the Verb?",
                    "hi": "'Rohan kicked the football' में Verb (क्रिया) कौन-सा शब्द है?",
                    "hinglish": "'Rohan kicked the football' mein Verb kaun sa word hai?",
                },
                options={
                    "en": ["Rohan", "kicked", "the", "football"],
                    "hi": ["Rohan", "kicked", "the", "football"],
                    "hinglish": ["Rohan", "kicked", "the", "football"],
                },
                hint={
                    "en": "Look for the action word!",
                    "hi": "वह शब्द चुनें जो किसी काम या क्रिया को दिखाता है।",
                    "hinglish": "Action dikhane wala word dhoondho!",
                },
                explanation={
                    "en": "'kicked' is the action word (Verb) in Past tense; Rohan is the Subject and football is the Object.",
                    "hi": "'kicked' भूतकाल की क्रिया है।",
                    "hinglish": "'kicked' action word (Verb) hai.",
                },
            ),
            QuizQuestionTemplate(
                id="eng-q2",
                concept_tag="future_tense",
                correct_index=2,
                prompt={
                    "en": "Choose the correct Future tense sentence:",
                    "hi": "सही भविष्य काल (Future tense) वाला वाक्य चुनें:",
                    "hinglish": "Correct Future tense sentence choose karo:",
                },
                options={
                    "en": ["She walked to school.", "She walks to school.", "She will walk to school.", "She walking to school."],
                    "hi": ["She walked to school.", "She walks to school.", "She will walk to school.", "She walking to school."],
                    "hinglish": ["She walked to school.", "She walks to school.", "She will walk to school.", "She walking to school."],
                },
                hint={
                    "en": "Future tense commonly uses 'will' + base verb.",
                    "hi": "भविष्य काल में प्रायः 'will' + मूल क्रिया का प्रयोग होता है।",
                    "hinglish": "Future tense mein 'will' + base verb aata hai.",
                },
                explanation={
                    "en": "'will walk' shows an action that has not happened yet (Future tense).",
                    "hi": "'will walk' भविष्य में होने वाले कार्य को दर्शाता है।",
                    "hinglish": "'will walk' Future tense dikhata hai.",
                },
            ),
        ],
    ),
]


TOPIC_BY_SLUG: Dict[str, CurriculumTopic] = {topic.slug: topic for topic in TOPICS}


def find_matching_topic(
    query: str,
    subject_hint: str | None = None,
    class_level: int | None = None,
) -> CurriculumTopic:
    """Match a student's question to the closest NCERT Class 6-8 curriculum topic."""
    q = query.lower().strip()
    best_topic = TOPICS[0]
    best_score = -1

    for topic in TOPICS:
        score = 0
        for kw in topic.keywords:
            if kw in q:
                score += 10 + len(kw)
        if subject_hint and topic.subject.lower() == subject_hint.lower():
            score += 4
        if class_level and topic.class_level == class_level:
            score += 2
        if score > best_score:
            best_score = score
            best_topic = topic

    if best_score > 0:
        return best_topic

    # Subject fallback if no keyword hit
    if subject_hint:
        for topic in TOPICS:
            if topic.subject.lower() == subject_hint.lower():
                return topic

    return TOPICS[0]
