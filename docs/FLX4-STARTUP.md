# FLX4 startup and reconnect recovery

The FLX4 may be connected before power-on or after CRANIUM has started. Startup
enumeration and Linux USB-change detection already existed, but a failed first
MIDI open could leave a listed controller closed indefinitely until a reconnect.
This update closes that recovery gap. Physical Pi cold-boot verification is
still pending; the tests below simulate the transport, not the actual hardware.

## Behavior

- In appliance mode, FLX4 mapping initialization waits until the native skin's
  controls and performance defaults exist. Initial setup or the next one-second
  discovery tick then opens the controller using the bundled RX3 mapping.
- A detected FLX4 whose MIDI open fails is retried without requiring unplugging.
  Retry delays grow from one second to at most 30 seconds. An already working
  mapping is left running; an intentional disable is respected for that session.
- Linux discovery checks hardware ALSA sequencer ports as well as raw MIDI nodes,
  so ports that become available later during boot cause a refresh. Subscriber
  changes caused by our own connection do not cause repeated refreshes.
- This does not select or change an audio output. The controller may control
  CRANIUM while audio continues through the deliberately selected aux or RCA path.

The USB cable must carry data and use the FLX4 computer/phone port. Software
retries cannot discover a controller that never enumerates over USB.

## Validation and next Pi test

Four native tests use the production manager thread, mapping loading, retry
scheduling and polling with a fake transport. They cover a preconnected device
waiting for the interface, repeated open failures followed by success, an
unchanged device list, late attachment, manual disable/enable, bounded backoff
and no restart of an open controller. The ALSA topology test covers late port
readiness and ignores our own clients/subscribers. Existing PortMidi transport
tests remain included in the build recipe.

On the Pi, test with a known data cable:

1. Connect the FLX4 with power off, then power on. Confirm controls and LEDs work
   without reconnecting and the selected audio output remains unchanged.
2. Start CRANIUM without it, then connect it. Confirm the same behavior.
3. Disconnect/reconnect once, then use MENU's controller disable/enable controls.
   Confirm a deliberate disable stays disabled until explicitly enabled.

The new offline package also retains the volume-preserving output protection,
USB protection and previous performance controls. Preparing it does not update
the running Pi; it needs the next authorized SD-card transfer. No GitHub push is
part of this update.
