# Audio and captions

Plan the task-appropriate soundtrack: narration or dialogue when needed, music,
ambience and synchronized sound effects balanced for clear speech. For an
intentional silent animation, state that silence is part of the brief.

Record voice at normal speed. Measure the actual audio and word or phrase
boundaries before scheduling captions and action. Use `scripts/captions.py` to
validate supplied timing data and create SRT when its input matches the helper's
schema. It does not transcribe audio or measure pronunciation.

Run a non-silent check, A/V sync check, integrated loudness and true-peak
measurement on the final MP4. A valid file decode does not prove intelligibility;
state whether human listening and continuous playback were performed.
