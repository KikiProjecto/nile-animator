# Local voice production and Kokoro mechanism

Check the host's actual installation, model/source pin, service health, licence and retained test evidence before selecting a voice. A reference pack does not install or activate a TTS engine. Use the host's existing verified narration route rather than downloading a competing model automatically.

## Request path

Kokoro-FastAPI resolves a stock voice or weighted voice expression, normalizes and splits text, converts written forms to phonemes through a language pipeline, then feeds supported phoneme IDs and a voice/style tensor to the neural model. In the inspected Kokoro implementation, text/ALBERT encoders and a style-conditioned predictor estimate durations, pitch/noise features and waveform decoding. Speed modifies predicted durations; it is not an emotion-directing language.

Model, language-pipeline and voice-tensor caches reduce repeated setup work. They are different from caching completed takes. Async request handling and chunk slots do not imply neural batching or a speed guarantee. Keep one checked resident service on a constrained CPU host; profile before changing threads/workers or making concurrency claims.

Audio trimming and concatenation alter offsets. Model-derived token durations can supply word timing, but they are not independent transcription and do not prove pronunciation or script coverage. Some language paths cannot provide the same timing. Int16 normalization handles signal range; it does not master integrated loudness.

## Production loop

1. Audition a representative, speakable passage with a small relevant stock-voice palette or original weighted blend.
2. Save exact text, voice, speed, source/model/client versions, original audio and raw timing. Select performance through actual listening when available; otherwise state the limit.
3. Cache complete takes using those request inputs, verified runtime configuration and voice-asset identity. Verify the owned service and cached audio/metadata hashes; refuse changed or incomplete cached takes instead of silently reusing them. Revise only changed lines.
4. Measure actual audio duration. Streaming WAV headers may use sentinel lengths; preserve the response and repack verified PCM samples into a seekable container when strict decoding rejects those lengths. Check sample equality and strict full decode before completing the take. Use a decoder/probe rather than trusting header frame count. Reject nonfinite, nonmonotonic or out-of-range spoken timing.
5. Preserve raw timing. Punctuation-only events can extend beyond audio; exclude those from spoken caption inputs without discarding real words or stretching the film for a punctuation tail.
6. Convert checked word events into the project's cue format, offsetting them by the cue's actual start. Group by meaning and review normalized numbers/names. Never reuse timing after changing audio, voice, speed or text.
7. Build the scene lengths and full soundtrack around the accepted recording. Preserve the raw take; deliberately resample/mix as required, then measure final encoded loudness, true peak and A/V agreement.

Weighted stock mixing blends voice embeddings. It is not a real-person clone, new model training or a guarantee of acting range. Kokoro's experimental reference tuner is a separate optional mechanism; inspected upstream documentation describes similarity tuning rather than exact cloning. Keep it disabled unless an authorized recording, model/terms review, explicit activation and checked audition are provided. Saving a tuned pack has a separate gate.

For the current Nile host, read its `KOKORO_VOICE_WORKFLOW.md` and operations/evidence files. Other hosts must establish their own runtime readiness. Do not expose an unauthenticated local voice service to a network, accept arbitrary model files or enable upstream setup/update/publishing steps merely by loading this skill.
