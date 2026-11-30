from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Tuple

import sympy as sp

from app.schemas.teaching import QuestionUnderstandingResult
from app.schemas.voice import LanguageCode


def _pick(lang: LanguageCode, en: str, hi: str, hinglish: str) -> str:
    return {"en": en, "hi": hi, "hinglish": hinglish}[lang]


def _slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug[:80] or "dynamic-concept"


# ==============================================================================
# 1. DYNAMIC MATHEMATICAL SYNTHESIZER (SymPy Algebra, Fractions, Geometry, Graphs)
# ==============================================================================

def _parse_fraction_pair(q: str) -> Tuple[int, int]:
    m = re.search(r"\b(\d{1,2})\s*/\s*(\d{1,2})\b", q)
    if m:
        n, d = int(m.group(1)), int(m.group(2))
        if 1 <= n <= d <= 12:
            return n, d
    return (1, 2) if "equivalent" in q.lower() else (3, 4)


def _solve_linear_equation_steps(question: str, lang: LanguageCode) -> Optional[Dict[str, Any]]:
    # Match expressions like "2x + 3 = 11", "3x - 5 = 10", "x + 7 = 12"
    m = re.search(
        r"([\-]?\d*)\s*([a-zA-Z])\s*([\+\-]\s*\d+)?\s*=\s*([\-]?\d+)",
        question.replace(" ", ""),
    )
    if not m:
        if not any(k in question.lower() for k in ("algebra", "equation", "solve for x", "linear equation")):
            return None
        a, var_name, b, rhs = 2, "x", 3, 11
        eq_display = "2x + 3 = 11"
    else:
        a_str, var_name, b_str, rhs_str = m.groups()
        a = -1 if a_str == "-" else (1 if a_str in ("", "+") else int(a_str))
        if a == 0:
            a = 1
        b = int(b_str) if b_str else 0
        rhs = int(rhs_str)
        b_disp = f" + {b}" if b > 0 else (f" - {abs(b)}" if b < 0 else "")
        a_disp = "" if a == 1 else ("-" if a == -1 else str(a))
        eq_display = f"{a_disp}{var_name}{b_disp} = {rhs}"

    x_sym = sp.Symbol(var_name)
    solution = sp.solve(sp.Eq(a * x_sym + b, rhs), x_sym)[0]
    sol_str = str(solution)
    rhs_after_b = rhs - b
    op_undo_b = f"- {b}" if b >= 0 else f"+ {abs(b)}"

    steps_math = [
        {"left": eq_display.split("=")[0].strip(), "right": str(rhs), "op": _pick(lang, "Original Equation", "मूल समीकरण", "Original Equation")},
    ]
    a_term = f"{'' if a == 1 else ('-' if a == -1 else a)}{var_name}"
    if b != 0:
        steps_math.append(
            {
                "left": f"{eq_display.split('=')[0].strip()} {op_undo_b}",
                "right": f"{rhs} {op_undo_b}",
                "op": _pick(lang, f"Apply {op_undo_b} to both sides", f"दोनों तरफ़ {op_undo_b} करें", f"Dono sides par {op_undo_b} karein"),
            }
        )
        steps_math.append(
            {"left": a_term, "right": str(rhs_after_b), "op": _pick(lang, "Simplify constants", "स्थिरांक सरल करें", "Constants simplify karein")}
        )
    if a != 1:
        steps_math.append(
            {
                "left": f"{a_term} ÷ {a}",
                "right": f"{rhs_after_b} ÷ {a}",
                "op": _pick(lang, f"Divide both sides by {a}", f"दोनों तरफ़ {a} से भाग दें", f"Dono sides ko {a} se divide karein"),
            }
        )
    steps_math.append(
        {"left": var_name, "right": sol_str, "op": _pick(lang, f"Solution: {var_name} = {sol_str}", f"हल: {var_name} = {sol_str}", f"Answer: {var_name} = {sol_str}")}
    )

    return {
        "topic_slug": f"algebra-{var_name}-balance",
        "topic_title": f"Solving Linear Equation: {eq_display}",
        "component": "math_dynamic",
        "renderer": "svg",
        "visual_type": "math_visualization",
        "subtitle": _pick(
            lang,
            f"Balanced Equation Steps for {eq_display}",
            f"समीकरण {eq_display} को संतुलित तराज़ू की तरह हल करना",
            f"Balanced Tarazu Method: {eq_display}",
        ),
        "props": {
            "mathMode": "algebra",
            "equation": eq_display,
            "variable": var_name,
            "solution": sol_str,
            "algebraSteps": steps_math,
        },
        "summary_text": _pick(
            lang,
            f"Think of an equation like a balanced weighing scale. To solve {eq_display}, apply identical operations to both sides until {var_name} = {sol_str}.",
            f"समीकरण एक संतुलित तराज़ू जैसा होता है। {eq_display} हल करने के लिए दोनों तरफ़ एक जैसा बदलाव करें, जिससे {var_name} = {sol_str} मिलता है।",
            f"Equation ek balanced tarazu jaisa hai. {eq_display} solve karne ke liye dono sides par same operation lagao jab tak {var_name} = {sol_str} na mil jaye.",
        ),
        "steps": [
            {
                "cue_id": "step-1",
                "title": _pick(lang, "1. Keep Both Sides Balanced", "1. दोनों पक्षों का संतुलन समझें", "1. Dono Sides Balance Rakhein"),
                "narration_segment": _pick(
                    lang,
                    f"Let's understand {eq_display} visually. Imagine an old market balance scale—the left pan equals the right pan.",
                    f"चलिए {eq_display} को एक आसान उदाहरण से समझते हैं। मान लीजिए आपके सामने एक तराज़ू है जिसके दोनों पलड़े बराबर हैं।",
                    f"Chalo, {eq_display} ko ek tarazu se samajhte hain. Left side aur right side bilkul barabar weight par hain.",
                ),
                "display_text": f"Scale balanced: {eq_display}",
                "highlight_ids": ["eq-step-0", "balance-beam"],
                "formula_or_key_term": eq_display,
                "duration_hint_ms": 4200,
            },
            {
                "cue_id": "step-2",
                "title": _pick(lang, "2. Undo Constant Term", "2. स्थिर संख्या हटाएँ", "2. Extra Number Hatayein"),
                "narration_segment": _pick(
                    lang,
                    f"We want {a_term} alone on the left. Whatever we remove from one pan must come off the other, so we apply {op_undo_b} on both sides!",
                    f"हमें बाईं ओर {a_term} को अकेला करना है। इसलिए दोनों पलड़ों पर {op_undo_b} करते हैं ताकि तराज़ू बराबर रहे।",
                    f"Hume left mein {a_term} akela chahiye. Isliye balance rakhne ke liye dono sides par {op_undo_b} karte hain!",
                ),
                "display_text": f"Isolate variable term -> {a_term} = {rhs_after_b}",
                "highlight_ids": ["eq-step-1", "eq-step-2"],
                "formula_or_key_term": f"{a_term} = {rhs_after_b}",
                "duration_hint_ms": 4500,
            },
            {
                "cue_id": "step-3",
                "title": _pick(lang, "3. Isolate the Variable", "3. चर का मान निकालें", "3. Variable Ko Akela Karein"),
                "narration_segment": _pick(
                    lang,
                    f"Now divide both sides equally by {a}. That reveals {var_name} equals {sol_str}.",
                    f"अब दोनों ओर {a} से बराबर भाग दें। इससे हमें मिलता है कि {var_name} बराबर {sol_str} है।",
                    f"Ab dono sides ko {a} se divide kar do. Dekho! {var_name} equals {sol_str} mil gaya.",
                ),
                "display_text": f"Divide both sides -> {var_name} = {sol_str}",
                "highlight_ids": ["eq-step-3", "eq-solution"],
                "formula_or_key_term": f"{var_name} = {sol_str}",
                "duration_hint_ms": 4200,
            },
            {
                "cue_id": "step-4",
                "title": _pick(lang, "4. Verify by Substitution", "4. उत्तर की जाँच करें", "4. Check Karein Sahi Hai Ya Nahi"),
                "narration_segment": _pick(
                    lang,
                    f"Plug {sol_str} back in place of {var_name} to check: both sides match! Every valid step kept the scale balanced.",
                    f"अब {var_name} की जगह {sol_str} रखकर जाँच करें—दोनों तरफ़ का मान बिल्कुल बराबर आता है!",
                    f"Ab {var_name} ki jagah {sol_str} rakh kar check karo—left aur right dono exact match hote hain!",
                ),
                "display_text": f"Verified: {var_name} = {sol_str}",
                "highlight_ids": ["eq-solution"],
                "formula_or_key_term": f"Check: {var_name} = {sol_str}",
                "duration_hint_ms": 3800,
            },
        ],
        "check_question": _pick(
            lang,
            f"If we subtract 5 from the left side of {eq_display}, what must we do to the right side to keep it equal?",
            f"अगर हम {eq_display} के बाईं ओर से 5 घटाते हैं, तो संतुलन रखने के लिए दाईं ओर क्या करना होगा?",
            f"Agar hum {eq_display} ke left side se 5 minus karein, toh balance rakhne ke liye right side mein kya karna hoga?",
        ),
        "expected_concepts": ["both sides", "subtract 5", "balance", "equal"],
    }


def _synthesize_graph_lesson(question: str, lang: LanguageCode) -> Dict[str, Any]:
    # Extract y = mx + c if present
    m_lin = re.search(r"y\s*=\s*([\-]?\d*)\s*x\s*([\+\-]\s*\d+)?", question.replace(" ", "").lower())
    if m_lin:
        m_str, c_str = m_lin.groups()
        slope = -1 if m_str == "-" else (1 if m_str in ("", "+") else int(m_str))
        intercept = int(c_str) if c_str else 1
    else:
        slope, intercept = 2, 1

    points = [{"x": x, "y": slope * x + intercept} for x in range(-2, 5)]
    expr = f"y = {slope}x + {intercept}" if intercept >= 0 else f"y = {slope}x - {abs(intercept)}"
    return {
        "topic_slug": f"graph-{slope}x-{intercept}",
        "topic_title": f"Plotting Linear Graph: {expr}",
        "component": "math_dynamic",
        "renderer": "d3_svg",
        "visual_type": "interactive_graph",
        "subtitle": _pick(
            lang,
            f"Interactive D3 Coordinate Plot for {expr}",
            f"{expr} का इंटरैक्टिव निर्देशांक ग्राफ़",
            f"Interactive D3 Graph: Points & Line for {expr}",
        ),
        "props": {
            "mathMode": "graph",
            "equation": expr,
            "slope": slope,
            "intercept": intercept,
            "points": points,
        },
        "summary_text": _pick(
            lang,
            f"Every point (x, y) on the line {expr} connects an x-coordinate on the horizontal axis to y = {slope}x + {intercept} on the vertical axis.",
            f"रेखा {expr} का हर बिंदु (x, y) क्षैतिज x-अक्ष और ऊर्ध्वाधर y-अक्ष को एक नियम से जोड़ता है।",
            f"Line {expr} par har point (x, y) horizontal X-axis aur vertical Y-axis ko exact rule se jodta hai.",
        ),
        "steps": [
            {
                "cue_id": "step-1",
                "title": _pick(lang, "1. Meet X and Y Axes", "1. X और Y अक्ष समझें", "1. X aur Y Axes Dekho"),
                "narration_segment": _pick(
                    lang,
                    "Imagine a city grid with a horizontal street called the X-axis and a vertical avenue called the Y-axis meeting at zero.",
                    "मान लीजिए एक शहर का नक्शा है—क्षैतिज रेखा X-अक्ष है और खड़ी रेखा Y-अक्ष है, जो शून्य पर मिलती हैं।",
                    "Imagine karo ek grid map: horizontal line X-axis hai aur vertical line Y-axis, jo origin (0,0) par milti hain.",
                ),
                "display_text": "Origin (0, 0) where X-axis meets Y-axis",
                "highlight_ids": ["axes"],
                "formula_or_key_term": "Origin (0, 0)",
                "duration_hint_ms": 4000,
            },
            {
                "cue_id": "step-2",
                "title": _pick(lang, "2. Plot Coordinate Pairs", "2. निर्देशांक बिंदु लगाएँ", "2. Points (x, y) Plot Karein"),
                "narration_segment": _pick(
                    lang,
                    f"Let's test x = 0 and x = 2 in {expr}. Watch each glowing point land at its exact (x, y) address.",
                    f"चलिए {expr} में x = 0 और x = 2 रखकर देखते हैं। देखिए हर बिंदु अपनी सही जगह पर कैसे बैठता है।",
                    f"Chalo {expr} mein x = 0 aur x = 2 daal kar dekhte hain. Har glowing dot apne (x, y) address par baith raha hai.",
                ),
                "display_text": f"Points: (0, {intercept}), (1, {slope + intercept}), (2, {2 * slope + intercept})",
                "highlight_ids": ["points"],
                "formula_or_key_term": f"(0, {intercept}) -> (2, {2 * slope + intercept})",
                "duration_hint_ms": 4500,
            },
            {
                "cue_id": "step-3",
                "title": _pick(lang, "3. Connect into a Straight Line", "3. सीधी रेखा जोड़ें", "3. Straight Line Bane"),
                "narration_segment": _pick(
                    lang,
                    f"Because y grows steadily by {slope} for every +1 step in x, joining the dots forms a straight line!",
                    f"चूँकि x के हर +1 कदम पर y एक समान दर ({slope}) से बढ़ता है, सभी बिंदु एक सीधी रेखा बनाते हैं!",
                    f"Kyunki x ke har +1 step par y exact {slope} se badhta hai, dots ko jodne par straight line banti hai!",
                ),
                "display_text": f"Slope = {slope}, Y-intercept = {intercept}",
                "highlight_ids": ["line", "points"],
                "formula_or_key_term": expr,
                "duration_hint_ms": 4200,
            },
        ],
        "check_question": _pick(
            lang,
            f"If x = 3 in {expr}, what is the y-coordinate?",
            f"यदि {expr} में x = 3 हो, तो y का मान क्या होगा?",
            f"Agar {expr} mein x = 3 ho, toh y-coordinate kya hoga?",
        ),
        "expected_concepts": [str(3 * slope + intercept), "x = 3", "multiply", "coordinate"],
    }


def _synthesize_equivalent_fractions_lesson(question: str, lang: LanguageCode) -> Dict[str, Any]:
    num, den = _parse_fraction_pair(question)
    eq1_n, eq1_d = num * 2, den * 2
    eq2_n, eq2_d = num * 3, den * 3
    pct = round((num / den) * 100)
    return {
        "topic_slug": f"equivalent-fractions-{num}-{den}",
        "topic_title": f"Equivalent Fractions: {num}/{den} = {eq1_n}/{eq1_d} = {eq2_n}/{eq2_d}",
        "component": "math_dynamic",
        "renderer": "svg",
        "visual_type": "math_visualization",
        "subtitle": _pick(
            lang,
            f"Divide shapes & see why {num}/{den} equals {eq1_n}/{eq1_d} ({pct}%)",
            f"आकृति को बाँटकर देखें कि {num}/{den} और {eq1_n}/{eq1_d} बराबर क्यों हैं",
            f"Visual Proof: {num}/{den} = {eq1_n}/{eq1_d} = {eq2_n}/{eq2_d} ({pct}% same part!)",
        ),
        "props": {
            "mathMode": "equivalent_fractions",
            "numerator": num,
            "denominator": den,
        },
        "summary_text": _pick(
            lang,
            f"Equivalent fractions look different in numbers ({num}/{den}, {eq1_n}/{eq1_d}, {eq2_n}/{eq2_d}) because each piece is cut smaller, yet the exact same shaded amount remains!",
            f"तुल्य भिन्न ({num}/{den}, {eq1_n}/{eq1_d}, {eq2_n}/{eq2_d}) में टुकड़े छोटे ज़रूर होते हैं, पर रंगा हुआ कुल हिस्सा बिल्कुल बराबर रहता है।",
            f"Equivalent fractions ({num}/{den}, {eq1_n}/{eq1_d}, {eq2_n}/{eq2_d}) mein slices zyada chhote hote hain, par shaded hissa bilkul barabar rehta hai!",
        ),
        "steps": [
            {
                "cue_id": "step-1",
                "title": _pick(lang, f"1. Start with {num}/{den}", f"1. {num}/{den} से शुरुआत", f"1. Pehle {num}/{den} Dekho"),
                "narration_segment": _pick(
                    lang,
                    f"Imagine one chocolate bar cut into {den} equal pieces, and you take {num}. That shaded part is {num}/{den}.",
                    f"मान लीजिए एक चॉकलेट के {den} बराबर टुकड़े हैं और आपने {num} लिए—यही {num}/{den} है।",
                    f"Imagine karo ek roti ya chocolate bar ke {den} equal pieces hain aur tumne {num} liye—yeh hua {num}/{den}.",
                ),
                "display_text": f"Denominator = {den} equal parts | Numerator = {num} shaded",
                "highlight_ids": ["base-fraction"],
                "formula_or_key_term": f"{num}/{den} = {pct}%",
                "duration_hint_ms": 4200,
            },
            {
                "cue_id": "step-2",
                "title": _pick(lang, "2. Cut Every Piece in Half (×2)", "2. हर टुकड़े को आधा करें (×2)", "2. Har Piece Ko Double Karein (×2)"),
                "narration_segment": _pick(
                    lang,
                    f"Now slice each piece into 2 smaller halves! We get {eq1_d} total pieces and {eq1_n} shaded—making {eq1_n}/{eq1_d}, exact same chocolate!",
                    f"अब हर टुकड़े को बीच से दो भागों में काट दें! कुल टुकड़े {eq1_d} हो गए और आपके पास {eq1_n} टुकड़े—मतलब {eq1_n}/{eq1_d}, मात्रा उतनी ही रही!",
                    f"Ab har piece ko half mein cut karo! Total {eq1_d} pieces bane aur shaded {eq1_n} ho gaye—matlab {eq1_n}/{eq1_d}, par amount bilkul same hai!",
                ),
                "display_text": f"Multiply top & bottom by 2 -> {eq1_n}/{eq1_d}",
                "highlight_ids": ["base-fraction", "double-fraction"],
                "formula_or_key_term": f"({num}×2)/({den}×2) = {eq1_n}/{eq1_d}",
                "duration_hint_ms": 4600,
            },
            {
                "cue_id": "step-3",
                "title": _pick(lang, "3. Golden Rule of Equivalence", "3. तुल्य भिन्न का सुनहरा नियम", "3. Golden Rule Yaad Rakho"),
                "narration_segment": _pick(
                    lang,
                    f"Multiply both numerator and denominator by 3 too, and {eq2_n}/{eq2_d} is ALSO equal! Multiplying top and bottom by the same number never changes value.",
                    f"अंश और हर दोनों को एक ही संख्या 3 से गुणा करने पर {eq2_n}/{eq2_d} भी उतना ही रहता है। यही तुल्य भिन्न का नियम है।",
                    f"Numerator aur denominator dono ko same number (jaise ×3) se multiply karne par {eq2_n}/{eq2_d} bhi equal rehta hai!",
                ),
                "display_text": f"{num}/{den} = {eq1_n}/{eq1_d} = {eq2_n}/{eq2_d}",
                "highlight_ids": ["double-fraction", "triple-fraction"],
                "formula_or_key_term": f"{num}/{den} = {eq1_n}/{eq1_d} = {eq2_n}/{eq2_d}",
                "duration_hint_ms": 4400,
            },
        ],
        "check_question": _pick(
            lang,
            f"If you multiply both top and bottom of {num}/{den} by 2, which equivalent fraction do you get?",
            f"अगर आप {num}/{den} के अंश और हर दोनों को 2 से गुणा करें, तो कौन-सा तुल्य भिन्न मिलेगा?",
            f"Agar aap {num}/{den} ke numerator aur denominator dono ko 2 se multiply karo, toh kaunsa equivalent fraction banega?",
        ),
        "expected_concepts": [f"{eq1_n}/{eq1_d}", "equal", "same"],
    }


def _synthesize_geometry_lesson(question: str, lang: LanguageCode) -> Dict[str, Any]:
    return {
        "topic_slug": "geometry-triangles-angles",
        "topic_title": "Geometry: Triangle Angles & Transformations",
        "component": "math_dynamic",
        "renderer": "svg",
        "visual_type": "math_visualization",
        "subtitle": _pick(
            lang,
            "Interactive Angle Sum Property: ∠A + ∠B + ∠C = 180°",
            "त्रिभुज के कोणों का योग: ∠A + ∠B + ∠C = 180°",
            "Interactive Geometry: Triangle Angles Add to 180°",
        ),
        "props": {"mathMode": "geometry"},
        "summary_text": _pick(
            lang,
            "In any triangle, no matter how you stretch its corners, the three interior angles always add up to exactly 180° (a straight line!).",
            "किसी भी त्रिभुज के तीनों आंतरिक कोणों का योग हमेशा ठीक 180° होता है, चाहे उसकी भुजाएँ कैसी भी हों।",
            "Kisi bhi triangle ke teeno interior angles ka sum hamesha exact 180° hota hai!",
        ),
        "steps": [
            {
                "cue_id": "step-1",
                "title": _pick(lang, "1. Three Vertices & Angles", "1. तीन शीर्ष और कोण", "1. Teen Corners Aur Angles"),
                "narration_segment": _pick(
                    lang,
                    "Look at triangle ABC. Notice each corner makes an interior angle—angle A, angle B, and angle C.",
                    "त्रिभुज ABC को देखिए। इसके तीनों कोनों पर तीन कोण बनते हैं—कोण A, कोण B और कोण C।",
                    "Triangle ABC dekho! Har corner par ek angle banta hai—Angle A, Angle B, aur Angle C.",
                ),
                "display_text": "Three vertices A, B, C form 3 interior angles",
                "highlight_ids": ["triangle", "angles"],
                "formula_or_key_term": "∠A, ∠B, ∠C",
                "duration_hint_ms": 4000,
            },
            {
                "cue_id": "step-2",
                "title": _pick(lang, "2. Angle Sum Always 180°", "2. कुल योग हमेशा 180°", "2. Sum Hamesha 180° Rehta Hai"),
                "narration_segment": _pick(
                    lang,
                    "Try dragging the angle slider! As angle A grows larger, angle B or C shrinks so the sum stays locked at 180 degrees.",
                    "कोण स्लाइडर घुमाकर देखें! जैसे ही कोण A बढ़ता है, कोण B या C घटता है ताकि कुल योग 180° ही रहे।",
                    "Angle slider move karke dekho! Jaise Angle A badhta hai, B ya C chhota ho jata hai taaki total hamesha 180° rahe.",
                ),
                "display_text": "Invariant rule: ∠A + ∠B + ∠C = 180°",
                "highlight_ids": ["angles", "sum-bar"],
                "formula_or_key_term": "∠A + ∠B + ∠C = 180°",
                "duration_hint_ms": 4500,
            },
        ],
        "check_question": _pick(
            lang,
            "If two angles of a triangle are 60° and 70°, what is the third angle?",
            "अगर एक त्रिभुज के दो कोण 60° और 70° हैं, तो तीसरा कोण कितने डिग्री का होगा?",
            "Agar ek triangle ke do angles 60° aur 70° hain, toh teesra angle kitna hoga?",
        ),
        "expected_concepts": ["50", "180"],
    }


# ==============================================================================
# 2. DYNAMIC COMPOSABLE SCENE BLUEPRINTS (Physics, Bio, Astronomy, Humanities)
# ==============================================================================

def _build_moon_phases_lesson(lang: LanguageCode, simplify: bool) -> Dict[str, Any]:
    return {
        "topic_slug": "moon-phases-3d",
        "topic_title": "Why Does the Moon Change Its Shape?",
        "component": "threejs_scene" if not simplify else "dynamic_scene",
        "renderer": "threejs" if not simplify else "svg",
        "visual_type": "3d_scene" if not simplify else "animated_diagram",
        "subtitle": _pick(
            lang,
            "3D Orbital Illumination: Sun Light + Orbiting Moon + Earth View",
            "3D कक्षा सिमुलेशन: सूर्य का प्रकाश + घूमता चंद्रमा + पृथ्वी से दृश्य",
            "3D Simulation: Sun + Moon Orbiting Earth = Changing Shapes!",
        ),
        "props": {"sceneMode": "moon_phases"},
        "scene_spec": {
            "backdrop": "space",
            "formula_banner": "Moon's lit half stays 50%, our viewing angle changes!",
            "actors": [
                {"id": "sun", "label": "Sun", "sublabel": "Light source", "kind": "sun", "x": 15, "y": 50, "color": "#F59E0B"},
                {"id": "moon-new", "label": "New Moon", "sublabel": "Dark side faces Earth", "kind": "moon", "x": 45, "y": 50, "color": "#475569"},
                {"id": "earth", "label": "Earth", "sublabel": "Observer", "kind": "earth", "x": 68, "y": 50, "color": "#2563EB"},
                {"id": "moon-full", "label": "Full Moon", "sublabel": "Lit face visible", "kind": "moon", "x": 89, "y": 50, "color": "#FDE047"},
            ],
            "flows": [
                {"id": "sun-rays", "from_id": "sun", "to_id": "moon-new", "label": "Sunlight rays", "color": "#F59E0B", "style": "arrow"},
                {"id": "orbit-path", "from_id": "moon-new", "to_id": "moon-full", "label": "29.5 day orbit", "color": "#783CEB", "style": "dashed"},
            ],
        },
        "summary_text": _pick(
            lang,
            "The Moon does NOT actually break or shrink! Half the Moon is always lit by the Sun, and as the Moon orbits Earth over ~29.5 days, we see different fractions of that lit half.",
            "चाँद सचमुच छोटा-बड़ा नहीं होता! सूर्य से चाँद का आधा भाग हमेशा चमकता है, लेकिन पृथ्वी की परिक्रमा करने के कारण हमें उसका अलग-अलग हिस्सा दिखाई देता है।",
            "Chand sach mein shape change nahi karta! Sun hamesha Moon ke half side ko light karta hai—bas Earth ke around ghoomne ki wajah se hume alag hissa dikhta hai.",
        ),
        "steps": [
            {
                "cue_id": "step-1",
                "title": _pick(lang, "1. Moon Reflects Sunlight", "1. चाँद सूर्य के प्रकाश से चमकता है", "1. Moon Par Sun Ki Light Padti Hai"),
                "narration_segment": _pick(
                    lang,
                    "Let's picture this like a torch shining on a cricket ball in a dark room! The Moon has no light of its own—it only reflects sunlight on the side facing the Sun.",
                    "आइए इसे एक आसान उदाहरण से समझते हैं—अँधेरे कमरे में एक गेंद पर टॉर्च जलाइए। चाँद के पास अपनी रोशनी नहीं है, वह सूर्य के प्रकाश को परावर्तित करता है।",
                    "Chalo, isko ek torch aur ball ke example se samajhte hain! Moon ki khud ki light nahi hoti, woh sirf Sun ki light reflect karta hai.",
                ),
                "display_text": "Sun always lights 50% of the Moon facing it",
                "highlight_ids": ["sun", "sun-rays"],
                "formula_or_key_term": "Reflected Sunlight",
                "duration_hint_ms": 4600,
            },
            {
                "cue_id": "step-2",
                "title": _pick(lang, "2. New Moon Between Earth & Sun", "2. अमावस्या (New Moon)", "2. New Moon Position"),
                "narration_segment": _pick(
                    lang,
                    "When the Moon moves between the Sun and Earth, its glowing half points away from us—so from Earth, it looks dark! We call that New Moon or Amavasya.",
                    "जब चाँद सूर्य और पृथ्वी के बीच आता है, तो उसका चमकीला हिस्सा दूसरी ओर होता है—इसे अमावस्या कहते हैं।",
                    "Jab Moon Sun aur Earth ke beech aata hai, uska bright side humse door hota hai—ise New Moon ya Amavasya kehte hain.",
                ),
                "display_text": "New Moon (Day 0): Dark side faces Earth",
                "highlight_ids": ["moon-new", "earth"],
                "formula_or_key_term": "New Moon (0% lit to Earth)",
                "duration_hint_ms": 4500,
            },
            {
                "cue_id": "step-3",
                "title": _pick(lang, "3. Orbiting Creates Crescent & Quarter", "3. अर्धचन्द्र और कलाएँ", "3. Crescent Aur Half Moon"),
                "narration_segment": _pick(
                    lang,
                    "As the Moon orbits around Earth over 7 to 10 days, we begin seeing a thin glowing crescent, then a Half Moon from the side!",
                    "जैसे-जैसे चाँद कक्षा में आगे बढ़ता है, हमें पहले पतला अर्धचन्द्र (Crescent) और फिर आधा चाँद दिखने लगता है।",
                    "Jaise-jaise Moon orbit mein aage badhta hai, side se hume pehle patla Crescent aur phir Half Moon dikhne lagta hai!",
                ),
                "display_text": "Day 4-10: Crescent -> First Quarter (50% visible)",
                "highlight_ids": ["orbit-path", "earth"],
                "formula_or_key_term": "1 Orbit ≈ 29.5 Days",
                "duration_hint_ms": 4400,
            },
            {
                "cue_id": "step-4",
                "title": _pick(lang, "4. Full Moon Opposite the Sun", "4. पूर्णिमा (Full Moon)", "4. Full Moon / Purnima"),
                "narration_segment": _pick(
                    lang,
                    "About two weeks later, Earth sits between the Sun and Moon—now the entire sunlit side faces Earth directly! That bright round disc is Full Moon or Purnima.",
                    "लगभग 14 दिन बाद पृथ्वी बीच में होती है और चाँद का पूरा चमकता हुआ चेहरा दिखता है—इसे पूर्णिमा कहते हैं!",
                    "Lagbhag 14 din baad Earth beech mein aa jati hai, aur Moon ka poora bright side hume dikhta hai—yahi Full Moon ya Purnima hai!",
                ),
                "display_text": "Day 14: Full Moon (100% sunlit face visible)",
                "highlight_ids": ["moon-full", "sun"],
                "formula_or_key_term": "Full Moon (Purnima)",
                "duration_hint_ms": 4500,
            },
        ],
        "check_question": _pick(
            lang,
            "When do we see a Full Moon—when the Moon is between the Sun and Earth, or when Earth is between the Sun and Moon?",
            "पूर्णिमा (Full Moon) कब दिखती है—जब चाँद बीच में होता है या जब पृथ्वी सूर्य और चाँद के बीच होती है?",
            "Full Moon kab dikhta hai—jab Moon beech mein ho ya jab Earth Sun aur Moon ke beech ho?",
        ),
        "expected_concepts": ["earth", "between", "sun", "opposite"],
    }


def _build_heart_circulation_lesson(lang: LanguageCode, simplify: bool) -> Dict[str, Any]:
    return {
        "topic_slug": "human-heart-circulation",
        "topic_title": "Human Heart & Double Blood Circulation",
        "component": "comparative_board" if simplify else "dynamic_scene",
        "renderer": "svg",
        "visual_type": "comparative_demonstration" if simplify else "animated_diagram",
        "subtitle": _pick(
            lang,
            "Double Circulation: Right Heart -> Lungs (O₂) -> Left Heart -> Body",
            "दोहरा परिसंचरण: दायाँ हृदय -> फेफड़े (O₂) -> बायाँ हृदय -> पूरा शरीर",
            "Animated Loop: Deoxygenated (Blue) -> Lungs -> Oxygenated (Red)!",
        ),
        "props": {},
        "scene_spec": {
            "backdrop": "bio",
            "formula_banner": "4 Chambers: Right Atrium/Ventricle (O₂-poor) • Left Atrium/Ventricle (O₂-rich)",
            "actors": [
                {"id": "body", "label": "Body Organs", "sublabel": "Uses O₂, produces CO₂", "kind": "organ", "x": 16, "y": 52, "color": "#2563EB"},
                {"id": "right-heart", "label": "Right Heart", "sublabel": "Atrium -> Ventricle", "kind": "heart_chamber", "x": 45, "y": 32, "color": "#1D4ED8"},
                {"id": "lungs", "label": "Lungs", "sublabel": "Drops CO₂, picks up O₂", "kind": "organ", "x": 82, "y": 52, "color": "#D946A8"},
                {"id": "left-heart", "label": "Left Heart", "sublabel": "Strong muscular pump", "kind": "heart_chamber", "x": 45, "y": 72, "color": "#DC2626"},
            ],
            "flows": [
                {"id": "vein-to-right", "from_id": "body", "to_id": "right-heart", "label": "Deoxygenated (CO₂)", "color": "#2563EB", "style": "particles"},
                {"id": "to-lungs", "from_id": "right-heart", "to_id": "lungs", "label": "Pulmonary Artery", "color": "#3B82F6", "style": "particles"},
                {"id": "to-left", "from_id": "lungs", "to_id": "left-heart", "label": "Oxygen-Rich Blood", "color": "#EF4444", "style": "particles"},
                {"id": "aorta-body", "from_id": "left-heart", "to_id": "body", "label": "Aorta -> Body", "color": "#DC2626", "style": "particles"},
            ],
            "mode_data": {
                "left_title": "Right Side (O₂-Poor Blood)",
                "left_points": ["Receives used blood with CO₂ from body", "Pumps gently to nearby Lungs", "Valves stop backward flow"],
                "right_title": "Left Side (O₂-Rich Blood)",
                "right_points": ["Receives fresh O₂ blood from Lungs", "Thick muscular wall pumps strongly", "Delivers O₂ via Aorta to whole body"],
            },
        },
        "summary_text": _pick(
            lang,
            "Your fist-sized heart is a 4-chambered muscular pump! Its right side sends oxygen-poor blood to the lungs for fresh oxygen, while its strong left side pumps oxygen-rich blood through arteries to the entire body.",
            "हमारा हृदय मुट्ठी के आकार का चार कक्षों वाला पंप है। इसका दायाँ भाग अशुद्ध रक्त को ऑक्सीजन लेने फेफड़ों में भेजता है, और मजबूत बायाँ भाग शुद्ध रक्त को पूरे शरीर में पंप करता है।",
            "Hamara heart mutthi ke size ka 4-chamber pump hai! Right side CO₂ wala blood lungs bhejta hai, aur strong left side fresh O₂ blood poori body mein pump karta hai.",
        ),
        "steps": [
            {
                "cue_id": "step-1",
                "title": _pick(lang, "1. Used Blood Enters Right Heart", "1. अशुद्ध रक्त दाएँ हृदय में आता है", "1. CO₂ Wala Blood Right Heart Mein"),
                "narration_segment": _pick(
                    lang,
                    "Think of your heart like a two-lane railway station that never lets trains collide! First, veins bring dark oxygen-poor blood from your muscles into the Right Atrium and Right Ventricle.",
                    "आइए हृदय को एक दो-मंज़िला पंप स्टेशन समझें। सबसे पहले शरीर से कार्बन डाइऑक्साइड वाला रक्त नसों से होकर दाएँ कक्ष (Right Atrium और Right Ventricle) में आता है।",
                    "Chalo heart ko ek smart 2-lane delivery station samajhte hain! Sabse pehle body se CO₂ wala blood veins ke through Right Heart mein aata hai.",
                ),
                "display_text": "Body -> Vena Cava -> Right Atrium -> Right Ventricle",
                "highlight_ids": ["body", "vein-to-right", "right-heart"],
                "formula_or_key_term": "Right Side = CO₂-rich",
                "duration_hint_ms": 4800,
            },
            {
                "cue_id": "step-2",
                "title": _pick(lang, "2. Refill Oxygen at the Lungs", "2. फेफड़ों में ऑक्सीजन भरना", "2. Lungs Se Fresh Oxygen Milna"),
                "narration_segment": _pick(
                    lang,
                    "Next, the Right Ventricle squeezes and sends this blood to your lungs. Here CO₂ is breathed out, and fresh oxygen locks onto red blood cells!",
                    "अब दायाँ निलय इस रक्त को फेफड़ों में भेजता है। फेफड़ों में CO₂ बाहर निकलती है और लाल रक्त कणिकाएँ ताज़ा ऑक्सीजन भर लेती हैं।",
                    "Phir Right Ventricle is blood ko Lungs bhejta hai. Yahan CO₂ bahar nikalti hai aur blood mein fresh Oxygen bhar jati hai!",
                ),
                "display_text": "Pulmonary Artery -> Lungs (CO₂ out, O₂ in)",
                "highlight_ids": ["to-lungs", "lungs"],
                "formula_or_key_term": "Gas Exchange: CO₂ out, O₂ in",
                "duration_hint_ms": 4700,
            },
            {
                "cue_id": "step-3",
                "title": _pick(lang, "3. Oxygenated Blood Enters Left Heart", "3. ऑक्सीजन युक्त रक्त बाएँ हृदय में", "3. O₂ Blood Left Heart Mein"),
                "narration_segment": _pick(
                    lang,
                    "Fresh bright-red blood returns from the lungs into the Left Atrium and drops into the thick-walled Left Ventricle—ready for a big push!",
                    "ऑक्सीजन से भरपूर लाल रक्त फेफड़ों से बाएँ आलिंद और फिर मोटी दीवार वाले बाएँ निलय में आता है।",
                    "Ab fresh oxygen-rich blood Lungs se Left Heart ke strong chamber (Left Ventricle) mein aata hai—ek bade push ke liye ready!",
                ),
                "display_text": "Lungs -> Pulmonary Vein -> Left Atrium & Ventricle",
                "highlight_ids": ["to-left", "left-heart"],
                "formula_or_key_term": "Left Side = O₂-rich Pump",
                "duration_hint_ms": 4500,
            },
            {
                "cue_id": "step-4",
                "title": _pick(lang, "4. Aorta Delivers to Whole Body", "4. महाधमनी द्वारा पूरे शरीर में वितरण", "4. Aorta Se Poori Body Mein Delivery"),
                "narration_segment": _pick(
                    lang,
                    "With one strong heartbeat, the Left Ventricle pushes oxygen-rich blood through the Aorta to your brain, hands, and legs—while one-way valves prevent any backflow!",
                    "हृदय की एक मजबूत धड़कन से यह शुद्ध रक्त महाधमनी (Aorta) द्वारा मस्तिष्क और पूरे शरीर में पहुँचता है, और वाल्व इसे वापस जाने से रोकते हैं।",
                    "Ek strong dhakan ke saath Left Ventricle Aorta ke through poori body tak O₂ pahunchata hai—aur one-way valves blood ko ulta bahne se rokte hain!",
                ),
                "display_text": "Left Ventricle -> Aorta -> Brain & Body Organs (~72 beats/min)",
                "highlight_ids": ["aorta-body", "body"],
                "formula_or_key_term": "Double Circulation (~72 bpm)",
                "duration_hint_ms": 4600,
            },
        ],
        "check_question": _pick(
            lang,
            "Which part of our body adds fresh oxygen to the blood before it returns to the Left Heart?",
            "रक्त में ताज़ा ऑक्सीजन शरीर का कौन-सा अंग मिलाता है?",
            "Left Heart mein aane se pehle blood ko fresh oxygen kahan se milti hai?",
        ),
        "expected_concepts": ["lungs", "oxygen", "phephde"],
    }


def _build_power_grid_lesson(lang: LanguageCode, simplify: bool) -> Dict[str, Any]:
    return {
        "topic_slug": "electricity-to-homes",
        "topic_title": "How Electricity Reaches Our Homes",
        "component": "dynamic_scene",
        "renderer": "svg",
        "visual_type": "2d_simulation",
        "subtitle": _pick(
            lang,
            "Power Grid Journey: Generator -> Step-Up Transformer -> Pylons -> Home",
            "बिजली की यात्रा: पावर प्लांट -> ट्रांसफ़ॉर्मर -> खंभे -> आपका घर",
            "Power Grid Simulation: Power Plant -> High Voltage Lines -> Home Socket",
        ),
        "scene_spec": {
            "backdrop": "physics",
            "formula_banner": "High Voltage Transmission reduces heat loss (P_loss = I²R) -> Stepped down to 230 V",
            "actors": [
                {"id": "plant", "label": "Power Plant", "sublabel": "Turbine + Generator", "kind": "station", "x": 14, "y": 50, "color": "#F97316", "unit": "11 kV"},
                {"id": "step-up", "label": "Step-Up", "sublabel": "Transformer", "kind": "box", "x": 38, "y": 32, "color": "#783CEB", "unit": "220 kV"},
                {"id": "grid", "label": "Grid Pylons", "sublabel": "Long-distance lines", "kind": "wave", "x": 62, "y": 32, "color": "#2563EB", "unit": "Low Current"},
                {"id": "substation", "label": "Local Transformer", "sublabel": "Steps voltage down", "kind": "station", "x": 72, "y": 68, "color": "#D946A8", "unit": "230 V"},
                {"id": "home", "label": "Your Home", "sublabel": "Lights, fan, sockets", "kind": "bulb", "x": 89, "y": 50, "color": "#059669", "unit": "230 V AC"},
            ],
            "flows": [
                {"id": "gen-to-up", "from_id": "plant", "to_id": "step-up", "label": "Generates AC", "color": "#F59E0B", "style": "current"},
                {"id": "up-to-grid", "from_id": "step-up", "to_id": "grid", "label": "Boosts voltage", "color": "#38BDF8", "style": "current"},
                {"id": "grid-to-sub", "from_id": "grid", "to_id": "substation", "label": "Neighborhood", "color": "#D946A8", "style": "current"},
                {"id": "sub-to-home", "from_id": "substation", "to_id": "home", "label": "Safe 230 V", "color": "#10B981", "style": "current"},
            ],
        },
        "summary_text": _pick(
            lang,
            "Electricity is made by spinning turbines in power plants, boosted to very high voltage so energy isn't wasted as heat across kilometres of wires, and stepped back down to a safe 230 V before entering your home.",
            "पावर प्लांट में टरबाइन घुमाकर बिजली बनाई जाती है। लंबी दूरी तक नुकसान कम करने के लिए ट्रांसफ़ॉर्मर वोल्टेज बढ़ाते हैं, और मोहल्ले के ट्रांसफ़ॉर्मर इसे सुरक्षित 230 वोल्ट पर घर भेजते हैं।",
            "Power plant mein turbine ghoomne se bijli banti hai. Door tak loss bachane ke liye high voltage par bhejte hain, aur gali ke transformer se safe 230 V ghar aati hai.",
        ),
        "steps": [
            {
                "cue_id": "step-1",
                "title": _pick(lang, "1. Turbine Spins the Generator", "1. पावर प्लांट में उत्पादन", "1. Power Plant Mein Bijli Banna"),
                "narration_segment": _pick(
                    lang,
                    "In a power station, steam, flowing water, or wind spins giant turbine blades inside a magnetic coil to generate electricity.",
                    "पावर प्लांट में भाप, पानी या हवा बड़े टरबाइन को घुमाती है, जिससे चुंबक और कॉइल के बीच बिजली पैदा होती है।",
                    "Power plant mein bhaap, paani ya hawa giant turbine ghoomati hai aur magnet-coil se bijli paida hoti hai.",
                ),
                "display_text": "Mechanical spinning energy -> Electrical energy (11 kV)",
                "highlight_ids": ["plant", "gen-to-up"],
                "formula_or_key_term": "Generator (~11,000 V)",
                "duration_hint_ms": 4300,
            },
            {
                "cue_id": "step-2",
                "title": _pick(lang, "2. Step-Up Transformer & Tall Pylons", "2. हाई-वोल्टेज ट्रांसमिशन", "2. High Voltage Par Long Travel"),
                "narration_segment": _pick(
                    lang,
                    "Think of water in a long pipe! Pushing power at high voltage lowers current so wires do not heat up and waste energy across cities.",
                    "लंबी तारों में ऊर्जा बर्बाद न हो, इसलिए स्टेप-अप ट्रांसफ़ॉर्मर वोल्टेज बढ़ाकर लाखों वोल्ट तक पहुँचाता है।",
                    "Door tak travel mein wires garam na hon, isliye Step-Up transformer voltage ko badha kar tall towers ke through bhejta hai.",
                ),
                "display_text": "Step-Up Transformer boosts voltage up to 220 kV+",
                "highlight_ids": ["step-up", "up-to-grid", "grid"],
                "formula_or_key_term": "High Voltage = Low Heat Loss",
                "duration_hint_ms": 4500,
            },
            {
                "cue_id": "step-3",
                "title": _pick(lang, "3. Step-Down Substation to Home (230 V)", "3. मोहल्ले से घर तक 230 V", "3. Safe 230 V Ghar Tak"),
                "narration_segment": _pick(
                    lang,
                    "Near your colony, a street pole transformer steps voltage safely down to 230 volts, then cables carry power through your meter to fans and bulbs!",
                    "आपके मोहल्ले का ट्रांसफ़ॉर्मर वोल्टेज को घटाकर सुरक्षित 230 वोल्ट कर देता है, और फिर तारों से बिजली घर के स्विच तक आती है।",
                    "Tumhare mohalle ke paas transformer voltage ko safe 230 V par laata hai, aur meter se hokar tumhare ghar ke fan aur bulb chalte hain!",
                ),
                "display_text": "Substation -> Pole Transformer -> 230 V Household Supply",
                "highlight_ids": ["grid-to-sub", "substation", "sub-to-home", "home"],
                "formula_or_key_term": "India Household Supply: 230 V, 50 Hz",
                "duration_hint_ms": 4500,
            },
        ],
        "check_question": _pick(
            lang,
            "Why do we increase the voltage with a step-up transformer before sending electricity over long distances?",
            "लंबी दूरी तक बिजली भेजने से पहले वोल्टेज क्यों बढ़ाया जाता है?",
            "Door tak bijli bhejne se pehle step-up transformer voltage kyun badhata hai?",
        ),
        "expected_concepts": ["loss", "heat", "waste", "distance"],
    }


def _build_gravity_lesson(lang: LanguageCode, simplify: bool) -> Dict[str, Any]:
    return {
        "topic_slug": "gravity-earth-pull",
        "topic_title": "Why Do Objects Fall Towards Earth? (Gravity)",
        "component": "threejs_scene" if not simplify else "dynamic_scene",
        "renderer": "threejs" if not simplify else "svg",
        "visual_type": "3d_scene" if not simplify else "2d_simulation",
        "subtitle": _pick(
            lang,
            "Gravitational Pull Toward Earth's Center (g = 9.8 m/s²)",
            "पृथ्वी का गुरुत्वाकर्षण बल (g = 9.8 m/s²)",
            "Gravity Force: Earth Pulls Every Mass Toward Its Center!",
        ),
        "props": {"sceneMode": "gravity_orbit"},
        "scene_spec": {
            "backdrop": "physics",
            "formula_banner": "Weight Force F = m × g  (g ≈ 9.8 m/s² on Earth)",
            "actors": [
                {"id": "apple", "label": "Falling Apple", "sublabel": "Mass = 0.2 kg", "kind": "circle", "x": 28, "y": 24, "color": "#EF4444", "unit": "F = 1.96 N ↓"},
                {"id": "stone", "label": "Falling Stone", "sublabel": "Mass = 2 kg", "kind": "weight", "x": 72, "y": 24, "color": "#F59E0B", "unit": "F = 19.6 N ↓"},
                {"id": "earth", "label": "Earth Center", "sublabel": "Huge Mass pulls everything inward", "kind": "earth", "x": 50, "y": 76, "color": "#2563EB"},
            ],
            "flows": [
                {"id": "pull-1", "from_id": "apple", "to_id": "earth", "label": "Gravity ↓ 9.8 m/s²", "color": "#783CEB", "style": "force"},
                {"id": "pull-2", "from_id": "stone", "to_id": "earth", "label": "Gravity ↓ 9.8 m/s²", "color": "#D946A8", "style": "force"},
            ],
        },
        "summary_text": _pick(
            lang,
            "Earth has enormous mass, so it creates an invisible pulling force called Gravity toward its center. That pull accelerates falling objects downward at 9.8 m/s² and even keeps the Moon in orbit!",
            "पृथ्वी का द्रव्यमान बहुत अधिक है, इसलिए वह हर वस्तु को अपने केंद्र की ओर खींचती है—इसे गुरुत्वाकर्षण (Gravity) कहते हैं। इसी बल से चीज़ें नीचे गिरती हैं और चाँद भी कक्षा में रहता है।",
            "Earth ka mass bahut zyada hai, isliye woh har object ko apne center ki taraf khinchti hai—ise Gravity kehte hain! Isi se objects neeche girte hain aur Moon orbit mein rehta hai.",
        ),
        "steps": [
            {
                "cue_id": "step-1",
                "title": _pick(lang, "1. Every Mass Attracts Other Mass", "1. द्रव्यमान का आकर्षण बल", "1. Har Mass Ek Doosre Ko Khinchta Hai"),
                "narration_segment": _pick(
                    lang,
                    "Jump into the air—why do you always come back down? Because anything with mass pulls on other objects, and Earth is gigantic compared to a ball or apple!",
                    "जब आप हवा में उछलते हैं, तो हमेशा नीचे क्यों आते हैं? क्योंकि हर द्रव्यमान वाली वस्तु दूसरी वस्तु को खींचती है, और पृथ्वी बहुत विशाल है।",
                    "Jab aap upar jump karte ho, wapas neeche kyun aate ho? Kyunki Earth ka mass bahut bada hai aur woh sab cheezon ko apne center ki taraf pull karti hai!",
                ),
                "display_text": "Earth's huge mass creates an inward gravitational pull",
                "highlight_ids": ["earth", "apple"],
                "formula_or_key_term": "Gravity -> Toward Center",
                "duration_hint_ms": 4400,
            },
            {
                "cue_id": "step-2",
                "title": _pick(lang, "2. Acceleration g = 9.8 m/s²", "2. गुरुत्वीय त्वरण g = 9.8 m/s²", "2. Sab Ek Speed Se Accelerate Hote Hain"),
                "narration_segment": _pick(
                    lang,
                    "Without air resistance, a heavy stone and a light marble dropped together accelerate at the same rate: 9.8 meters per second squared!",
                    "यदि हवा का अवरोध न हो, तो एक भारी पत्थर और हल्का कंचा दोनों एक साथ 9.8 m/s² की दर से नीचे गिरेंगे!",
                    "Agar hawa na roke, toh heavy stone aur light ball dono exact same acceleration 9.8 m/s² se neeche aate hain!",
                ),
                "display_text": "All objects accelerate downward at g ≈ 9.8 m/s² (in vacuum)",
                "highlight_ids": ["pull-1", "pull-2", "stone"],
                "formula_or_key_term": "g = 9.8 m/s²",
                "duration_hint_ms": 4500,
            },
            {
                "cue_id": "step-3",
                "title": _pick(lang, "3. Why Down Feels Radial", "3. चारों तरफ़ केंद्र की ओर खिंचाव", "3. Earth Ke Har Side Par Center Ki Taraf"),
                "narration_segment": _pick(
                    lang,
                    "Whether someone stands in India or on the opposite side of the globe, 'down' always points straight toward Earth's center—so nobody falls off!",
                    "चाहे कोई भारत में खड़ा हो या पृथ्वी के दूसरे छोर पर, 'नीचे' की दिशा हमेशा पृथ्वी के केंद्र की ओर होती है।",
                    "Chahe India ho ya globe ki doosri side, 'down' hamesha Earth ke center ki taraf hota hai—koi space mein nahi girta!",
                ),
                "display_text": "Gravity acts radially inward everywhere on Earth & keeps orbits curved",
                "highlight_ids": ["earth", "pull-1", "pull-2"],
                "formula_or_key_term": "F = G·(M·m)/r²",
                "duration_hint_ms": 4300,
            },
        ],
        "check_question": _pick(
            lang,
            "Toward which point does Earth's gravity pull every object?",
            "पृथ्वी का गुरुत्वाकर्षण हर वस्तु को किस दिशा या बिंदु की ओर खींचता है?",
            "Earth ki gravity har object ko kis point ki taraf khinchti hai?",
        ),
        "expected_concepts": ["center", "earth", "down"],
    }


def _build_rainbow_lesson(lang: LanguageCode) -> Dict[str, Any]:
    return {
        "topic_slug": "rainbow-refraction-dispersion",
        "topic_title": "Why Does a Rainbow Form?",
        "component": "dynamic_scene",
        "renderer": "svg",
        "visual_type": "2d_simulation",
        "subtitle": _pick(
            lang,
            "White Sunlight + Raindrop Prism: Refraction -> Reflection -> VIBGYOR Dispersion",
            "इंद्रधनुष कैसे बनता है: अपवर्तन -> आंतरिक परावर्तन -> वर्ण-विक्षेपण (VIBGYOR)",
            "Optics Simulation: White Light Splits Into 7 VIBGYOR Colors in Raindrops!",
        ),
        "scene_spec": {
            "backdrop": "sky",
            "formula_banner": "White Light = 7 Colors (VIBGYOR) • Red bends least, Violet bends most",
            "actors": [
                {"id": "sun", "label": "White Sunlight", "sublabel": "Contains 7 colors", "kind": "sun", "x": 14, "y": 32, "color": "#F59E0B"},
                {"id": "drop", "label": "Raindrop Prism", "sublabel": "Refracts & reflects", "kind": "raindrop", "x": 48, "y": 46, "color": "#38BDF8"},
                {"id": "spectrum", "label": "VIBGYOR Arc", "sublabel": "40°–42° Rainbow", "kind": "prism", "x": 83, "y": 32, "color": "#D946A8"},
                {"id": "eye", "label": "Observer", "sublabel": "Sun behind you", "kind": "badge", "x": 83, "y": 76, "color": "#783CEB"},
            ],
            "flows": [
                {"id": "white-beam", "from_id": "sun", "to_id": "drop", "label": "Refraction entry", "color": "#FBBF24", "style": "arrow"},
                {"id": "rainbow-beam", "from_id": "drop", "to_id": "spectrum", "label": "Dispersion (7 colors)", "color": "#EC4899", "style": "spectrum"},
                {"id": "view-ray", "from_id": "drop", "to_id": "eye", "label": "Internal reflection", "color": "#2563EB", "style": "dashed"},
            ],
        },
        "summary_text": _pick(
            lang,
            "White sunlight is actually a bundle of 7 colors (VIBGYOR)! After rain, millions of tiny water droplets act like glass prisms—bending (refracting), bouncing internally, and splitting sunlight into a glowing rainbow arc.",
            "सूर्य का सफेद प्रकाश असल में 7 रंगों (VIBGYOR) से बना है। बारिश के बाद हवा में तैरती पानी की बूँदें छोटे प्रिज़्म की तरह काम करती हैं—वे प्रकाश को मोड़ती हैं और 7 रंगों में बाँट देती हैं।",
            "White sunlight mein actually 7 colors (VIBGYOR) chhupe hote hain! Baarish ke baad tiny raindrops prism ki tarah light ko bend aur split karke rainbow banate hain.",
        ),
        "steps": [
            {
                "cue_id": "step-1",
                "title": _pick(lang, "1. White Light Enters Raindrop (Refraction)", "1. बूँद में प्रवेश और अपवर्तन", "1. White Light Raindrop Mein Bend Hoti Hai"),
                "narration_segment": _pick(
                    lang,
                    "When sunlight hits a raindrop from behind you, it slows down entering water and bends—this bending is called Refraction!",
                    "जब सूर्य का सफेद प्रकाश पानी की बूँद में प्रवेश करता है, तो वह धीमा होकर मुड़ता है—इसे अपवर्तन (Refraction) कहते हैं।",
                    "Jab sunlight raindrop mein enter karti hai, paani mein slow hokar bend ho jati hai—ise Refraction kehte hain!",
                ),
                "display_text": "Air -> Water boundary slows and bends white sunlight",
                "highlight_ids": ["sun", "white-beam", "drop"],
                "formula_or_key_term": "Refraction (Bending of Light)",
                "duration_hint_ms": 4300,
            },
            {
                "cue_id": "step-2",
                "title": _pick(lang, "2. Splits into VIBGYOR (Dispersion)", "2. सात रंगों में विभाजन", "2. 7 Colors Mein Split (Dispersion)"),
                "narration_segment": _pick(
                    lang,
                    "Each color bends by a slightly different angle! Violet bends the most and Red bends the least, fanning out the 7 VIBGYOR colors inside the drop.",
                    "हर रंग अलग कोण पर मुड़ता है—बैंगनी सबसे अधिक और लाल सबसे कम! इस तरह बूँद के अंदर सातों रंग अलग हो जाते हैं।",
                    "Har color thoda alag angle par bend hota hai—Violet sabse zyada aur Red sabse kam, toh 7 VIBGYOR colors alag ho jate hain!",
                ),
                "display_text": "Violet bends most, Red bends least -> VIBGYOR",
                "highlight_ids": ["drop", "rainbow-beam", "spectrum"],
                "formula_or_key_term": "VIBGYOR (Dispersion)",
                "duration_hint_ms": 4600,
            },
            {
                "cue_id": "step-3",
                "title": _pick(lang, "3. Bounces Back to Your Eyes", "3. आंतरिक परावर्तन और इंद्रधनुष", "3. Internal Reflection Se Rainbow Dikhna"),
                "narration_segment": _pick(
                    lang,
                    "The split colors bounce off the back inner wall of the raindrop and exit toward your eyes around 42 degrees—forming a giant colorful rainbow opposite the Sun!",
                    "यह बंटा हुआ प्रकाश बूँद की पिछली दीवार से टकराकर आपकी आँखों की ओर लौटता है—इसीलिए इंद्रधनुष हमेशा सूर्य की विपरीत दिशा में दिखता है।",
                    "Yeh colors raindrop ke pichhle hisse se bounce hokar aapki eyes tak aate hain—isliye rainbow hamesha Sun ke opposite side par dikhta hai!",
                ),
                "display_text": "Internal reflection sends 40°–42° colored rays to observer",
                "highlight_ids": ["view-ray", "eye", "spectrum"],
                "formula_or_key_term": "40° (Violet) to 42° (Red)",
                "duration_hint_ms": 4400,
            },
        ],
        "check_question": _pick(
            lang,
            "Which phenomenon splits white sunlight into 7 colors—and which color bends the most?",
            "सफेद प्रकाश के सात रंगों में बँटने की घटना को क्या कहते हैं, और कौन-सा रंग सबसे अधिक मुड़ता है?",
            "White light ke 7 colors mein split hone ko kya kehte hain aur kaunsa color sabse zyada bend hota hai?",
        ),
        "expected_concepts": ["dispersion", "violet", "refraction"],
    }


def _build_lever_lesson(lang: LanguageCode) -> Dict[str, Any]:
    return {
        "topic_slug": "lever-simple-machine",
        "topic_title": "How Does a Lever Work?",
        "component": "dynamic_scene",
        "renderer": "svg",
        "visual_type": "2d_simulation",
        "subtitle": _pick(
            lang,
            "Simple Machine Physics: Effort × Effort Arm = Load × Load Arm",
            "उत्तोलक सिद्धांत: आयास × आयास भुजा = भार × भार भुजा",
            "See-Saw Physics: Small Effort + Longer Arm = Lifts Heavy Load!",
        ),
        "scene_spec": {
            "backdrop": "physics",
            "formula_banner": "Mechanical Advantage = Effort Arm ÷ Load Arm",
            "actors": [
                {"id": "load", "label": "Heavy Load", "sublabel": "Rock (400 N)", "kind": "weight", "x": 22, "y": 46, "color": "#DC2626", "unit": "400 N"},
                {"id": "fulcrum", "label": "Fulcrum", "sublabel": "Fixed pivot", "kind": "fulcrum", "x": 38, "y": 66, "color": "#F59E0B"},
                {"id": "beam", "label": "Rigid Lever Bar", "sublabel": "Effort Arm 3x longer", "kind": "lever_beam", "x": 54, "y": 54, "color": "#2563EB"},
                {"id": "effort", "label": "Your Effort", "sublabel": "Push down", "kind": "badge", "x": 84, "y": 38, "color": "#059669", "unit": "133 N ↓"},
            ],
            "flows": [
                {"id": "push-down", "from_id": "effort", "to_id": "beam", "label": "Push down longer arm", "color": "#10B981", "style": "force"},
                {"id": "lift-up", "from_id": "beam", "to_id": "load", "label": "Lifts 3× Load!", "color": "#783CEB", "style": "force"},
            ],
        },
        "summary_text": _pick(
            lang,
            "A lever is a rigid bar resting on a fixed turning point called the Fulcrum. By making the Effort Arm longer than the Load Arm, a small push lifts a much heavier rock—just like a see-saw or crowbar!",
            "उत्तोलक (Lever) एक कठोर छड़ होती है जो आलंब (Fulcrum) नाम के स्थिर बिंदु पर घूमती है। लंबी भुजा पर थोड़ा-सा बल लगाकर भारी बोझ आसानी से उठाया जा सकता है।",
            "Lever ek seedha bar hota hai jo ek fixed point (Fulcrum) par ghoomta hai. Longer side par chhota push lagakar aap heavy load aaram se utha sakte ho!",
        ),
        "steps": [
            {
                "cue_id": "step-1",
                "title": _pick(lang, "1. Meet Load, Fulcrum & Effort", "1. भार, आलंब और आयास", "1. Teen Parts: Load, Fulcrum, Effort"),
                "narration_segment": _pick(
                    lang,
                    "Every lever has three heroes: the heavy Load you want to move, the Fulcrum pivot underneath, and the Effort push you apply.",
                    "हर उत्तोलक के तीन मुख्य भाग होते हैं—भारी भार (Load), बीच का आधार आलंब (Fulcrum), और आपका लगाया बल यानी आयास (Effort)।",
                    "Har lever mein 3 parts hote hain: jo heavy pathar uthana hai woh Load, neeche ka support point Fulcrum, aur aapka push Effort!",
                ),
                "display_text": "3 Components: Fulcrum (pivot), Load, and Effort",
                "highlight_ids": ["load", "fulcrum", "beam"],
                "formula_or_key_term": "Fulcrum + Lever Arm",
                "duration_hint_ms": 4300,
            },
            {
                "cue_id": "step-2",
                "title": _pick(lang, "2. Move Fulcrum Closer to Load", "2. आलंब को भार के पास रखें", "2. Effort Arm Lamba Karein"),
                "narration_segment": _pick(
                    lang,
                    "When you place the fulcrum close to the heavy rock, your Effort Arm becomes 3 times longer! Now you only need one-third the force to lift the rock.",
                    "जब आप आलंब को भारी पत्थर के करीब रखते हैं, तो आपकी भुजा 3 गुनी लंबी हो जाती है—और आपको केवल एक-तिहाई बल लगाना पड़ता है!",
                    "Jab fulcrum load ke paas rakhte hain, effort arm 3 times lamba ho jata hai—toh sirf one-third force mein rock uth jata hai!",
                ),
                "display_text": "Longer Effort Arm -> Multiplies your force (400 N lifted with 133 N)",
                "highlight_ids": ["effort", "push-down", "lift-up"],
                "formula_or_key_term": "F_effort × d_effort = F_load × d_load",
                "duration_hint_ms": 4600,
            },
        ],
        "check_question": _pick(
            lang,
            "To lift a heavy stone using less force, should you place the fulcrum closer to the stone or closer to your hand?",
            "कम बल से भारी पत्थर उठाने के लिए आलंब (Fulcrum) को पत्थर के पास रखना चाहिए या अपने हाथ के पास?",
            "Kam force se heavy stone uthane ke liye fulcrum ko stone ke paas rakhna chahiye ya apne haath ke paas?",
        ),
        "expected_concepts": ["stone", "load", "closer", "longer effort"],
    }


def _build_mass_vs_weight_lesson(lang: LanguageCode) -> Dict[str, Any]:
    return {
        "topic_slug": "mass-vs-weight-comparison",
        "topic_title": "Difference Between Mass and Weight",
        "component": "comparative_board",
        "renderer": "svg",
        "visual_type": "comparative_demonstration",
        "subtitle": _pick(
            lang,
            "Earth vs Moon Experiment: Mass Stays 60 kg, Weight Drops 6×!",
            "पृथ्वी बनाम चाँद: द्रव्यमान (60 kg) समान रहता है, भार (Weight) 6 गुना घट जाता है!",
            "Earth vs Moon Test: Mass Constant (kg), Weight Changes With Gravity (N)!",
        ),
        "scene_spec": {
            "backdrop": "physics",
            "formula_banner": "Mass (m) = Matter inside (kg, constant)  |  Weight (W = m × g) = Gravity pull (Newton)",
            "mode_data": {
                "left_title": "Mass (द्रव्यमान) — Constant!",
                "left_points": [
                    "Amount of matter in an object",
                    "Unit: Kilogram (kg)",
                    "On Earth: 60 kg • On Moon: 60 kg (SAME!)",
                    "Measured with beam balance",
                ],
                "right_title": "Weight (भार) — Changes!",
                "right_points": [
                    "Gravitational pull on that mass (W = m × g)",
                    "Unit: Newton (N)",
                    "On Earth: 588 N • On Moon: ~98 N (1/6th!)",
                    "Measured with spring scale",
                ],
            },
        },
        "summary_text": _pick(
            lang,
            "Mass is the amount of matter inside you (measured in kg) and NEVER changes anywhere in the universe. Weight is gravity's pull on that mass (W = m × g, measured in Newtons)—so on the Moon your weight drops to one-sixth while your mass stays the same!",
            "द्रव्यमान (Mass) वस्तु में मौजूद पदार्थ की मात्रा है (इकाई: kg) जो ब्रह्मांड में कहीं भी नहीं बदलती। भार (Weight = m × g) गुरुत्वाकर्षण बल है (इकाई: Newton), इसलिए चाँद पर भार 1/6 रह जाता है!",
            "Mass aapke andar ke matter ki quantity hai (kg) jo kabhi nahi badalta. Weight gravity ka pull hai (W = m × g, Newton), isliye Moon par weight 1/6th ho jata hai!",
        ),
        "steps": [
            {
                "cue_id": "step-1",
                "title": _pick(lang, "1. Mass = Amount of Matter (kg)", "1. द्रव्यमान = पदार्थ की मात्रा (kg)", "1. Mass Matlab Ander Ka Matter (kg)"),
                "narration_segment": _pick(
                    lang,
                    "Suppose an astronaut has a mass of 60 kilograms on Earth. Fly them to the Moon—not a single atom disappeared, so their mass is STILL 60 kilograms!",
                    "मान लीजिए एक अंतरिक्ष यात्री का द्रव्यमान पृथ्वी पर 60 किलोग्राम है। चाँद पर जाने के बाद भी उनके शरीर का पदार्थ वही है, इसलिए द्रव्यमान 60 kg ही रहेगा!",
                    "Socho ek astronaut ka mass Earth par 60 kg hai. Agar woh Moon par jaye, toh bhi unke body ka matter wahi hai—toh mass STILL 60 kg rahega!",
                ),
                "display_text": "Mass = 60 kg on Earth = 60 kg on the Moon",
                "highlight_ids": ["left-card"],
                "formula_or_key_term": "Mass Unit: kg (Constant)",
                "duration_hint_ms": 4500,
            },
            {
                "cue_id": "step-2",
                "title": _pick(lang, "2. Weight = Gravity Pull (W = m × g)", "2. भार = गुरुत्वाकर्षण बल (Newton)", "2. Weight Matlab Gravity Ka Pull (N)"),
                "narration_segment": _pick(
                    lang,
                    "Weight is a force measured in Newtons: Weight equals mass times gravity! Earth pulls at 9.8 m/s² (588 Newtons), while the Moon has 6 times weaker gravity (~98 Newtons)—so they can jump super high!",
                    "भार का अर्थ है पृथ्वी या चाँद का खिंचाव बल (W = m × g), जिसे न्यूटन में नापते हैं। चाँद पर गुरुत्वाकर्षण 6 गुना कम होने से भार 588 N से घटकर 98 N रह जाता है!",
                    "Weight ek force hai jo Newton mein measure hota hai: W = m × g. Moon par gravity 6 times kam hai, isliye weight 588 N se ghat kar 98 N ho jata hai!",
                ),
                "display_text": "Weight Earth = 588 N  vs  Weight Moon = 98 N",
                "highlight_ids": ["right-card"],
                "formula_or_key_term": "W = m × g (Unit: Newton)",
                "duration_hint_ms": 4700,
            },
        ],
        "check_question": _pick(
            lang,
            "If your mass is 42 kg on Earth, what will your mass be on the Moon—and will your weight increase or decrease?",
            "यदि पृथ्वी पर आपका द्रव्यमान 42 kg है, तो चाँद पर आपका द्रव्यमान कितना होगा और भार बढ़ेगा या घटेगा?",
            "Agar Earth par aapka mass 42 kg hai, toh Moon par mass kitna hoga aur weight kam hoga ya zyada?",
        ),
        "expected_concepts": ["42", "same", "decrease", "less"],
    }


def _build_rocket_launch_lesson(lang: LanguageCode, simplify: bool) -> Dict[str, Any]:
    return {
        "topic_slug": "rocket-launch-newton",
        "topic_title": "How Does a Rocket Launch? (Newton's Third Law)",
        "component": "comparative_board" if simplify else "dynamic_scene",
        "renderer": "svg",
        "visual_type": "comparative_demonstration" if simplify else "2d_simulation",
        "subtitle": _pick(
            lang,
            "Action-Reaction Propulsion: Exhaust Gas Pushes Down -> Thrust Pushes Rocket Up!",
            "क्रिया-प्रतिक्रिया सिद्धांत: तेज़ गैस नीचे निकलती है -> रॉकेट ऊपर उड़ता है!",
            "Newton's 3rd Law: Hot Exhaust Neeche -> Equal & Opposite Thrust Upar!",
        ),
        "props": {},
        "scene_spec": {
            "backdrop": "space",
            "formula_banner": "Newton's 3rd Law: Action (Exhaust Down) = Reaction (Thrust Up)  |  Launch when Thrust > Weight",
            "actors": [
                {"id": "fuel", "label": "Fuel + Oxidizer", "sublabel": "Burns inside chamber", "kind": "battery", "x": 20, "y": 54, "color": "#F59E0B"},
                {"id": "rocket", "label": "Rocket Body", "sublabel": "Pushed upward", "kind": "station", "x": 50, "y": 38, "color": "#2563EB", "unit": "Thrust ↑"},
                {"id": "exhaust", "label": "Hot Exhaust Gas", "sublabel": "Blasts downward", "kind": "wave", "x": 50, "y": 76, "color": "#EF4444", "unit": "Action ↓"},
                {"id": "gravity", "label": "Earth Gravity", "sublabel": "Pulls downward", "kind": "earth", "x": 82, "y": 64, "color": "#059669"},
            ],
            "flows": [
                {"id": "burn-flow", "from_id": "fuel", "to_id": "rocket", "label": "Combustion energy", "color": "#F59E0B", "style": "particles"},
                {"id": "exhaust-down", "from_id": "rocket", "to_id": "exhaust", "label": "Action: Gas pushed down", "color": "#EF4444", "style": "force"},
                {"id": "thrust-up", "from_id": "exhaust", "to_id": "rocket", "label": "Reaction: Thrust lifts up!", "color": "#38BDF8", "style": "force"},
                {"id": "gravity-pull", "from_id": "rocket", "to_id": "gravity", "label": "Gravity pulls back", "color": "#10B981", "style": "dashed"},
            ],
            "mode_data": {
                "left_title": "Action Force (Downward)",
                "left_points": [
                    "Fuel & oxidizer burn inside the engine",
                    "Super-hot gas shoots out of nozzle downward",
                    "Like letting go of an inflated balloon!",
                ],
                "right_title": "Reaction Thrust (Upward)",
                "right_points": [
                    "Gas pushes rocket equally upward (Newton's 3rd Law)",
                    "Lift-off happens when Thrust > Gravity (Weight)",
                    "Works even in airless outer space!",
                ],
            },
        },
        "summary_text": _pick(
            lang,
            "A rocket launches using Newton's Third Law of Motion! Burning fuel shoots high-speed exhaust gas downward (Action), which creates an equal and opposite upward push called Thrust (Reaction)—lifting the rocket once Thrust beats Earth's gravity.",
            "रॉकेट न्यूटन के गति के तीसरे नियम से उड़ता है! ईंधन जलकर तेज़ गर्म गैस नीचे की ओर छोड़ता है (क्रिया), जिससे बराबर और विपरीत ऊपर की ओर बल यानी थ्रस्ट (प्रतिक्रिया) बनता है जो गुरुत्वाकर्षण को पार कर रॉकेट को अंतरिक्ष में ले जाता है।",
            "Rocket Newton ke 3rd Law se launch hota hai! Jab fuel jalkar hot exhaust gas ko tezi se neeche bhejta hai (Action), toh equal aur opposite upward push yaani Thrust (Reaction) rocket ko gravity ke against upar utha deta hai!",
        ),
        "steps": [
            {
                "cue_id": "step-1",
                "title": _pick(lang, "1. Fuel Burns Inside Engine", "1. इंजन में ईंधन का दहन", "1. Rocket Engine Mein Fuel Jalta Hai"),
                "narration_segment": _pick(
                    lang,
                    "Inside the rocket's combustion chamber, fuel mixes with an oxidizer and burns violently, creating super-hot, high-pressure gas!",
                    "रॉकेट के दहन कक्ष में ईंधन और ऑक्सीडाइज़र मिलकर जलते हैं, जिससे अत्यधिक गर्म और उच्च दाब वाली गैस बनती है।",
                    "Sabse pehle rocket ke engine chamber mein fuel aur oxidizer milkar jalte hain aur high-pressure hot gas banate hain!",
                ),
                "display_text": "Fuel + Oxidizer -> High-pressure hot gas",
                "highlight_ids": ["fuel", "burn-flow"],
                "formula_or_key_term": "Chemical Energy -> Thermal Pressure",
                "duration_hint_ms": 4300,
            },
            {
                "cue_id": "step-2",
                "title": _pick(lang, "2. Hot Exhaust Blasts Downward (Action)", "2. गर्म गैस का नीचे निकलना (क्रिया)", "2. Exhaust Gas Neeche Blast Hoti Hai"),
                "narration_segment": _pick(
                    lang,
                    "The nozzle focuses this hot gas into a supersonic jet blasting downward—just like air rushing out of an untied balloon!",
                    "नोज़ल इस गर्म गैस को तेज़ वेग से नीचे की ओर धकेलता है—ठीक वैसे ही जैसे हवा से भरे गुब्बारे का मुँह छोड़ने पर हवा नीचे निकलती है।",
                    "Nozzle is hot gas ko full speed se neeche blast karta hai—bilkul waise hi jaise fula hua balloon chhodne par hawa neeche nikalti hai!",
                ),
                "display_text": "Action Force: Exhaust gas pushed downward",
                "highlight_ids": ["exhaust", "exhaust-down"],
                "formula_or_key_term": "Action Force (Downward)",
                "duration_hint_ms": 4400,
            },
            {
                "cue_id": "step-3",
                "title": _pick(lang, "3. Equal Upward Thrust (Reaction)", "3. ऊपर की ओर थ्रस्ट बल (प्रतिक्रिया)", "3. Equal Thrust Rocket Ko Upar Uthata Hai"),
                "narration_segment": _pick(
                    lang,
                    "By Newton's Third Law, pushing gas down creates an equal and opposite upward force called Thrust. When Thrust is stronger than Gravity, the rocket lifts off!",
                    "न्यूटन के तीसरे नियम के अनुसार गैस के नीचे जाने से रॉकेट पर ऊपर की ओर बराबर बल (थ्रस्ट) लगता है। जब थ्रस्ट गुरुत्वाकर्षण से अधिक होता है, रॉकेट उड़ जाता है!",
                    "Newton ke 3rd Law se equal opposite push upar lagta hai jise Thrust kehte hain. Jab Thrust Earth ki Gravity se zyada ho jata hai, rocket lift-off karta hai!",
                ),
                "display_text": "Thrust > Weight (Gravity) -> Rocket accelerates upward!",
                "highlight_ids": ["rocket", "thrust-up", "gravity"],
                "formula_or_key_term": "Thrust > Weight (Lift-off!)",
                "duration_hint_ms": 4700,
            },
        ],
        "check_question": _pick(
            lang,
            "Which force pushes a rocket upward when hot exhaust gases shoot downward—and what force must it overcome to lift off?",
            "गर्म गैस के नीचे निकलने पर रॉकेट को ऊपर कौन-सा बल धकेलता है, और उड़ने के लिए इसे किस बल को पार करना होता है?",
            "Exhaust gas neeche nikalne par rocket ko upar kaunsa force push karta hai, aur lift-off ke liye kise overcome karna padta hai?",
        ),
        "expected_concepts": ["thrust", "gravity", "reaction", "action"],
    }


def _extract_focus_terms(question: str) -> List[str]:
    stop = {
        "what", "why", "how", "does", "do", "is", "are", "the", "a", "an", "in", "on", "to", "for", "of", "and", "between",
        "explain", "hindi", "english", "hinglish", "kya", "hota", "hoti", "kaise", "kyun", "samjhao", "batao", "mein", "hai",
        "hain", "ka", "ki", "ke", "se", "ko", "aur", "par", "क्या", "क्यों", "कैसे", "होता", "होती", "है", "हैं", "में", "समझाओ", "बताओ",
    }
    words = [w for w in re.findall(r"[A-Za-z\u0900-\u097F0-9]+", question) if w.lower() not in stop and len(w) >= 2]
    return words[:5]


def _build_timeline_or_generic_lesson(
    question: str,
    analysis: QuestionUnderstandingResult,
    lang: LanguageCode,
    simplify: bool,
) -> Dict[str, Any]:
    """Open-ended analytical causal scene composer grounded in the student's actual question."""
    clean_topic = analysis.topic.strip()
    terms = _extract_focus_terms(question)
    lead_term = terms[0] if terms else clean_topic[:24]
    second_term = terms[1] if len(terms) > 1 else analysis.subject

    is_timeline = analysis.required_visualization_type == "timeline_map"
    component = "timeline_map" if is_timeline else ("comparative_board" if simplify else "dynamic_scene")
    vis_type = "timeline_map" if is_timeline else ("comparative_demonstration" if simplify else "animated_diagram")

    steps_raw = [
        {
            "cue_id": "step-1",
            "title": _pick(lang, f"1. Look at {lead_term}", f"1. {lead_term} को समझें", f"1. Pehle {lead_term} Dekho"),
            "narration_segment": _pick(
                lang,
                f"Let's take a close look at your question about {clean_topic}. Notice {lead_term} highlighted first on our visual board.",
                f"चलिए आपके प्रश्न '{clean_topic}' को आसान तरीके से समझते हैं। सबसे पहले चित्र में {lead_term} पर ध्यान दीजिए।",
                f"Chalo, {lead_term} ka simple example lekar '{clean_topic}' samajhte hain! Sabse pehle diagram mein {lead_term} ko dekho.",
            ),
            "display_text": f"{lead_term} interacts inside {analysis.subject} ({clean_topic})",
            "highlight_ids": ["factor-a", "stage-1"],
            "formula_or_key_term": lead_term,
            "duration_hint_ms": 4200,
        },
        {
            "cue_id": "step-2",
            "title": _pick(lang, f"2. How {lead_term} Drives Change", f"2. {lead_term} और {second_term} का संबंध", f"2. Kaise {lead_term} Asar Dalta Hai"),
            "narration_segment": _pick(
                lang,
                f"Now watch what happens next: {lead_term} interacts with {second_term}, creating the change described in your question!",
                f"अब देखिए आगे क्या होता है—{lead_term} और {second_term} आपस में जुड़कर यह प्रभाव पैदा करते हैं।",
                f"Ab dekho aage kya hota hai: {lead_term} aur {second_term} ek saath milkar change laate hain!",
            ),
            "display_text": f"Interaction: {lead_term} + {second_term} -> Observable change",
            "highlight_ids": ["flow-interact", "factor-b", "stage-2"],
            "formula_or_key_term": f"{lead_term} -> {second_term}",
            "duration_hint_ms": 4300,
        },
        {
            "cue_id": "step-3",
            "title": _pick(lang, f"3. Observed Result in {clean_topic[:30]}", f"3. अंतिम परिणाम", f"3. Final Asar Aur Yaad Rakhne Ka Tarika"),
            "narration_segment": _pick(
                lang,
                f"Putting it all together, that interaction explains {clean_topic} clearly for Class {analysis.class_level}!",
                f"इस तरह, यह चरणबद्ध संबंध '{clean_topic}' को पूरी तरह स्पष्ट कर देता है!",
                f"Toh ab samajh aaya! Yahi process '{clean_topic}' ko Class {analysis.class_level} ke liye clear banata hai.",
            ),
            "display_text": f"Result observed for '{clean_topic}'",
            "highlight_ids": ["outcome-node", "stage-3"],
            "formula_or_key_term": analysis.teaching_objective[:48],
            "duration_hint_ms": 4100,
        },
    ]

    return {
        "topic_slug": _slugify(clean_topic),
        "topic_title": clean_topic,
        "component": component,
        "renderer": "svg",
        "visual_type": vis_type,
        "fallback_used": True,
        "subtitle": _pick(
            lang,
            f"Visual Causal Diagram • {clean_topic} ({analysis.subject})",
            f"दृश्य व्याख्या • {clean_topic} ({analysis.subject})",
            f"Interactive Causal Diagram • {clean_topic} ({analysis.subject})",
        ),
        "scene_spec": {
            "backdrop": "earth" if analysis.subject in ("Geography", "History") else "lab",
            "formula_banner": f"{analysis.subject}: {lead_term} -> {second_term} -> {clean_topic}",
            "actors": [
                {"id": "factor-a", "label": lead_term[:24], "sublabel": "Starting factor", "kind": "circle", "x": 20, "y": 50, "color": "#2563EB"},
                {"id": "factor-b", "label": second_term[:24], "sublabel": "Active process", "kind": "box", "x": 50, "y": 50, "color": "#783CEB"},
                {"id": "outcome-node", "label": "Observed Effect", "sublabel": clean_topic[:36], "kind": "badge", "x": 82, "y": 50, "color": "#D946A8"},
            ],
            "flows": [
                {"id": "flow-interact", "from_id": "factor-a", "to_id": "factor-b", "label": "Interacts with", "color": "#2563EB", "style": "particles"},
                {"id": "flow-result", "from_id": "factor-b", "to_id": "outcome-node", "label": "Explains", "color": "#D946A8", "style": "arrow"},
            ],
            "mode_data": {
                "left_title": f"Starting Factors ({lead_term})",
                "left_points": [f"Involves: {', '.join(terms) or clean_topic}", analysis.teaching_objective],
                "right_title": f"How It Works in {analysis.subject}",
                "right_points": [f"Connects {lead_term} to {second_term}", "Look at the step-by-step cause and effect"],
                "timeline": [
                    {"id": "stage-1", "phase": "Step 1", "title": lead_term, "detail": f"Focus on {lead_term} in {clean_topic}"},
                    {"id": "stage-2", "phase": "Step 2", "title": second_term, "detail": analysis.teaching_objective},
                    {"id": "stage-3", "phase": "Step 3", "title": "Outcome", "detail": f"Full answer to {clean_topic}"},
                ],
            },
        },
        "summary_text": _pick(
            lang,
            f"Let's break down '{clean_topic}' step by step using {lead_term} and {second_term}. {analysis.teaching_objective}",
            f"आइए '{clean_topic}' को {lead_term} और {second_term} के उदाहरण से चरणबद्ध समझते हैं।",
            f"Chalo, '{clean_topic}' ko {lead_term} aur {second_term} ki help se step-by-step samajhte hain!",
        ),
        "steps": steps_raw,
        "check_question": _pick(
            lang,
            f"How does {lead_term} affect the outcome in '{clean_topic}'?",
            f"'{clean_topic}' में {lead_term} क्या भूमिका निभाता है?",
            f"'{clean_topic}' mein {lead_term} ka kya role hota hai—apne words mein batao?",
        ),
        "expected_concepts": [t.lower() for t in terms[:4]] or ["concept"],
    }


def synthesize_dynamic_lesson(
    question: str,
    analysis: QuestionUnderstandingResult,
    simplify: bool = False,
) -> Dict[str, Any]:
    """Synthesize a genuine dynamic visual lesson across English, Hindi, and Hinglish."""
    q = question.lower().strip()
    lang = analysis.language

    # 1. Mathematical & Graphing Engines
    if analysis.required_visualization_type == "interactive_graph" or any(k in q for k in ("graph", "plot", "coordinate", "ग्राफ")):
        return _synthesize_graph_lesson(question, lang)

    if any(k in q for k in ("algebra", "equation", "solve", "samikaran", "समीकरण")) or EQUATION_IN_TEXT(question):
        alg = _solve_linear_equation_steps(question, lang)
        if alg:
            return alg

    if any(k in q for k in ("equivalent", "fraction", "bhinn", "tulya", "samtulya", "समतुल्य", "तुल्य", "भिन्न")) or re.search(r"\b\d+\s*/\s*\d+\b", q):
        return _synthesize_equivalent_fractions_lesson(question, lang)

    if any(k in q for k in ("triangle", "angle", "geometry", "polygon", "tribhuj", "त्रिभुज", "कोण")):
        return _synthesize_geometry_lesson(question, lang)

    # 2. Scientific Dynamic Simulations & Mechanisms (English + Hindi + Hinglish)
    if any(
        k in q
        for k in (
            "moon", "crescent", "full moon", "lunar", "phase",
            "chand", "chaand", "chandrama", "amavasya", "purnima",
            "चाँद", "चांद", "चंद्रमा", "अमावस्या", "पूर्णिमा",
        )
    ):
        return _build_moon_phases_lesson(lang, simplify)

    if any(
        k in q
        for k in (
            "heart", "blood", "circulat", "arter", "vein", "pump",
            "hriday", "dil", "rakt", "khoon", "हृदय", "दिल", "रक्त", "खून", "पंप",
        )
    ):
        return _build_heart_circulation_lesson(lang, simplify)

    if any(
        k in q
        for k in (
            "electricity reach", "reach our homes", "power plant", "transformer", "substation", "grid",
            "bijli ghar", "ghar tak", "बिजली", "पावर प्लांट", "ट्रांसफ़ॉर्मर", "ट्रांसफार्मर",
        )
    ):
        return _build_power_grid_lesson(lang, simplify)

    if any(
        k in q
        for k in (
            "gravity", "fall toward", "gravitational", "earth pull", "objects fall",
            "gurutvakarshan", "prithvi ki", "neeche gir", "गुरुत्वाकर्षण", "पृथ्वी की ओर", "गिरती", "गिरते",
        )
    ):
        return _build_gravity_lesson(lang, simplify)

    if any(
        k in q
        for k in (
            "rainbow", "prism", "dispersion", "vibgyor",
            "indradhanush", "satrangi", "इंद्रधनुष", "इन्द्रधनुष", "प्रिज्म",
        )
    ):
        return _build_rainbow_lesson(lang)

    if any(
        k in q
        for k in (
            "lever", "fulcrum", "pulley", "simple machine",
            "uttolak", "utholak", "उत्तोलक", "लीवर", "आलंब",
        )
    ):
        return _build_lever_lesson(lang)

    if any(k in q for k in ("mass and weight", "mass vs weight", "mass weight", "द्रव्यमान", "भार")):
        return _build_mass_vs_weight_lesson(lang)

    if any(k in q for k in ("rocket", "thruster", "propulsion", "spacecraft launch", "रॉकेट")):
        return _build_rocket_launch_lesson(lang, simplify)

    # 3. Open-ended scientific / humanities dynamic causal scene
    return _build_timeline_or_generic_lesson(question, analysis, lang, simplify)


def EQUATION_IN_TEXT(text: str) -> bool:
    return bool(re.search(r"[a-zA-Z]\s*[\+\-\*/]|\d+\s*[a-zA-Z]\s*[\+\-\=]", text))
