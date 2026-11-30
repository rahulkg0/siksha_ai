from __future__ import annotations

import html
import shutil
from pathlib import Path
from typing import List

from app.schemas.video import ParticleStreamSpec, SceneActionSpec, VideoPlanSpec, VideoSceneSpec
from app.services.video_primitives import render_environment_backdrop, render_scene_object

PROJECT_ROOT = Path(__file__).resolve().parents[3]
LOCAL_GSAP_PATH = PROJECT_ROOT / "video-renderer" / "node_modules" / "gsap" / "dist" / "gsap.min.js"


def _esc(val: object) -> str:
    return html.escape(str(val or ""), quote=True)


def _render_particle_stream(stream: ParticleStreamSpec, sid: str, s_start: float, s_dur: float, gsap_lines: List[str]) -> str:
    """Render deterministic animated particle stream (exhaust, steam, rain, photons, electrons, blood)."""
    x1 = stream.from_x * 10.0
    y1 = stream.from_y * 6.0
    x2 = stream.to_x * 10.0
    y2 = stream.to_y * 6.0
    dx = x2 - x1
    dy = y2 - y1
    col = _esc(stream.color or "#38BDF8")
    p_cls = f"{sid}-pt-{_esc(stream.id)}"

    dots = []
    for i in range(stream.count):
        # Deterministic perpendicular spread so stream looks organic
        spread = ((i % 5) - 2) * 14
        r = 7 if stream.kind in ("exhaust", "blood_o2", "blood_poor") else 5.5
        dots.append(
            f'<circle class="{p_cls}" cx="{x1 + (spread if abs(dy) > abs(dx) else 0)}" '
            f'cy="{y1 + (spread if abs(dx) >= abs(dy) else 0)}" r="{r}" fill="{col}" opacity="0"/>'
        )

    # Animate each particle deterministically along (dx, dy) in staggered waves
    cycles = max(1, int(s_dur // 1.6))
    wave_dur = max(0.7, min(1.8, (s_dur - 0.5) / cycles))
    for c in range(cycles):
        t0 = round(s_start + 0.2 + c * wave_dur, 2)
        gsap_lines.append(
            f'      tl.fromTo(".{p_cls}", {{ x: 0, y: 0, opacity: 0.92, scale: 1 }}, '
            f'{{ x: {round(dx, 1)}, y: {round(dy, 1)}, opacity: 0, scale: 0.6, duration: {round(wave_dur, 2)}, '
            f'stagger: {{ each: {round(wave_dur / max(4, stream.count * 1.4), 3)} }}, ease: "none" }}, {t0});'
        )

    lbl_html = ""
    if stream.label:
        mx = (x1 + x2) / 2
        my = (y1 + y2) / 2 - 20
        lbl_html = f'<text x="{mx}" y="{my}" text-anchor="middle" fill="{col}" font-size="16" font-weight="700">{_esc(stream.label)}</text>'

    return f'<svg class="particle-layer" viewBox="0 0 1000 600" xmlns="http://www.w3.org/2000/svg">{"".join(dots)}{lbl_html}</svg>'


def _compile_action(act: SceneActionSpec, sid: str, s_start: float, s_dur: float, gsap_lines: List[str]) -> None:
    """Compile a validated SceneActionSpec into a deterministic GSAP transform/opacity/filter tween."""
    sel = f"#obj-{sid}-{_esc(act.target_id)}"
    t_at = round(s_start + min(act.start_offset, max(0.0, s_dur - 0.8)), 2)
    dur = round(min(act.duration, max(0.4, s_dur - (t_at - s_start) - 0.25)), 2)

    # Convert % stage deltas into pixel transforms inside the 1750x700 stage
    px_x = round(act.dx * 17.5, 1)
    px_y = round(act.dy * 7.0, 1)

    a = act.action
    if a == "rise":
        dy = px_y if px_y < 0 else -180.0
        gsap_lines.append(f'      tl.to("{sel}", {{ y: {dy}, x: {px_x}, duration: {dur}, ease: "power2.inOut" }}, {t_at});')
    elif a == "fall":
        dy = px_y if px_y > 0 else 190.0
        gsap_lines.append(f'      tl.to("{sel}", {{ y: {dy}, x: {px_x}, duration: {dur}, ease: "power2.in" }}, {t_at});')
    elif a in ("move", "flow", "follow_path", "collide", "split", "join"):
        gsap_lines.append(f'      tl.to("{sel}", {{ x: {px_x}, y: {px_y}, duration: {dur}, ease: "power2.inOut" }}, {t_at});')
    elif a in ("rotate", "orbit"):
        rot = act.to_rotation if act.to_rotation is not None else 360.0
        gsap_lines.append(f'      tl.to("{sel}", {{ rotation: "+={rot}", duration: {dur}, ease: "none" }}, {t_at});')
    elif a in ("scale", "expand"):
        sc = act.to_scale if act.to_scale is not None else 1.25
        gsap_lines.append(f'      tl.to("{sel}", {{ scale: {sc}, duration: {dur}, ease: "power2.out" }}, {t_at});')
    elif a == "contract":
        sc = act.to_scale if act.to_scale is not None else 0.85
        gsap_lines.append(f'      tl.to("{sel}", {{ scale: {sc}, duration: {dur}, ease: "power2.inOut" }}, {t_at});')
    elif a == "appear":
        gsap_lines.append(f'      tl.fromTo("{sel}", {{ opacity: 0, scale: 0.75 }}, {{ opacity: 1, scale: 1, duration: {dur}, ease: "back.out(1.4)" }}, {t_at});')
    elif a == "disappear":
        gsap_lines.append(f'      tl.to("{sel}", {{ opacity: 0, scale: 0.8, duration: {dur}, ease: "power2.in" }}, {t_at});')
    elif a in ("glow", "highlight"):
        gsap_lines.append(
            f'      tl.to("{sel}", {{ scale: 1.12, filter: "drop-shadow(0 0 24px rgba(250,204,21,0.85))", '
            f'duration: {round(dur / 2, 2)}, yoyo: true, repeat: 1, ease: "sine.inOut" }}, {t_at});'
        )


def build_hyperframes_project(plan: VideoPlanSpec, project_dir: Path) -> Path:
    """Compile a full Storyboard & Scene Graph into a HyperFrames-compliant HTML/GSAP project."""
    project_dir.mkdir(parents=True, exist_ok=True)
    js_dir = project_dir / "assets" / "js"
    js_dir.mkdir(parents=True, exist_ok=True)

    if LOCAL_GSAP_PATH.exists():
        shutil.copy2(LOCAL_GSAP_PATH, js_dir / "gsap.min.js")
        gsap_script_tag = '<script src="assets/js/gsap.min.js"></script>'
    else:
        gsap_script_tag = '<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>'

    scene_blocks: List[str] = []
    audio_tags: List[str] = []
    gsap_lines: List[str] = []

    total_dur = round(plan.total_duration_seconds, 2)
    num_scenes = len(plan.scenes)

    for sc in plan.scenes:
        sid = f"s{sc.scene_number}"
        s_start = round(sc.start_seconds, 2)
        s_dur = round(sc.duration_seconds, 2)

        env_html = render_environment_backdrop(sc.environment, sid)
        objs_html = "\n".join(render_scene_object(obj, sid) for obj in sc.objects)
        particles_html = "\n".join(
            _render_particle_stream(p, sid, s_start, s_dur, gsap_lines) for p in sc.particles
        )

        # Camera pan & zoom tween on #camera-rig-{sid}
        cam = sc.camera
        gsap_lines.append(
            f'      tl.fromTo("#camera-rig-{sid}", '
            f'{{ xPercent: {-cam.start_x}, yPercent: {-cam.start_y}, scale: {cam.start_zoom} }}, '
            f'{{ xPercent: {-cam.end_x}, yPercent: {-cam.end_y}, scale: {cam.end_zoom}, duration: {round(max(1.0, s_dur - 0.3), 2)}, ease: "sine.inOut" }}, {s_start});'
        )

        # Object entrance + action tweens
        gsap_lines.append(
            f'      tl.fromTo(".{sid}-wrap", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.4, ease: "power2.out" }}, {s_start});'
        )
        gsap_lines.append(
            f'      tl.fromTo(".{sid}-anim", {{ y: 14, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.45, stagger: 0.06, ease: "power3.out" }}, {round(s_start + 0.08, 2)});'
        )
        for act in sc.actions:
            _compile_action(act, sid, s_start, s_dur, gsap_lines)

        fade_out_at = round(max(s_start + 0.5, s_start + s_dur - 0.3), 2)
        gsap_lines.append(
            f'      tl.to(".{sid}-wrap", {{ opacity: 0, duration: 0.28, ease: "power2.in" }}, {fade_out_at});'
        )

        scene_blocks.append(
            f"""
      <section id="scene-{sc.scene_number}" class="clip scene-layer" data-start="{s_start}" data-duration="{s_dur}" data-track-index="0">
        <div class="scene-inner {sid}-wrap">
          <div class="scene-header {sid}-anim">
            <div class="scene-badge">SCENE {sc.scene_number} / {num_scenes}</div>
            <h2 class="scene-title">{_esc(sc.title)}</h2>
          </div>

          <div class="scene-stage">
            {env_html}
            <div id="camera-rig-{sid}" class="camera-rig">
              {particles_html}
              {objs_html}
            </div>
          </div>

          <div class="scene-footer">
            <div class="subtitle-box {sid}-anim">
              {_esc(sc.caption_text or sc.narration)}
            </div>
          </div>
        </div>
      </section>"""
        )

        if sc.audio_filename:
            audio_dur = round(max(0.5, s_dur - 0.15), 2)
            audio_tags.append(
                f'      <audio id="audio-scene-{sc.scene_number}" src="assets/audio/{_esc(sc.audio_filename)}" data-start="{s_start}" data-duration="{audio_dur}" data-track-index="1"></audio>'
            )

    html_doc = f"""<!doctype html>
<html lang="{_esc(plan.language)}">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <title>{_esc(plan.title)}</title>
    {gsap_script_tag}
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{
        width: 1920px;
        height: 1080px;
        overflow: hidden;
        background: #050816;
        color: #F8FAFC;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Noto Sans Devanagari", sans-serif;
      }}
      #root {{
        position: relative;
        width: 1920px;
        height: 1080px;
        background: #050816;
      }}
      .topbar {{
        position: absolute;
        top: 28px;
        left: 64px;
        right: 64px;
        height: 54px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        z-index: 20;
      }}
      .brand-pill {{
        padding: 8px 20px;
        border-radius: 999px;
        background: rgba(124, 58, 237, 0.35);
        border: 1.5px solid rgba(167, 139, 250, 0.55);
        font-size: 20px;
        font-weight: 700;
        color: #EDE9FE;
      }}
      .meta-pill {{
        padding: 8px 20px;
        border-radius: 999px;
        background: rgba(15, 23, 42, 0.72);
        border: 1px solid rgba(255, 255, 255, 0.2);
        font-size: 19px;
        font-weight: 600;
        color: #E2E8F0;
      }}
      .scene-layer {{
        position: absolute;
        inset: 0;
        width: 1920px;
        height: 1080px;
      }}
      .scene-inner {{
        width: 100%;
        height: 100%;
        padding: 96px 64px 42px 64px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        gap: 14px;
      }}
      .scene-header {{
        display: flex;
        align-items: center;
        gap: 18px;
      }}
      .scene-badge {{
        padding: 6px 14px;
        border-radius: 8px;
        background: linear-gradient(90deg, #7C3AED, #EC4899);
        font-size: 16px;
        font-weight: 800;
        letter-spacing: 0.06em;
        white-space: nowrap;
      }}
      .scene-title {{
        font-size: 40px;
        font-weight: 800;
        letter-spacing: -0.02em;
        color: #FFFFFF;
      }}
      .scene-stage {{
        flex: 1;
        position: relative;
        border-radius: 26px;
        overflow: hidden;
        border: 1.5px solid rgba(148, 163, 184, 0.25);
        background: #070B1E;
      }}
      .env-backdrop {{
        position: absolute;
        inset: 0;
        width: 100%;
        height: 100%;
      }}
      .env-overlay {{
        position: absolute;
        inset: 0;
        width: 100%;
        height: 100%;
      }}
      .camera-rig {{
        position: relative;
        width: 100%;
        height: 100%;
        transform-origin: center center;
      }}
      .particle-layer {{
        position: absolute;
        inset: 0;
        width: 100%;
        height: 100%;
        z-index: 5;
        pointer-events: none;
      }}
      .scene-obj {{
        position: absolute;
        z-index: 10;
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 6px;
      }}
      .obj-label {{
        padding: 5px 14px;
        border-radius: 999px;
        background: rgba(2, 6, 23, 0.86);
        border: 1.5px solid rgba(255, 255, 255, 0.28);
        font-size: 18px;
        font-weight: 700;
        color: #F8FAFC;
        white-space: nowrap;
      }}
      .scene-footer {{
        display: flex;
        flex-direction: column;
      }}
      .subtitle-box {{
        padding: 16px 28px;
        border-radius: 16px;
        background: rgba(2, 6, 23, 0.9);
        border: 1px solid rgba(255, 255, 255, 0.16);
        font-size: 26px;
        font-weight: 600;
        line-height: 1.35;
        color: #F8FAFC;
        text-align: center;
      }}
      #progress-track {{
        position: absolute;
        bottom: 0;
        left: 0;
        width: 1920px;
        height: 8px;
        background: rgba(255, 255, 255, 0.1);
        z-index: 30;
      }}
      #progress-fill {{
        width: 100%;
        height: 100%;
        transform-origin: left center;
        transform: scaleX(0);
        background: linear-gradient(90deg, #7C3AED, #EC4899, #38BDF8);
      }}
    </style>
  </head>
  <body>
    <div
      id="root"
      data-composition-id="main"
      data-start="0"
      data-duration="{total_dur}"
      data-width="1920"
      data-height="1080"
    >
      <div class="topbar clip" data-start="0" data-duration="{total_dur}" data-track-index="2">
        <div class="brand-pill">Shiksha AI • Visual Storytelling</div>
        <div class="meta-pill">{_esc(plan.subject)} • Class {plan.class_level} • {_esc(plan.language.upper())}</div>
      </div>

{''.join(scene_blocks)}

{''.join(audio_tags)}

      <div id="progress-track" class="clip" data-start="0" data-duration="{total_dur}" data-track-index="3">
        <div id="progress-fill"></div>
      </div>
    </div>

    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      tl.fromTo("#progress-fill", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {total_dur}, ease: "none" }}, 0);
{chr(10).join(gsap_lines)}
      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
"""
    (project_dir / "index.html").write_text(html_doc, encoding="utf-8")
    return project_dir / "index.html"
