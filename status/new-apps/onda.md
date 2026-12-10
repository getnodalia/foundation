# Onda: audio workstation

Status: P (planned). Repository `getnodalia/onda`, empty on 2026-12-10, reused. Suite: Creator.
Proposed portrait: Hermann von Helmholtz (acoustics, *On the Sensations of Tone*); alternative
Joseph Fourier. Vinilo already carries Beethoven. Accent colour: not chosen.

## Strategic case

Audio work exists in Nodalia only inside other apps: Toma edits sound for video, Orbe mixes game
audio, Pulso and Ánima play it, Vinilo plays a catalogue through a sidecar. No app records,
sequences, mixes or masters. The real-time engine, the plug-in host and the document model
(tracks, clips, buses, automation, MIDI) belong to no existing app, so this is an app.

## What already exists (read 2026-12-10)

- `toma-audio-dsp` (about 5,900 lines, dependency-free, wasm clean): BS.1770 loudness, FFT,
  biquads, resampling, oversampling, time stretch, ducking, effects, channel remix.
- `orbe-audio`: deterministic software mixer and WAV decoder, no device access.
- `toma-codecs`: includes RF64/BWF metadata tests; `toma-speech`: VAD, diarisation, Whisper.
- `cpal` used separately by Toma, Pulso, Lámina, Ágora and Ánima (0.16 and 0.18).
- Toma began from another project (`toma/NOTICE`): **check provenance of `audio-dsp` before it is
  promoted to a shared crate**; if its provenance is clean, extract it as `nodalia-audio-dsp` and
  have Toma and Onda consume it; otherwise Onda writes its own core.

## First milestone

A reliable record → edit → mix → export loop for multitrack audio; MIDI and instruments come after.

- Engine (no UI dependency, no allocation or locks on the audio thread, tested offline by rendering
  to a buffer): transport, tracks, clips, non-destructive edits and fades, buses, sends/returns,
  gain/pan/mute/solo, automation lanes, plug-in delay compensation, offline bounce.
- I/O: cpal-based device layer behind a trait (ALSA/PipeWire/JACK on Linux, Core Audio, WASAPI;
  ASIO later and only if its licence allows redistribution); WAV/BWF/RF64, FLAC, MP3 and Ogg via
  permissive decoders; export WAV and FLAC.
- Built-in processors from `audio-dsp`: EQ, compressor, limiter, gate, reverb (to be written if
  absent), loudness meter.
- UI: timeline with waveform, mixer, meters, inspector, built on NDL; nothing invented outside the
  Creator layout.
- CLI `onda`: `render`, `info`, `convert`, `loudness`, `run` (script of commands) so projects can be
  rendered and checked headlessly.

Later, each its own gate: MIDI, piano roll, sampler and synth, CLAP then LV2 hosting (VST3 only
after a licence review), plug-in sandboxing in a separate process, spectral edit, noise reduction,
surround, video-sync with Toma.

## Architecture rules that decide success

1. Audio thread isolation: a lock-free ring between UI and engine, pre-allocated buffers, a test
   that fails if the callback allocates.
2. Separate engine process or thread boundary from the first commit, so plug-in crashes cannot take
   the project down; the project autosaves and recovers.
3. Sample-accurate time as integers (the Toma `Tick` lesson), never f64 seconds for edit math.
4. Determinism: offline render of the same project twice is bit-identical.

| Crate | Job |
|---|---|
| `nodalia-audio-dsp` (shared, conditional) | processors and analysis |
| `onda-engine` | graph, transport, mixing, automation |
| `onda-io` | device layer, codecs, project file |
| `onda-cli`, `onda-app` | headless and egui |

## References

Logic Pro, Ableton Live, Pro Tools, FL Studio, Audition, REAPER, Ardour, Bitwig. Workflow and format
comparison only.

## Reuse (licences in [oss-reuse.md](../../standards/oss-reuse.md))

Permissive Rust: `cpal`, `symphonia` (MPL-2.0, unmodified is allowed), `rubato`, `hound`, `midly`.
Plug-in standards: CLAP (MIT) and LV2 (ISC) first; VST3 only after the licence of the SDK and
bindings is checked (it changed recently) and recorded; Audio Units on macOS via system APIs.
Ardour, Audacity and LMMS are GPL: never read or copy their code. JACK, ALSA and PipeWire are
reached through the platform backends, not bundled.

## Integration plan

Toma: send a sequence's audio to Onda and take the mix back (WAV/BWF, markers). Pulso: render stems.
Vinilo: none needed. Orbe: Onda exports assets the game imports. Relieve: not at first. Lumbre:
optional transcription and separation models, never required.

## First functional workflow and acceptance

Record two tracks from a device, trim and crossfade clips, add EQ and a compressor on a bus,
automate a fader, export a 24-bit WAV and a FLAC. Accepted when:

- offline render of a fixture project matches stored reference samples within a stated tolerance
  (EQ/compressor responses checked against analytic filter responses);
- EBU R128 loudness of a calibrated signal reads within 0.1 LU of the reference value;
- the audio-thread allocation test passes and a 60-minute soak records no xruns on the CI-grade
  reference machine (the machine is stated, results are not extrapolated);
- the exported files open in another tool and null against the engine's own bounce;
- a corrupted project file is reported and the autosave recovers.

## Maintenance estimate

Heavy: platform audio backends and plug-in compatibility are an ongoing cost; keep the first
milestone to the loop above. Risk: latency regressions per OS; mitigated by device-specific test
notes in the app's evidence matrix.

## Maturity matrix at creation

A, B, C all P.
