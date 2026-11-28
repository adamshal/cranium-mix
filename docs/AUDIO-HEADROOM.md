# Audio headroom and protected outputs

This update addresses gain-dependent distortion reported on the Pi 4's 3.5 mm
output with one or two decks, centered trim and bass boosted above center.
The physical Pi was offline during implementation. This package is prepared
for a future SD transfer; it is not a confirmed hardware audio fix yet.

## Findings

The original deck pre-gain path allowed a normalized full-scale track through
at unity trim with no reserved level for EQ boosts or summing. EQ bands can add
up to about 12 dB, and combining two aligned sources can add another 6 dB.
Internal float samples can represent that, but SoundDevice::composeOutputBuffer
hard-clamped them to full scale at the physical output. There was no final
limiter ahead of that clamp. This is a concrete digital-overload path, not proof
that every reported artifact was digital clipping.

The stock FLX4 mapping also sent the averaged/logarithmic Mixxx VU value directly
to the controller. That value can saturate below a full-scale sample peak.
It was not a calibrated sample-peak overload indication. The Pi's analogue mixer
can be a separate post-software gain stage; its actual setting could not be read
without the Pi, so the update checks it on startup rather than assuming a value.

## Changes

- Appliance mode reserves 15 dB in each deck/preview/sampler before EQ. Trim
  center remains unity as a user control; the fixed reserve follows vinyl-speed
  gain compensation so that speed changes do not silently consume the reserve.
- Each physical audio output group has its own stereo-linked lookahead limiter
  before conversion/clamping, including a one-stereo-output Pi jack, FLX4 main
  and cue pairs, mono outputs, booth and routed deck/bus outputs. An overload in
  one output does not reduce an independent cue/output group.
- Protection uses a -1 dBFS sample-peak ceiling, approximately 2 ms audio delay,
  1 ms gain smoothing, 50 ms hold and 200 ms release. The hold prevents sustained
  low bass from modulating gain on each cycle. Below the ceiling the output is
  unchanged except for the fixed delay. This is not a certified true-peak limiter.
- The limiter uses fixed buffers and an allocation-free, lock-free sample loop.
  It handles variable callback sizes/read offsets and sample-rate changes. A
  bit-level finite check works with the engine's fast-math Release flags.
- Internal recording/broadcast samples get the same ceiling protection before
  the sidechain consumes them. Existing output routing and hardware buffer
  sizes are preserved. The added DSP delay is separate from hardware latency.
- In appliance mode, FLX4 meters subscribe to actual per-deck sample peaks with
  decay, map those through a dBFS scale and reserve the top MIDI level for
  internal overload. Stock Mixxx retains its original meter callback. The exact
  physical FLX4 LED thresholds still require a controller check.
- Before native audio opens, a bounded helper checks only the bcm2835 Headphones
  card by stable ID. If its reported hardware mixer gain is positive, it caps it
  at 0 dB and verifies the result. Lower saved levels are retained; USB/HDMI
  cards, FLX4 RCA volume and devices without a reported dB scale are untouched.
  Missing tools/devices do not prevent app startup, and the result is logged.

## Use

A centered trim and reasonable EQ boost should now have useful room. Use the
speaker's input/volume control for room loudness. The nominal software level is
lower to reserve that room; pushing every control to maximum can still cause
heavy limiting. Red still indicates internal overload and a reason to reduce
trim/EQ. Limiting prevents digital flat-topping at the tested output stage;
it cannot restore an already clipped recording or guarantee undistorted sound
from every analogue jack, cable, speaker input or power amplifier.

The existing USB protections, MT/Q defaults, lower-cost Pi pitch processing,
FX behavior, WIDE mode and appliance startup remain in the package. It does not
repair the damaged music USB or change the instruction to leave it untouched.

## Validation

Native tests exercise real EnginePregain plus the actual Biquad EQ with full-scale
60 Hz input, centered trim, 75% bass boost and two aligned decks. This remains
below the limiter without gain reduction. Limiter tests cover transparency,
linked stereo, mono/strided output, variable blocks, 8-192 kHz, adversarial peaks,
non-finite input and sustained bass overload. Actual SoundDevice composition
checks cover Pi-style stereo, mono, read offsets and independent main/cue outputs
and verify that samples are not first hard-clipped. Existing mixer and playback
regressions are included in the final run.

A separate ARM64 Bookworm DSP measurement uses 48 kHz generated stereo sines,
4 seconds per case, and steady-state analysis over the final second. At input
peak 3.0 (+9.54 dBFS), measured THD+N is below 0.001% at 40, 440 and 10000 Hz,
versus roughly 31% for the old hard clamp. Normal peak-0.3 cases stay unchanged.
This is an isolated software measurement in the builder VM, not an acoustic,
true-peak, Pi DAC, FLX4 RCA or CPU-capacity certification.

Host tests check the analogue cap/verification paths and meter behavior. Final
native totals, GUI checks and package checksums are in the private build handoff.
Physical one/two-deck listening, Pi analogue output level and controller LED
calibration must be verified at the next hardware session before the demo.
