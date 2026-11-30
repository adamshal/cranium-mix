# Runtime restart investigation — November 29, 2026

The Pi reports successful installation of local revision `f6a0eda`. The user
then observed the CRANIUM startup/loading screen return after searching,
loading and starting a second track. It happened again while idle, possibly
with both decks stopped. FLX4 lights reset. Audio was disconnected, so audio
continuity is unknown. The power supply was the one supplied with the Pi.

The launcher reopens the app after an exit. A loading screen and controller
reset therefore do not distinguish app failure from a complete Pi reboot.
The current launcher log lacks a clear child exit-code/signal record. The
earlier installation diagnostic predates these failures and is not evidence
of their cause. Software tests of the preceding update did not establish
long-running physical Pi/FLX4 stability.

The user unplugged power before moving the SD to the Mac. The reports of
spontaneous restart precede that action. No causal claim about the unplug is
made, and no filesystem repair is authorized as part of log collection.

macOS permits access to the FAT boot partition but blocks raw reads of the
Linux partition, including the administrator helper. The fallback is a one-time
diagnostic boot: restore the original normal boot command first, run
`tools/collect-pi-runtime.py` on the Pi, copy bounded app logs, saved performance
captures, previous/current journals and coredump metadata to `CNDIAG`, then
automatically reboot normally. Application binaries, profiles, music USBs,
display configuration and audio settings are preserved. Private staging
evidence and device identities remain outside Git.

The collector records unavailable commands and missing/truncated logs without
aborting the other checks. It uses a new output directory, skips source-file
symlinks and retains only bounded file tails. It does not replay the filesystem
journal, repair the card or collect music. Host tests verify source preservation,
tail bounds, no overwrite of prior evidence, and unavailable/timeout handling.

**Status: cause and corrective app change pending runtime evidence.** Retrieving
logs is an investigation step, not a claim that the crashes are fixed.
