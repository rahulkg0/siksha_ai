from __future__ import annotations

import re
from typing import Optional

from app.core.config import Settings
from app.curriculum.ncert_catalog import CurriculumTopic, TOPIC_BY_SLUG
from app.providers.llm_provider import generate_structured_json
from app.schemas.teaching import QuestionUnderstandingResult, VisualType
from app.schemas.voice import LanguageCode
from app.services.language_service import detect_language
from app.services.learning_memory_service import LearnerContext

CONFUSION_PATTERNS = re.compile(
    r"\b(i don'?t understand|do not understand|didn'?t understand|didn'?t get|confused|"
    r"explain again|simpler|samajh nahi|samajh mein nahi|dobara samjhao|mushkil hai)\b",
    re.IGNORECASE,
)

EQUATION_PATTERN = re.compile(r"[a-zA-Z]\s*[\+\-\*/]|\d+\s*[a-zA-Z]\s*[\+\-\=]|[=]\s*[\-]?\d+")
FRACTION_PATTERN = re.compile(r"\b\d+/\d+\b|\b(fraction|fractions|numerator|denominator|equivalent fraction|bhinn)\b", re.I)

PREDEFINED_MATCH_RULES = {
    "photosynthesis": [
        "photosynthesis",
        "photo synthesis",
        "prakash sanshleshan",
        "plant food",
        "chlorophyll",
        "stomata",
        "प्रकाश संश्लेषण",
        "पौधे अपना भोजन",
        "plants make food",
        "how plants make food",
    ],
    "water-cycle": [
        "water cycle",
        "jal chakra",
        "जल चक्र",
        "evaporation",
        "condensation",
        "precipitation",
    ],
    "electric-circuit": [
        "electric circuit",
        "closed circuit",
        "open circuit",
        "switch and bulb",
        "battery and bulb",
        "simple circuit",
    ],
    "solar-system": [
        "solar system",
        "saur mandal",
        "सौर मंडल",
        "planets orbit",
        "planets around the sun",
    ],
    "grammar-tenses": [
        "subject verb object",
        "tenses",
        "past present future",
        "english grammar",
        "verb tense",
    ],
}

VALID_VIS_TYPES = {
    "animated_diagram",
    "step_by_step_illustration",
    "2d_simulation",
    "3d_scene",
    "math_visualization",
    "interactive_graph",
    "timeline_map",
    "comparative_demonstration",
    "labelled_illustration",
}


def match_exact_predefined_topic(question: str) -> Optional[CurriculumTopic]:
    """Only match a predefined catalog topic when the question explicitly targets that exact topic."""
    q = question.lower().strip()
    # Notice: "equivalent fractions" uses the dynamic math visualizer (with interactive equivalents),
    # whereas generic "fractions and ratios" matches the fractions topic only for general queries without "equivalent"
    # OR let's map fractions cleanly when requested.
    for slug, patterns in PREDEFINED_MATCH_RULES.items():
        if any(p in q for p in patterns):
            return TOPIC_BY_SLUG.get(slug)
    return None


def _heuristic_classify(
    question: str,
    class_level: int,
    language: LanguageCode,
    subject_hint: Optional[str] = None,
) -> QuestionUnderstandingResult:
    q = question.lower().strip()
    is_confused = bool(CONFUSION_PATTERNS.search(question))
    difficulty = "foundation" if class_level == 6 else ("core" if class_level == 7 else "challenge")
    if is_confused:
        difficulty = "foundation"

    # 1. Check exact predefined lessons (preserves existing curriculum journeys seamlessly)
    predef = match_exact_predefined_topic(question)
    if predef:
        vis_map: dict[str, VisualType] = {
            "photosynthesis": "animated_diagram",
            "water_cycle": "2d_simulation",
            "electric_circuit": "2d_simulation",
            "solar_system_3d": "3d_scene",
            "grammar_sentence": "animated_diagram",
            "fraction_visualizer": "math_visualization",
        }
        return QuestionUnderstandingResult(
            subject=predef.subject,
            topic=predef.title,
            subtopic=predef.slug.replace("-", " ").title(),
            class_level=class_level,
            difficulty_level=difficulty,
            language=language,
            teaching_objective=f"Understand the core principles of {predef.title} visually.",
            required_visualization_type=vis_map.get(predef.visual_component, "animated_diagram"),
            is_confusion_signal=is_confused,
            is_predefined_topic=True,
        )

    # 2. Classify open-ended STEM & Humanities questions
    if any(k in q for k in ("difference between", "compare", "versus", " vs ", "mass and weight", "arteries and veins")):
        subject = "Physics" if any(k in q for k in ("mass", "weight", "force", "speed", "velocity")) else (subject_hint or "Science")
        clean_title = _extract_clean_title(question)
        return QuestionUnderstandingResult(
            subject=subject,
            topic=clean_title,
            subtopic="Comparative Concept Analysis",
            class_level=class_level,
            difficulty_level=difficulty,
            language=language,
            teaching_objective=f"Compare and contrast both concepts clearly with units and examples for Class {class_level}.",
            required_visualization_type="comparative_demonstration",
            is_confusion_signal=is_confused,
            is_predefined_topic=False,
        )

    if any(k in q for k in ("graph", "plot", "coordinate", "y =", "linear function", "distance-time", "distance time", "bar chart")):
        return QuestionUnderstandingResult(
            subject="Mathematics",
            topic=_extract_clean_title(question),
            subtopic="Coordinate Graphs & Relationships",
            class_level=class_level,
            difficulty_level=difficulty,
            language=language,
            teaching_objective="Plot points step-by-step on labeled axes and interpret how values change.",
            required_visualization_type="interactive_graph",
            is_confusion_signal=is_confused,
            is_predefined_topic=False,
        )

    if FRACTION_PATTERN.search(q) or EQUATION_PATTERN.search(q) or any(
        k in q for k in (
            "algebra", "equation", "solve", "triangle", "angle", "geometry", "circle", "perimeter", "area", "pythagoras",
            "samikaran", "tribhuj", "kon", "समीकरण", "त्रिभुज", "कोण", "समतुल्य", "तुल्य", "भिन्न", "bhinn", "tulya", "samtulya"
        )
    ):
        subtopic = (
            "Equivalent Fractions"
            if any(k in q for k in ("equivalent", "tulya", "samtulya", "समतुल्य", "तुल्य"))
            else (
                "Fractions & Ratios"
                if FRACTION_PATTERN.search(q) or any(k in q for k in ("bhinn", "भिन्न"))
                else (
                    "Linear Equations & Algebra"
                    if ("algebra" in q or "equation" in q or "solve" in q or "samikaran" in q or "समीकरण" in q or EQUATION_PATTERN.search(q))
                    else "Geometry & Mensuration"
                )
            )
        )
        return QuestionUnderstandingResult(
            subject="Mathematics",
            topic=_extract_clean_title(question),
            subtopic=subtopic,
            class_level=class_level,
            difficulty_level=difficulty,
            language=language,
            teaching_objective=f"Demonstrate mathematical reasoning step-by-step for {subtopic}.",
            required_visualization_type="math_visualization",
            is_confusion_signal=is_confused,
            is_predefined_topic=False,
        )

    if any(
        k in q
        for k in (
            "moon", "phases of moon", "lunar", "crescent", "full moon", "orbit", "eclipse", "day and night", "seasons",
            "chand", "chaand", "chandrama", "amavasya", "purnima", "चाँद", "चांद", "चंद्रमा", "अमावस्या", "पूर्णिमा",
        )
    ):
        return QuestionUnderstandingResult(
            subject="Physics & Astronomy",
            topic=_extract_clean_title(question),
            subtopic="Celestial Motion & Illumination",
            class_level=class_level,
            difficulty_level=difficulty,
            language=language,
            teaching_objective="Visualize orbital geometry in 3D to see why observed light patterns change.",
            required_visualization_type="3d_scene",
            is_confusion_signal=is_confused,
            is_predefined_topic=False,
        )

    if any(
        k in q
        for k in (
            "heart", "blood", "circulat", "lung", "oxygen", "digest", "respirat", "cell", "neuron", "plant", "microorganism",
            "hriday", "dil", "rakt", "khoon", "phephde", "pach", "हृदय", "दिल", "रक्त", "खून", "फेफड़े", "पाचन",
        )
    ):
        return QuestionUnderstandingResult(
            subject="Biology",
            topic=_extract_clean_title(question),
            subtopic="Human & Living Systems",
            class_level=class_level,
            difficulty_level=difficulty,
            language=language,
            teaching_objective="Trace living biological flow and organ roles step-by-step.",
            required_visualization_type="animated_diagram",
            is_confusion_signal=is_confused,
            is_predefined_topic=False,
        )

    if any(
        k in q
        for k in (
            "electricity reach", "reach our homes", "power plant", "transformer", "substation", "power grid",
            "hydroelectric", "transmission", "bijli ghar", "ghar tak", "बिजली घर", "बिजली हमारे घर", "ट्रांसफ़ॉर्मर", "ट्रांसफार्मर", "पावर प्लांट",
        )
    ):
        return QuestionUnderstandingResult(
            subject="Physics",
            topic=_extract_clean_title(question),
            subtopic="Power Generation & Grid Transmission",
            class_level=class_level,
            difficulty_level=difficulty,
            language=language,
            teaching_objective="Follow electrical energy flow from generator and transformers down to home outlets.",
            required_visualization_type="2d_simulation",
            is_confusion_signal=is_confused,
            is_predefined_topic=False,
        )

    if any(
        k in q
        for k in (
            "gravity", "fall towards", "fall toward", "gravitational", "rainbow", "refraction", "prism", "dispersion",
            "lever", "pulley", "magnet", "force", "friction", "light", "sound", "gurutvakarshan", "prithvi ki",
            "indradhanush", "uttolak", "jhoola", "गुरुत्वाकर्षण", "पृथ्वी की ओर", "नीचे गिर", "इंद्रधनुष", "इन्द्रधनुष", "उत्तोलक", "आलंब",
        )
    ):
        return QuestionUnderstandingResult(
            subject="Physics",
            topic=_extract_clean_title(question),
            subtopic="Mechanics, Optics & Forces",
            class_level=class_level,
            difficulty_level=difficulty,
            language=language,
            teaching_objective="Demonstrate physical forces or waves with clear vectors, laws, and cause-and-effect.",
            required_visualization_type="2d_simulation",
            is_confusion_signal=is_confused,
            is_predefined_topic=False,
        )

    if any(k in q for k in ("acid", "base", "reaction", "atom", "molecule", "rusting", "chemical", "combustion", "states of matter")):
        return QuestionUnderstandingResult(
            subject="Chemistry",
            topic=_extract_clean_title(question),
            subtopic="Matter & Chemical Change",
            class_level=class_level,
            difficulty_level=difficulty,
            language=language,
            teaching_objective="Illustrate reactants, molecular interaction, and observable products clearly.",
            required_visualization_type="animated_diagram",
            is_confusion_signal=is_confused,
            is_predefined_topic=False,
        )

    if any(k in q for k in ("history", "freedom", "ashoka", "mughal", "independence", "timeline", "civilization", "harappa", "dynasty")):
        return QuestionUnderstandingResult(
            subject="History",
            topic=_extract_clean_title(question),
            subtopic="Historical Chronology & Cause-Effect",
            class_level=class_level,
            difficulty_level=difficulty,
            language=language,
            teaching_objective="Trace major historical milestones in chronological sequence.",
            required_visualization_type="timeline_map",
            is_confusion_signal=is_confused,
            is_predefined_topic=False,
        )

    if any(k in q for k in ("volcano", "earthquake", "monsoon", "river", "soil", "latitude", "climate", "layers of earth", "geography")):
        return QuestionUnderstandingResult(
            subject="Geography",
            topic=_extract_clean_title(question),
            subtopic="Earth Systems & Spatial Geography",
            class_level=class_level,
            difficulty_level=difficulty,
            language=language,
            teaching_objective="Break down natural Earth processes into clear labelled visual stages.",
            required_visualization_type="step_by_step_illustration",
            is_confusion_signal=is_confused,
            is_predefined_topic=False,
        )

    return QuestionUnderstandingResult(
        subject=subject_hint or "General Science",
        topic=_extract_clean_title(question),
        subtopic="Core Concept Discovery",
        class_level=class_level,
        difficulty_level=difficulty,
        language=language,
        teaching_objective="Explain the core mechanism clearly using visual cause-and-effect steps.",
        required_visualization_type="labelled_illustration",
        is_confusion_signal=is_confused,
        is_predefined_topic=False,
    )


def _extract_clean_title(question: str) -> str:
    cleaned = re.sub(
        r"\b(in hindi|in english|in hinglish|hindi mein|hinglish mein|please|samjhao|batao|explain|what is|define)\b",
        "",
        question,
        flags=re.IGNORECASE,
    )
    cleaned = re.sub(r"[?!.]+$", "", cleaned).strip(" :-")
    if len(cleaned) < 3:
        cleaned = question.strip()
    return cleaned[:90].strip().capitalize() if cleaned and cleaned[0].islower() else cleaned[:90]


async def understand_question(
    question: str,
    settings: Settings,
    learner_ctx: LearnerContext,
    class_level_override: Optional[int] = None,
    subject_hint: Optional[str] = None,
    language_override: Optional[LanguageCode] = None,
) -> QuestionUnderstandingResult:
    """Understand ANY educational question: subject, topic, difficulty, language, and visual type."""
    explicit_lang = language_override or learner_ctx.preferred_language  # type: ignore[assignment]
    lang_info = detect_language(question, explicit_hint=explicit_lang)
    language: LanguageCode = lang_info.language
    class_level = class_level_override or learner_ctx.class_level or 7

    heuristic = _heuristic_classify(
        question=question,
        class_level=class_level,
        language=language,
        subject_hint=subject_hint,
    )

    # Preserve exact predefined routing when unambiguous, or enrich with LLM classification when available
    if heuristic.is_predefined_topic:
        return heuristic

    system_prompt = (
        "Analyze a school student's educational question and classify it accurately. "
        "Return strictly JSON with keys: "
        '"subject" (Biology|Physics|Chemistry|Mathematics|Geography|History|Social Science|English|General Science), '
        '"topic" (concise title), "subtopic" (string), '
        '"difficulty_level" ("foundation"|"core"|"challenge"), '
        '"teaching_objective" (one concise sentence), '
        '"required_visualization_type" ("animated_diagram"|"step_by_step_illustration"|"2d_simulation"|"3d_scene"|"math_visualization"|"interactive_graph"|"timeline_map"|"comparative_demonstration"|"labelled_illustration"), '
        '"is_confusion_signal" (boolean).'
    )
    user_prompt = (
        f"Student class: {class_level}\n"
        f"Language mode: {language}\n"
        f"Previous topic in session: {learner_ctx.last_topic_title or 'None'}\n"
        f"Question: {question}"
    )

    llm_cls, _ = await generate_structured_json(
        settings=settings,
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        temperature=0.1,
        max_retries=0,
    )

    if isinstance(llm_cls, dict):
        vis_type = str(llm_cls.get("required_visualization_type", heuristic.required_visualization_type))
        if vis_type not in VALID_VIS_TYPES:
            vis_type = heuristic.required_visualization_type
        diff = str(llm_cls.get("difficulty_level", heuristic.difficulty_level))
        if diff not in ("foundation", "core", "challenge"):
            diff = heuristic.difficulty_level
        return QuestionUnderstandingResult(
            subject=str(llm_cls.get("subject") or heuristic.subject)[:64],
            topic=str(llm_cls.get("topic") or heuristic.topic)[:120],
            subtopic=str(llm_cls.get("subtopic") or heuristic.subtopic)[:120],
            class_level=class_level,
            difficulty_level=diff,  # type: ignore[arg-type]
            language=language,
            teaching_objective=str(llm_cls.get("teaching_objective") or heuristic.teaching_objective)[:220],
            required_visualization_type=vis_type,  # type: ignore[arg-type]
            is_confusion_signal=bool(llm_cls.get("is_confusion_signal", heuristic.is_confusion_signal)),
            is_predefined_topic=False,
        )

    return heuristic
