---
name: voice-ai-engineering
description: >-
  Implements real-time voice pipelines for Shiksha AI covering speech-to-text,
  text-to-speech, Hindi/English/Hinglish code-switching, Indian accent handling,
  noise suppression, VAD, streaming audio, and barge-in controls. Use when
  building microphone capture, audio WebSockets, STT/TTS adapters, or playback
  interruption handling.
---

# Voice AI Engineering — Shiksha AI

Standards for low-latency, resilient, voice-first audio pipelines built for
Indian students in Classes 6–8 speaking Hindi, English, and Hinglish in noisy
home or classroom environments.

## Pre-Flight Inspection

Before implementing voice features:

1. Check frontend (`package.json`) and backend (`pyproject.toml`/`requirements.txt`)
   for existing audio, WebRTC/AudioWorklet, VAD, and STT/TTS SDK dependencies.
2. Inspect WebSocket message schemas in the backend to align binary audio frame
   formats and JSON control events (`turn_start`, `audio_chunk`, `barge_in`,
   `tts_end`).
3. Confirm configured environment variable names for STT/TTS providers without
   reading or logging secret values.

## Implementation Standards

### Audio Capture, Noise Suppression & VAD
- Capture microphone input via `getUserMedia` with `echoCancellation: true`,
  `noiseSuppression: true`, and `autoGainControl: true`; process frames in an
  `AudioWorklet` (never deprecated `ScriptProcessorNode`).
- Normalize outgoing capture to a consistent low-bandwidth PCM/Opus format
  (e.g., 16 kHz mono PCM16 or Opus frames) suited for Indian 4G/broadband links.
- Run client-side **Voice Activity Detection (VAD)** with configurable speech
  threshold and hang-time (`~400ms–700ms` end-of-utterance grace) so pauses while
  a child thinks do not prematurely cut off their question.
- Provide a visible **Push-to-Talk fallback** alongside hands-free VAD for
  shared or noisy rooms.

### Hindi, English & Hinglish + Indian Accent Handling
- Configure STT with multilingual/code-switching support (`hi-IN`, `en-IN`, and
  mixed Hinglish transcription) and domain vocabulary/prompt biasing for NCERT
  terms (e.g., *photosynthesis*, *prakash sanshleshan*, *numerator*,
  *lcm*, *kon*, *samikaran*).
- Normalize numerals, units, and mathematical expressions consistently between
  spoken Hinglish and displayed transcripts.
- Configure TTS voices tuned for natural Indian English (`en-IN`) and Hindi
  (`hi-IN`) prosody at a student-friendly speaking rate (`0.9x–1.0x` default,
  with user speed toggle).

### Streaming Audio, Playback & Interruption (Barge-In)
- Stream TTS audio chunks incrementally over WebSocket or chunked HTTP into an
  `AudioContext` playback queue with jitter buffering so first-byte-to-audio
  latency stays low.
- Emit synchronization timestamps or cue markers alongside TTS audio chunks so
  `educational-animation` stays aligned with spoken sentences.
- Implement **instant barge-in**: when VAD detects student speech (or the
  student taps Stop/Mic) while AI audio is playing:
  1. Immediately halt and flush the client `AudioContext` playback queue.
  2. Send a `barge_in` / `cancel_turn` control event over the WebSocket.
  3. Abort upstream TTS synthesis and LLM token streaming on the backend to
     prevent wasted tokens and stale audio playback.

### Privacy & Security for Student Audio
- Request microphone permission explicitly with clear UI state; show an
  unmistakable live recording indicator whenever the mic is active.
- Stream ephemeral audio in memory; do **not** persist raw child voice
  recordings to disk or third-party analytics unless explicitly required and
  authorized with parental consent controls.
- Authenticate WebSocket audio sessions before accepting frames and enforce
  per-frame size, sample-rate, and turn-duration limits to prevent DoS.

## Practical Workflow

1. **Define audio protocol**: Agree on frame encoding (binary PCM/Opus chunks +
   JSON control messages: `start`, `vad_end`, `barge_in`, `transcript_partial`,
   `transcript_final`, `tts_chunk`, `cue`).
2. **Build capture pipeline**: Implement `AudioWorklet` + VAD + noise-suppression
   constraints + mic permission/device-error recovery UI.
3. **Wire streaming STT/TTS**: Connect backend WebSocket handlers to streaming
   STT (with Hinglish/NCERT hints) and streaming TTS with cancellation tokens.
4. **Test interruption & noise**: Verify barge-in stops audio within `< 150ms`,
   background chatter handling works with push-to-talk, and Hinglish math/science
   queries transcribe accurately.

## Validation Checklist

- [ ] Microphone capture uses `AudioWorklet` with `echoCancellation`,
      `noiseSuppression`, and `autoGainControl` enabled.
- [ ] Both hands-free VAD (with child thinking pause grace) and Push-to-Talk
      mode are supported.
- [ ] STT accurately handles `en-IN`, `hi-IN`, and mixed Hinglish with NCERT
      subject vocabulary.
- [ ] TTS streams chunk-by-chunk and exposes playback controls (pause, replay,
      speed) plus synchronization cue events.
- [ ] Barge-in immediately flushes client audio buffers and cancels backend
      LLM/TTS streams cleanly with no zombie audio.
- [ ] WebSocket endpoints enforce auth, frame size caps, and no unconsented raw
      audio retention.
