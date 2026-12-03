# Kokoro voice production for Nile

Kokoro-FastAPI is installed locally in an isolated **CPU-only** environment. Source release `v0.10.0` is pinned to `f2a5270d2ccd9590bc87e2393c774814f23fe7a1`; the Kokoro 82M v1.0 base model and config are hash-checked. Read the [install manifest](tools/kokoro-runtime/manifest.json), [operations guide](tools/kokoro-runtime/README.md) and [runtime evidence](.openbot-memory/kokoro-setup-20261202/verification.json) for the exact tested setup. Existing films and their narration were not replaced.

This is a local narration option, not a guarantee of human acting, every language or exact cloning. Use the current brief and [ANIMATOR_WORKFLOW.md](ANIMATOR_WORKFLOW.md), including complete music/SFX, measured captions and final-MP4 checks.

## Mechanism: text to a checked production take

1. **Lifecycle and model.** The FastAPI lifespan loads the base model and warms a default voice. The backend loads local config/weights into `KModel`, places it on CPU and caches a `KPipeline` per language. The zero auto-unload timeout retains the model between requests; after a deliberate unload, the manager can reload it on demand. The local launcher pins CPU operation and four OpenMP/MKL threads, with one service worker.
2. **Voice resolution.** A stock voice is a shipped tensor pack, not a recording played back. The API resolves names/aliases and weighted expressions, combines voice tensors and uses digest-named temporary mix files. The backend caches up to 64 path/device voice tensors in this pinned implementation. This is separate from completed-audio caching. Independent voice packs and reference tuning have separate provenance and permissions.
3. **Text preparation.** The service normalizes text, resolves supported speaker/pause controls, splits sentences/clauses and packs chunks within token limits. English normalization expands forms such as numbers; other languages have different or absent normalization paths. The splitter's default English phonemizer means its counts are not a universal multilingual guarantee. Keep the exact submitted text and inspect names, abbreviations, numbers and punctuation in auditions. Do not put arbitrary acting directions into speech and assume they are supported controls.
4. **G2P.** The language pipeline converts graphemes (written text) to phonemes (speech sounds) and model tokens. The pinned model itself is language-blind: it consumes supported phoneme IDs plus a voice/style tensor. Language choice, normalization and pronunciation are therefore important before inference.
5. **Neural inference.** The installed `KModel` uses its text/ALBERT encoders and style-conditioned predictor to estimate token duration. `speed` changes predicted duration before alignment. It predicts pitch/noise features and decodes an audio waveform through its iSTFT-based decoder. Changing text, voice, speed, model or preprocessing can change the resulting audio and word times; old timing must not be reused with a different take.
6. **Scheduling.** Model iteration runs off the API event loop, with locked model steps and bounded chunk slots. Four chunk slots do not mean four batched neural inferences. Multiple HTTP requests or extra server workers are not a proven CPU speed optimization and can increase memory/load. Keep this host's single-worker configuration until measured evidence justifies a change.
7. **Timing and audio assembly.** English word events come from model-predicted token durations, not independent speech recognition. Selected eSpeak-language mappings exist; other language mappings may be absent. Silence trimming and concatenation adjust offsets using actual samples. The audio conversion's “normalize” operation handles PCM range/clipping; it is **not** integrated-loudness mastering.
8. **API output.** The OpenAI-compatible speech endpoint encodes audio; nonstream `/dev/captioned_speech` returns audio plus timestamps. The local client uses WAV and preserves raw timing separately from spoken-token timing. Use nonstream captioned responses for production; the inspected streamed-download accumulator has a version-specific timing risk. Temporary download URLs/files expire and are not durable production takes.
9. **Nile integration.** The narration adapter below stores immutable project takes by request hash, validates real duration/timing and emits Nile's `text/start/end` word format. Group those events into semantic captions, plan scene lengths against the actual chosen performance, then mix speech with licensed score, ambience and causal SFX. Resample for the film mix deliberately; verify the final encoded AAC, not just this raw WAV.

Source trace: `api/src/main.py`, `inference/model_manager.py`, `inference/kokoro_v1.py`, `services/tts_service.py`, `services/text_processing/text_processor.py`, `services/audio.py`, `services/streaming_audio_writer.py`, `routers/development.py` and `routers/tune.py` in the pinned checkout. The installed `kokoro/model.py` and `kokoro/pipeline.py` were also inspected for the actual inference and timestamp mechanism. The [source registry](creative-direction/sources.json) distinguishes selected source review from runtime checks; not every dependency or mathematical implementation has been audited.

## Start once, reuse during the recording session

From Nile's workspace:

```bash
python3 tools/kokoro-runtime/service.py start
python3 tools/kokoro-runtime/service.py status
```

Generate only after status reports `healthy: true`. The manually managed service listens on **127.0.0.1:8880** and has no boot autostart. Its state file records process-start identity so stop targets the owned service. CORS, websockets, debug endpoints, tuning and voice saving are disabled. Local API callers need no authentication; keep it on loopback. The web-player UI was not visually tested.

When finished recording:

```bash
python3 tools/kokoro-runtime/service.py stop
```

Stopping retains the installation and cached files on disk. Do not alter account/provider settings, expose a network port or run upstream automatic update/setup commands as a side effect of selecting this voice option.

## Audition, choose, measure and cache

The checked inventory lists **72 shipped/legacy voice packs**. Actual test coverage is American-English `af_heart`, `am_fenrir` and the custom weighted blend **`af_bella(2)+af_sky(1)`**. The blend combines voice embeddings; it does not clone a person, train a new model or automatically supply emotional acting. Use the saved [voice inventory](.openbot-memory/kokoro-setup-20261202/voices.json) or live inventory instead of guessing names. Other listed languages/voices require their own audition and timing checks.

For a direct new take:

```bash
python3 tools/kokoro-runtime/speech.py \
  --input-file path/to/line.txt --voice af_heart --captions \
  --output path/to/new-take.wav
```

For project caching and Nile-compatible timing, use the integrated adapter:

```bash
python3 scripts/kokoro_narration.py \
  --project path/to/project --input-file path/to/line.txt \
  --voice 'af_bella(2)+af_sky(1)' --start 0 --speaker narrator
```

It writes a canonical WAV, original streamed response, request metadata and a checked receipt beneath the project's `audio/kokoro/`, and prints a cue JSON object to standard output. The cache key includes exact text, voice expression, speed, pinned source/model hashes, client hash, active configuration fingerprint, voice-asset hashes and adapter format. It checks the owned healthy service; on a cache miss it also rechecks the source/model installation. Unchanged complete takes are hash-verified and reused without another TTS request; incomplete or changed takes are preserved and rejected for inspection. It never rewrites an existing film or timeline. Place the printed cue into the new project's timeline only after its wording/performance is selected. Changing the cue's start offsets its words without regenerating audio.

Audition a representative passage before the complete script. Prefer speakable writing, appropriate pacing and bounded line revisions over extreme speed/pitch processing. For subjective delivery, pronunciation and emotion, obtain an actual listening review when available; otherwise record that limit and do not certify the acting. Save accepted takes and revise only changed lines.

## Timing and quality traps found in actual tests

- Five setup WAVs passed complete decoding and non-silence checks. They are raw narration tests, **not** mastered final soundtracks. One take's sample peak exceeds Nile's final-mix true-peak target, so normal film mixing/mastering still applies.
- Raw punctuation-only events extended 54–74 ms beyond the WAV in the setup samples. The client preserves originals and removes only punctuation-only events from caption inputs. The 27 spoken events in each captioned setup take fit its audio. Do not stretch the film to cover an artificial punctuation tail or silently discard an out-of-range spoken word.
- Streaming WAV headers can carry sentinel lengths. The ordinary setup decode accepted these, but the new adapter's strict decode caught a container-length error. It preserves the original response, repacks the PCM samples without altering them into a seekable WAV and requires strict full decoding before marking the take complete. Measure actual duration with `ffprobe` or SoundFile; Python `wave` header frame count can be misleading. The adapter uses `ffprobe` and rejects invalid/out-of-bounds/nonmonotonic spoken timing.
- Normalize written-versus-spoken forms deliberately. “1944” may be expanded or tokenized differently from the script; word count alone is not semantic coverage. Review actual speech/caption meaning, not just event count.
- A 24 kHz mono source is suitable input for this checked path, not a claim of native 48 kHz recording quality. Upsampling does not restore missing information. Preserve the original take, then check the final film's sample rate, loudness, true peak and A/V agreement.

## Speed: measured facts and practical controls

On this shared Intel CPU, roughly **9.45 seconds of speech took 10.67–23.04 seconds** across the setup takes. Repeat requests did **not** demonstrate faster generation. These are observations, not a production throughput or long-script guarantee. Keeping the model resident avoids intentional repeated startup, but does not eliminate inference.

Use approved scripts, a small stable voice palette, bounded lines, one resident service and completed-take caching. Do not infer batching from async APIs, launch many workers on 16 GB RAM, bypass hash checks, truncate script coverage or reuse old timestamps merely to save time. Model/pipeline/voice caches and Nile's completed-audio cache solve different problems.

## Reference tuning and cloning boundary

This pinned release includes experimental `/dev/tune`, but **tuning is disabled**, its 403 response was verified, tuner weights were not downloaded and no human reference was supplied. Source docs describe English reference similarity tuning through `inno-kokoro`, not exact voice cloning. It derives a voice representation from reference audio and can blend learned timbre with stock/prosody controls; it is separate from ordinary stock mixing. Upload decoding, enrollment, temporary pack cleanup and optional local saving are separate stages and gates.

A future reference test needs a recording the user owns or has permission to use, review of the exact tuner/model terms and resources, explicit activation and a checked audition. Saving a pack requires its separate gate. Do not enable these flags, accept an arbitrary `.pt` file, download tuner weights or describe a result as that person's exact voice merely because this base TTS installation is available.

## Operational acceptance

### Reusable character auditions

Read [the character voice bank](voice-bank/kokoro-characters-v1/README.md) and its `profiles.json` before assigning recurring voices. The user selected Kokoro-only English stock auditions on December 2, 2026 after the Indonesian limitation was explained. These are reusable stock profiles, not human clones. The bank's casting map is provisional and does not replace the Indonesian BMC scripts or approve a performance without listening. Use its checked wrapper for explicit English requests; keep Indonesian requests blocked on this route. Keep the existing model/source/configuration checks and completed-take cache authoritative.

Use the [operations guide](tools/kokoro-runtime/README.md) to reproduce install/start/stop and the [verification script](tools/kokoro-runtime/verify_runtime.py) to recheck retained test audio and service health without generating speech. Every launch checks source revision/tracked-file integrity plus base-model/config hashes. Preserve the Apache-2.0 wrapper/model declarations and applicable dependency/asset terms in project provenance.

Installed and technically checked: local CPU service, stock speech, weighted blend, captioned output, decode/non-silence, timing bounds and start/status/stop. Separate limits: human listening, acting/pronunciation quality, other languages, long production load and reference tuning. Reading the mechanism improves routing and diagnosis; it does not establish universal mastery or erase these limits.
