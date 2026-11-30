from __future__ import annotations

import html
import math
from typing import Dict

from app.schemas.video import EnvironmentType, SceneObjectSpec


def _esc(val: object) -> str:
    return html.escape(str(val or ""), quote=True)


def render_environment_backdrop(env: EnvironmentType, sid: str) -> str:
    """Render an atmospheric, topic-appropriate visual environment (no plain PowerPoint slides)."""
    gradients: Dict[str, str] = {
        "space": "radial-gradient(circle at 30% 25%, #1E1B4B 0%, #090D1F 55%, #020617 100%)",
        "sky": "linear-gradient(180deg, #0284C7 0%, #38BDF8 55%, #BAE6FD 100%)",
        "launchpad": "linear-gradient(180deg, #0F172A 0%, #1E293B 60%, #334155 88%, #1E293B 100%)",
        "atmosphere": "linear-gradient(180deg, #020617 0%, #1E3A8A 40%, #38BDF8 85%, #7DD3FC 100%)",
        "forest_sunlight": "linear-gradient(180deg, #0EA5E9 0%, #7DD3FC 48%, #15803D 52%, #14532D 100%)",
        "leaf_cellular": "radial-gradient(circle at 50% 50%, #065F46 0%, #064E3B 55%, #022C22 100%)",
        "ocean_lake": "linear-gradient(180deg, #38BDF8 0%, #7DD3FC 44%, #0369A1 48%, #0C4A6E 100%)",
        "lab": "radial-gradient(circle at 50% 35%, #1E293B 0%, #0F172A 70%, #020617 100%)",
        "bio_body": "radial-gradient(circle at 50% 45%, #3B0764 0%, #1E1B4B 55%, #090D1F 100%)",
        "circuit_board": "radial-gradient(circle at 50% 50%, #064E3B 0%, #022C22 60%, #020617 100%)",
        "math_grid": "radial-gradient(circle at 50% 40%, #1E1B4B 0%, #0F172A 70%, #020617 100%)",
        "studio_dark": "radial-gradient(circle at 30% 25%, #1E1B4B 0%, #070B1E 70%)",
    }
    bg = gradients.get(env, gradients["studio_dark"])
    extras = ""
    if env in ("space", "launchpad", "atmosphere"):
        # Deterministic starfield (no Math.random!)
        stars = "".join(
            f'<circle cx="{(i * 137) % 1720 + 60}" cy="{(i * 89) % 420 + 30}" r="{1.4 + (i % 3) * 0.8}" fill="#F8FAFC" opacity="{0.45 + (i % 4) * 0.14}"/>'
            for i in range(42)
        )
        extras = f'<svg class="env-overlay" viewBox="0 0 1800 900" xmlns="http://www.w3.org/2000/svg">{stars}</svg>'
    elif env == "math_grid":
        grid_lines = "".join(
            f'<line x1="{x}" y1="0" x2="{x}" y2="900" stroke="rgba(148,163,184,0.12)" stroke-width="1"/>'
            for x in range(0, 1801, 60)
        ) + "".join(
            f'<line x1="0" y1="{y}" x2="1800" y2="{y}" stroke="rgba(148,163,184,0.12)" stroke-width="1"/>'
            for y in range(0, 901, 60)
        )
        extras = f'<svg class="env-overlay" viewBox="0 0 1800 900" xmlns="http://www.w3.org/2000/svg">{grid_lines}</svg>'
    elif env == "circuit_board":
        traces = '<path d="M80,180 H500 L560,240 H1200 M200,720 H760 L820,660 H1640" fill="none" stroke="rgba(52,211,153,0.15)" stroke-width="3"/>'
        extras = f'<svg class="env-overlay" viewBox="0 0 1800 900" xmlns="http://www.w3.org/2000/svg">{traces}</svg>'

    return f'<div class="env-backdrop env-{_esc(env)}" id="env-{sid}" style="background:{bg};">{extras}</div>'


def _svg_for_primitive(obj: SceneObjectSpec, sid: str) -> str:
    p = obj.primitive
    c1 = _esc(obj.color or "#38BDF8")
    c2 = _esc(obj.secondary_color or "#F43F5E")
    uid = f"{sid}_{_esc(obj.id)}"

    if p == "rocket":
        return f"""
        <svg width="200" height="320" viewBox="0 0 200 320" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <linearGradient id="{uid}-body" x1="0%" y1="0%" x2="100%" y2="0%">
              <stop offset="0%" stop-color="#E2E8F0"/>
              <stop offset="50%" stop-color="#FFFFFF"/>
              <stop offset="100%" stop-color="#94A3B8"/>
            </linearGradient>
          </defs>
          <!-- Left & Right Fins -->
          <path d="M62,210 L26,272 L65,256 Z" fill="{c2}"/>
          <path d="M138,210 L174,272 L135,256 Z" fill="{c2}"/>
          <!-- Main Fuselage -->
          <path d="M100,14 C128,55 138,110 138,248 L62,248 C62,110 72,55 100,14 Z" fill="url(#{uid}-body)" stroke="#475569" stroke-width="3"/>
          <!-- Nose Cone Accent -->
          <path d="M100,14 C116,38 126,64 130,86 L70,86 C74,64 84,38 100,14 Z" fill="{c2}"/>
          <!-- Fuel & Oxidizer Cutaway Tanks -->
          <rect x="78" y="102" width="44" height="52" rx="10" fill="{c1}" opacity="0.9" stroke="#0F172A" stroke-width="2"/>
          <text x="100" y="133" text-anchor="middle" fill="#0F172A" font-size="13" font-weight="800">FUEL</text>
          <rect x="78" y="162" width="44" height="44" rx="10" fill="#FBBF24" opacity="0.92" stroke="#0F172A" stroke-width="2"/>
          <text x="100" y="189" text-anchor="middle" fill="#0F172A" font-size="11" font-weight="800">O₂</text>
          <!-- Combustion Chamber & Nozzle -->
          <rect x="82" y="214" width="36" height="28" rx="6" fill="#334155"/>
          <path d="M84,248 L70,286 L130,286 L116,248 Z" fill="#475569" stroke="#1E293B" stroke-width="2.5"/>
          <!-- Viewport -->
          <circle cx="100" cy="60" r="11" fill="#38BDF8" stroke="#0F172A" stroke-width="3"/>
        </svg>"""

    if p == "exhaust_flame":
        return f"""
        <svg width="140" height="190" viewBox="0 0 140 190" xmlns="http://www.w3.org/2000/svg">
          <path d="M70,182 C32,125 22,55 46,12 L94,12 C118,55 108,125 70,182 Z" fill="#F97316" opacity="0.9"/>
          <path d="M70,148 C46,105 42,52 56,14 L84,14 C98,52 94,105 70,148 Z" fill="#FACC15"/>
          <path d="M70,104 C58,76 56,42 63,14 L77,14 C84,42 82,76 70,104 Z" fill="#FEF9C3"/>
        </svg>"""

    if p == "launchpad":
        return """
        <svg width="320" height="280" viewBox="0 0 320 280" xmlns="http://www.w3.org/2000/svg">
          <rect x="20" y="236" width="280" height="30" rx="6" fill="#475569" stroke="#94A3B8" stroke-width="2"/>
          <rect x="44" y="34" width="28" height="202" fill="#334155" stroke="#64748B" stroke-width="2"/>
          <path d="M44,60 L72,95 M72,60 L44,95 M44,110 L72,145 M72,110 L44,145 M44,160 L72,195 M72,160 L44,195" stroke="#94A3B8" stroke-width="2.5"/>
          <rect x="72" y="88" width="58" height="10" rx="3" fill="#94A3B8"/>
          <rect x="72" y="156" width="58" height="10" rx="3" fill="#94A3B8"/>
        </svg>"""

    if p == "planet_earth":
        return f"""
        <svg width="240" height="240" viewBox="0 0 240 240" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <radialGradient id="{uid}-earth" cx="35%" cy="35%" r="65%">
              <stop offset="0%" stop-color="#38BDF8"/>
              <stop offset="65%" stop-color="#0284C7"/>
              <stop offset="100%" stop-color="#0C4A6E"/>
            </radialGradient>
          </defs>
          <circle cx="120" cy="120" r="98" fill="url(#{uid}-earth)" stroke="#7DD3FC" stroke-width="3"/>
          <path d="M68,78 C95,62 125,74 118,104 C112,126 84,120 74,104 Z" fill="#22C55E" opacity="0.88"/>
          <path d="M135,102 C164,95 186,120 174,152 C158,175 130,162 128,136 Z" fill="#16A34A" opacity="0.88"/>
          <path d="M84,148 C104,142 118,162 108,182 C92,190 74,174 84,148 Z" fill="#22C55E" opacity="0.85"/>
        </svg>"""

    if p == "sun":
        rays = "".join(
            f'<line x1="{110 + 72 * math.cos(math.radians(a))}" y1="{110 + 72 * math.sin(math.radians(a))}" '
            f'x2="{110 + 98 * math.cos(math.radians(a))}" y2="{110 + 98 * math.sin(math.radians(a))}" '
            f'stroke="#FDE047" stroke-width="5" stroke-linecap="round"/>'
            for a in range(0, 360, 30)
        )
        return f"""
        <svg width="220" height="220" viewBox="0 0 220 220" xmlns="http://www.w3.org/2000/svg">
          {rays}
          <circle cx="110" cy="110" r="60" fill="#FACC15" stroke="#FEF08A" stroke-width="5"/>
          <circle cx="110" cy="110" r="46" fill="#FDE047"/>
        </svg>"""

    if p == "moon":
        return """
        <svg width="160" height="160" viewBox="0 0 160 160" xmlns="http://www.w3.org/2000/svg">
          <circle cx="80" cy="80" r="64" fill="#E2E8F0" stroke="#94A3B8" stroke-width="3"/>
          <circle cx="58" cy="60" r="13" fill="#CBD5E1"/>
          <circle cx="102" cy="96" r="16" fill="#CBD5E1"/>
          <circle cx="96" cy="52" r="8" fill="#CBD5E1"/>
        </svg>"""

    if p == "water_droplet":
        return """
        <svg width="210" height="260" viewBox="0 0 210 260" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <radialGradient id="dropGrad" cx="35%" cy="35%" r="65%">
              <stop offset="0%" stop-color="#E0F2FE" stop-opacity="0.95"/>
              <stop offset="55%" stop-color="#38BDF8" stop-opacity="0.72"/>
              <stop offset="100%" stop-color="#0284C7" stop-opacity="0.88"/>
            </radialGradient>
          </defs>
          <path d="M105,16 C105,16 184,116 184,168 C184,212 149,246 105,246 C61,246 26,212 26,168 C26,116 105,16 105,16 Z"
                fill="url(#dropGrad)" stroke="#BAE6FD" stroke-width="4"/>
          <ellipse cx="76" cy="148" rx="14" ry="28" transform="rotate(-20 76 148)" fill="#FFFFFF" opacity="0.55"/>
        </svg>"""

    if p == "prism_glass":
        return """
        <svg width="240" height="220" viewBox="0 0 240 220" xmlns="http://www.w3.org/2000/svg">
          <polygon points="120,20 220,196 20,196" fill="rgba(186,230,253,0.28)" stroke="#BAE6FD" stroke-width="4"/>
          <line x1="120" y1="20" x2="145" y2="196" stroke="rgba(255,255,255,0.35)" stroke-width="2"/>
        </svg>"""

    if p == "light_ray":
        is_spectrum = bool(obj.props.get("spectrum"))
        if is_spectrum:
            colors = ["#EF4444", "#F97316", "#FACC15", "#22C55E", "#3B82F6", "#6366F1", "#A855F7"]
            beams = "".join(
                f'<line x1="10" y1="80" x2="290" y2="{24 + i * 20}" stroke="{col}" stroke-width="8" stroke-linecap="round"/>'
                for i, col in enumerate(colors)
            )
            return f'<svg width="300" height="170" viewBox="0 0 300 170" xmlns="http://www.w3.org/2000/svg">{beams}</svg>'
        return f"""
        <svg width="260" height="44" viewBox="0 0 260 44" xmlns="http://www.w3.org/2000/svg">
          <line x1="8" y1="22" x2="242" y2="22" stroke="{c1}" stroke-width="8" stroke-linecap="round"/>
          <polygon points="236,10 256,22 236,34" fill="{c1}"/>
        </svg>"""

    if p == "rainbow_arc":
        colors = ["#EF4444", "#F97316", "#FACC15", "#22C55E", "#3B82F6", "#6366F1", "#A855F7"]
        arcs = "".join(
            f'<path d="M{20 + i*10},220 A{200 - i*10},{200 - i*10} 0 0,1 {420 - i*10},220" '
            f'fill="none" stroke="{col}" stroke-width="10" stroke-linecap="round" opacity="0.92"/>'
            for i, col in enumerate(colors)
        )
        return f'<svg width="440" height="230" viewBox="0 0 440 230" xmlns="http://www.w3.org/2000/svg">{arcs}</svg>'

    if p == "plant_whole":
        return """
        <svg width="240" height="300" viewBox="0 0 240 300" xmlns="http://www.w3.org/2000/svg">
          <!-- Soil -->
          <rect x="20" y="218" width="200" height="62" rx="14" fill="#78350F" stroke="#92400E" stroke-width="3"/>
          <!-- Roots -->
          <path d="M120,218 C115,242 92,256 76,268 M120,218 C122,248 142,258 162,270 M120,218 L120,274"
                fill="none" stroke="#FDE68A" stroke-width="4" stroke-linecap="round"/>
          <!-- Stem -->
          <path d="M120,218 C118,165 122,120 120,76" fill="none" stroke="#22C55E" stroke-width="10" stroke-linecap="round"/>
          <!-- Leaves -->
          <path d="M120,152 C74,142 52,112 72,96 C96,86 116,120 120,152 Z" fill="#16A34A" stroke="#86EFAC" stroke-width="2.5"/>
          <path d="M120,132 C168,122 192,92 170,76 C146,66 124,100 120,132 Z" fill="#22C55E" stroke="#86EFAC" stroke-width="2.5"/>
          <!-- Flower Crown -->
          <circle cx="120" cy="64" r="22" fill="#FACC15" stroke="#FEF08A" stroke-width="4"/>
        </svg>"""

    if p == "leaf_cross_section":
        return """
        <svg width="420" height="250" viewBox="0 0 420 250" xmlns="http://www.w3.org/2000/svg">
          <rect x="16" y="20" width="388" height="210" rx="28" fill="#065F46" stroke="#34D399" stroke-width="4"/>
          <rect x="24" y="28" width="372" height="28" rx="10" fill="#10B981" opacity="0.65"/>
          <!-- Chloroplasts inside Palisade cells -->
          <ellipse cx="90" cy="112" rx="34" ry="20" fill="#22C55E" stroke="#BBF7D0" stroke-width="2.5"/>
          <ellipse cx="176" cy="112" rx="34" ry="20" fill="#22C55E" stroke="#BBF7D0" stroke-width="2.5"/>
          <ellipse cx="262" cy="112" rx="34" ry="20" fill="#22C55E" stroke="#BBF7D0" stroke-width="2.5"/>
          <ellipse cx="344" cy="112" rx="34" ry="20" fill="#22C55E" stroke="#BBF7D0" stroke-width="2.5"/>
          <!-- Stomata Opening at bottom -->
          <ellipse cx="210" cy="216" rx="34" ry="12" fill="#022C22" stroke="#FDE047" stroke-width="3"/>
          <text x="210" y="220" text-anchor="middle" fill="#FEF08A" font-size="12" font-weight="700">STOMATA</text>
        </svg>"""

    if p in ("chloroplast", "stomata_pore", "root_system"):
        return f"""
        <svg width="160" height="110" viewBox="0 0 160 110" xmlns="http://www.w3.org/2000/svg">
          <ellipse cx="80" cy="55" rx="68" ry="40" fill="#16A34A" stroke="#86EFAC" stroke-width="4"/>
          <rect x="38" y="38" width="22" height="34" rx="4" fill="#14532D"/>
          <rect x="69" y="34" width="22" height="42" rx="4" fill="#14532D"/>
          <rect x="100" y="38" width="22" height="34" rx="4" fill="#14532D"/>
        </svg>"""

    if p == "human_heart":
        return """
        <svg width="360" height="360" viewBox="0 0 460 460" xmlns="http://www.w3.org/2000/svg">
          <path d="M230,412 C80,350 25,235 50,140 C70,75 145,60 230,115 C315,60 390,75 410,140 C435,235 380,350 230,412 Z"
                fill="#1E1B4B" stroke="#818CF8" stroke-width="5"/>
          <!-- Right Atrium & Ventricle (Blue = O2-poor) -->
          <rect x="75" y="135" width="135" height="92" rx="22" fill="#0C4A6E" stroke="#38BDF8" stroke-width="4"/>
          <text x="142" y="185" text-anchor="middle" fill="#E0F2FE" font-size="17" font-weight="700">Right Atrium</text>
          <path d="M78,242 L210,242 L210,368 C130,348 86,298 78,242 Z" fill="#075985" stroke="#38BDF8" stroke-width="4"/>
          <text x="148" y="298" text-anchor="middle" fill="#E0F2FE" font-size="16" font-weight="700">R. Ventricle</text>
          <!-- Left Atrium & Ventricle (Red = O2-rich) -->
          <rect x="250" y="135" width="135" height="92" rx="22" fill="#881337" stroke="#FB7185" stroke-width="4"/>
          <text x="318" y="185" text-anchor="middle" fill="#FFE4E6" font-size="17" font-weight="700">Left Atrium</text>
          <path d="M250,242 L382,242 C374,298 330,348 250,368 Z" fill="#9F1239" stroke="#FB7185" stroke-width="5"/>
          <text x="312" y="298" text-anchor="middle" fill="#FFE4E6" font-size="16" font-weight="700">L. Ventricle</text>
          <!-- Septum & Valves -->
          <rect x="218" y="132" width="24" height="240" rx="10" fill="#581C87" stroke="#C084FC" stroke-width="3"/>
          <line x1="100" y1="234" x2="190" y2="234" stroke="#FACC15" stroke-width="6" stroke-linecap="round"/>
          <line x1="270" y1="234" x2="360" y2="234" stroke="#FACC15" stroke-width="6" stroke-linecap="round"/>
        </svg>"""

    if p == "lungs":
        return """
        <svg width="220" height="170" viewBox="0 0 220 170" xmlns="http://www.w3.org/2000/svg">
          <rect x="102" y="8" width="16" height="54" rx="6" fill="#94A3B8"/>
          <path d="M102,48 C58,48 22,82 22,124 C22,150 48,158 84,150 C96,147 102,135 102,118 Z" fill="#065F46" stroke="#34D399" stroke-width="4"/>
          <path d="M118,48 C162,48 198,82 198,124 C198,150 172,158 136,150 C124,147 118,135 118,118 Z" fill="#065F46" stroke="#34D399" stroke-width="4"/>
        </svg>"""

    if p == "body_organs":
        return """
        <svg width="240" height="110" viewBox="0 0 240 110" xmlns="http://www.w3.org/2000/svg">
          <rect x="12" y="14" width="216" height="82" rx="22" fill="#422006" stroke="#FACC15" stroke-width="4"/>
          <text x="120" y="52" text-anchor="middle" fill="#FEF9C3" font-size="18" font-weight="800">BODY CELLS</text>
          <text x="120" y="76" text-anchor="middle" fill="#FDE047" font-size="13" font-weight="600">Uses O₂ • Releases CO₂</text>
        </svg>"""

    if p == "water_body":
        return """
        <svg width="520" height="140" viewBox="0 0 520 140" xmlns="http://www.w3.org/2000/svg">
          <path d="M0,36 Q65,12 130,36 T260,36 T390,36 T520,36 L520,140 L0,140 Z" fill="#0284C7" opacity="0.9"/>
          <path d="M0,56 Q65,36 130,56 T260,56 T390,56 T520,56 L520,140 L0,140 Z" fill="#0369A1" opacity="0.88"/>
        </svg>"""

    if p == "cloud":
        return f"""
        <svg width="260" height="140" viewBox="0 0 260 140" xmlns="http://www.w3.org/2000/svg">
          <path d="M56,112 C32,112 16,94 16,74 C16,54 34,38 56,40 C66,18 92,8 118,14 C140,4 174,12 186,36 C214,34 240,54 240,78 C240,98 222,112 198,112 Z"
                fill="{c1}" stroke="#E2E8F0" stroke-width="3"/>
        </svg>"""

    if p == "rain_drops":
        drops = "".join(
            f'<path d="M{30 + i*34},14 C{30 + i*34},14 {42 + i*34},34 {42 + i*34},42 A12,12 0 1,1 {18 + i*34},42 C{18 + i*34},34 {30 + i*34},14 {30 + i*34},14 Z" fill="#38BDF8"/>'
            for i in range(5)
        )
        return f'<svg width="210" height="72" viewBox="0 0 210 72" xmlns="http://www.w3.org/2000/svg">{drops}</svg>'

    if p == "power_plant":
        return """
        <svg width="220" height="190" viewBox="0 0 220 190" xmlns="http://www.w3.org/2000/svg">
          <rect x="24" y="92" width="110" height="82" rx="8" fill="#334155" stroke="#94A3B8" stroke-width="3"/>
          <path d="M142,174 L154,54 L196,54 L208,174 Z" fill="#475569" stroke="#CBD5E1" stroke-width="3"/>
          <circle cx="79" cy="134" r="24" fill="#FACC15" stroke="#FEF08A" stroke-width="3"/>
          <polygon points="82,118 68,136 80,136 74,152 92,132 80,132" fill="#0F172A"/>
        </svg>"""

    if p == "power_pylon":
        return """
        <svg width="140" height="200" viewBox="0 0 140 200" xmlns="http://www.w3.org/2000/svg">
          <path d="M70,16 L36,184 M70,16 L104,184 M22,64 H118 M18,112 H122 M44,142 L96,112 M96,142 L44,112"
                fill="none" stroke="#CBD5E1" stroke-width="4" stroke-linecap="round"/>
        </svg>"""

    if p == "transformer":
        return """
        <svg width="130" height="130" viewBox="0 0 130 130" xmlns="http://www.w3.org/2000/svg">
          <rect x="20" y="26" width="90" height="84" rx="12" fill="#1E293B" stroke="#38BDF8" stroke-width="4"/>
          <circle cx="48" cy="68" r="16" fill="none" stroke="#FACC15" stroke-width="4"/>
          <circle cx="82" cy="68" r="16" fill="none" stroke="#FACC15" stroke-width="4"/>
        </svg>"""

    if p == "house":
        return """
        <svg width="190" height="170" viewBox="0 0 190 170" xmlns="http://www.w3.org/2000/svg">
          <polygon points="95,18 172,78 18,78" fill="#EF4444" stroke="#FCA5A5" stroke-width="3"/>
          <rect x="34" y="78" width="122" height="78" rx="6" fill="#F8FAFC" stroke="#94A3B8" stroke-width="3"/>
          <rect x="52" y="96" width="32" height="30" rx="4" fill="#FACC15"/>
          <rect x="108" y="96" width="32" height="30" rx="4" fill="#FACC15"/>
        </svg>"""

    if p == "battery":
        return """
        <svg width="150" height="100" viewBox="0 0 150 100" xmlns="http://www.w3.org/2000/svg">
          <rect x="14" y="20" width="114" height="60" rx="10" fill="#1E293B" stroke="#38BDF8" stroke-width="4"/>
          <rect x="128" y="36" width="12" height="28" rx="4" fill="#94A3B8"/>
          <text x="42" y="58" fill="#34D399" font-size="24" font-weight="800">+</text>
          <text x="98" y="58" fill="#FB7185" font-size="24" font-weight="800">-</text>
        </svg>"""

    if p == "light_bulb":
        return """
        <svg width="130" height="160" viewBox="0 0 130 160" xmlns="http://www.w3.org/2000/svg">
          <circle cx="65" cy="58" r="42" fill="#FEF08A" stroke="#FACC15" stroke-width="4"/>
          <path d="M50,64 Q65,42 80,64" fill="none" stroke="#EA580C" stroke-width="4"/>
          <rect x="47" y="100" width="36" height="30" rx="6" fill="#64748B"/>
        </svg>"""

    if p == "lever_beam":
        return """
        <svg width="360" height="44" viewBox="0 0 360 44" xmlns="http://www.w3.org/2000/svg">
          <rect x="12" y="12" width="336" height="20" rx="8" fill="#A78BFA" stroke="#EDE9FE" stroke-width="3"/>
        </svg>"""

    if p == "fulcrum_triangle":
        return """
        <svg width="110" height="100" viewBox="0 0 110 100" xmlns="http://www.w3.org/2000/svg">
          <polygon points="55,12 98,88 12,88" fill="#F59E0B" stroke="#FDE68A" stroke-width="4"/>
        </svg>"""

    if p in ("weight_block", "falling_object"):
        return f"""
        <svg width="100" height="100" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
          <circle cx="50" cy="54" r="34" fill="{c1}" stroke="#F8FAFC" stroke-width="3.5"/>
          <path d="M50,20 C54,10 64,10 66,18" fill="none" stroke="#22C55E" stroke-width="4" stroke-linecap="round"/>
        </svg>"""

    if p == "force_arrow":
        return f"""
        <svg width="80" height="140" viewBox="0 0 80 140" xmlns="http://www.w3.org/2000/svg">
          <line x1="40" y1="12" x2="40" y2="112" stroke="{c1}" stroke-width="10" stroke-linecap="round"/>
          <polygon points="20,104 60,104 40,134" fill="{c1}"/>
        </svg>"""

    if p == "fraction_bar":
        num = int(obj.props.get("numerator", 3))
        den = max(2, min(8, int(obj.props.get("denominator", 4))))
        w = 320 // den
        blocks = "".join(
            f'<rect x="{12 + i*w}" y="16" width="{w - 4}" height="68" rx="8" '
            f'fill="{c1 if i < num else "#1E293B"}" stroke="#94A3B8" stroke-width="3"/>'
            for i in range(den)
        )
        return f'<svg width="344" height="100" viewBox="0 0 344 100" xmlns="http://www.w3.org/2000/svg">{blocks}</svg>'

    if p == "fraction_pie":
        return f"""
        <svg width="180" height="180" viewBox="0 0 180 180" xmlns="http://www.w3.org/2000/svg">
          <circle cx="90" cy="90" r="76" fill="#1E293B" stroke="#94A3B8" stroke-width="4"/>
          <path d="M90,90 L90,14 A76,76 0 1,1 14,90 Z" fill="{c1}" opacity="0.9"/>
          <line x1="90" y1="14" x2="90" y2="166" stroke="#E2E8F0" stroke-width="3"/>
          <line x1="14" y1="90" x2="166" y2="90" stroke="#E2E8F0" stroke-width="3"/>
        </svg>"""

    if p == "right_triangle":
        return """
        <svg width="260" height="220" viewBox="0 0 260 220" xmlns="http://www.w3.org/2000/svg">
          <polygon points="40,180 220,180 40,36" fill="rgba(56,189,248,0.22)" stroke="#38BDF8" stroke-width="5"/>
          <rect x="40" y="156" width="24" height="24" fill="none" stroke="#FACC15" stroke-width="3"/>
          <text x="20" y="114" fill="#F8FAFC" font-size="22" font-weight="800">a</text>
          <text x="128" y="206" fill="#F8FAFC" font-size="22" font-weight="800">b</text>
          <text x="142" y="96" fill="#FB7185" font-size="22" font-weight="800">c</text>
        </svg>"""

    if p == "square_area":
        return f"""
        <svg width="130" height="130" viewBox="0 0 130 130" xmlns="http://www.w3.org/2000/svg">
          <rect x="14" y="14" width="102" height="102" rx="10" fill="{c1}" opacity="0.35" stroke="{c1}" stroke-width="4"/>
        </svg>"""

    if p in ("atom", "molecule_co2", "molecule_o2", "molecule_h2o", "molecule_glucose", "combustion_spark"):
        return f"""
        <svg width="130" height="130" viewBox="0 0 130 130" xmlns="http://www.w3.org/2000/svg">
          <ellipse cx="65" cy="65" rx="52" ry="20" transform="rotate(30 65 65)" fill="none" stroke="{c1}" stroke-width="3"/>
          <ellipse cx="65" cy="65" rx="52" ry="20" transform="rotate(-30 65 65)" fill="none" stroke="{c1}" stroke-width="3"/>
          <circle cx="65" cy="65" r="18" fill="{c2}"/>
        </svg>"""

    # Fallback clean orb for wave_sine, wire_path, gravity_field, etc.
    return f"""
    <svg width="140" height="140" viewBox="0 0 140 140" xmlns="http://www.w3.org/2000/svg">
      <circle cx="70" cy="70" r="52" fill="{c1}" opacity="0.28" stroke="{c1}" stroke-width="4"/>
      <circle cx="70" cy="70" r="24" fill="{c2}" opacity="0.85"/>
    </svg>"""


def render_scene_object(obj: SceneObjectSpec, sid: str) -> str:
    """Wrap any reusable primitive into a GSAP-animatable scene object node."""
    svg = _svg_for_primitive(obj, sid)
    label_html = (
        f'<div class="obj-label">{_esc(obj.label)}</div>'
        if obj.label and obj.label.strip()
        else ""
    )
    return f"""
    <div
      id="obj-{_esc(sid)}-{_esc(obj.id)}"
      class="scene-obj {sid}-obj"
      data-base-scale="{obj.scale}"
      data-base-rot="{obj.rotation}"
      style="left:{obj.x}%; top:{obj.y}%; opacity:{obj.opacity}; transform:translate(-50%,-50%) scale({obj.scale}) rotate({obj.rotation}deg);"
    >
      {svg}
      {label_html}
    </div>"""
