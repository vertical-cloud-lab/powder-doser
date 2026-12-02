# The powder-doser livestream has been down since 24 Nov 2026

Issue #226 asked why the powder-doser livestream is offline, when it was last available,
and whether the Raspberry Pi shows as online in the tailnet. Everything here was read on
2 Dec 2026 between 14:26 and 14:50 UTC (07:26–07:50 MST), read-only. Nothing was changed on
either Pi, on YouTube or in AWS. Times are lab time (MST, UTC−7) unless marked UTC.

## Short answer

- **The stream was last available on Tue 24 Nov, until 13:00 MST.** The last broadcast
  with video is [`ItPIEfRKgPk`](https://www.youtube.com/watch?v=ItPIEfRKgPk)
  (*powder doser stream picam-d1pr, 2026-11-24 UTC 12:00*), live from 05:01 to 13:00 MST. Its
  final thumbnail ([`last_live_thumbnail_ItPIEfRKgPk.jpg`](last_live_thumbnail_ItPIEfRKgPk.jpg))
  shows the bench as usual at 12:56:40 MST. It was ended at 13:00:48 MST by the camera Pi's
  scheduled reboot, as every broadcast is.
- **Since that reboot the camera Pi has created 55 broadcasts, and YouTube received video for
  none of them.** They all still sit as "upcoming". The camera Pi creates a broadcast by calling
  the streaming Lambda at every boot (05:00, 13:00 and 21:00) and at every watchdog restart.
  So until 1 Dec it was powered and online, but its camera → ffmpeg → YouTube pipeline sent
  nothing. Its watchdog, which restarts the stream when no video reaches YouTube for 3 minutes
  or the service has died, restarted it 5–6 times a day (its daily limit). That didn't help either.
- **Since 1 Dec 13:00 MST it has created no broadcasts at all.** It missed the 21:00 and 05:00
  boots. 4 of its last 7 scheduled boots created nothing, starting on 30 Nov at 13:00.
- **YouTube and the Lambda are fine.** The atomizer camera (`picam-ot2`), on the same channel and
  Lambda, went live at 05:01 MST today.
- **The doser Pi (the Zero 2 W that drives the doser) is on the same bench, and its network is
  very bad today.** It showed offline in the tailnet when this run started (last seen 07:17:38
  MST), was back by 07:32 and then dropped in and out. Details are in the next section.

![every picam-d1pr broadcast since 1 Nov](timeline.png)

## Is the Pi online in the tailnet?

| Pi | Tailnet | What I saw |
|---|---|---|
| Doser Pi (Zero 2 W, drives the doser) | this repo's | **Offline** at 07:26 MST (last seen 07:17:38), **back by 07:32**, then flapping. 1 of 5 and then 0 of 10 Tailscale pings came back, and about a third of SSH attempts connected. |
| Camera Pi (Zero 2 W, `picam-d1pr`) | streamingLambda's | **Not visible from this repo's runner.** Its login and tailnet access are in vertical-cloud-lab/streamingLambda (see that repo's `pi/README.md`). |

On the doser Pi (read-only, over Tailscale SSH):

- **Up for 5 weeks and 6 days** (since 21 Oct, 15:00 MDT). `vcgencmd get_throttled` = `0x0`. So it
  didn't lose power or reboot; it lost the network.
- **The Wi-Fi stayed associated.** NetworkManager reports `connected`, and the journal has no
  disconnects or failed associations today. Signal is −66 dBm on channel 6.
- **But the link is very lossy.** 20 pings each at 07:48 MST:

  | target | loss | RTT avg / max |
  |---|---|---|
  | its own default gateway | **45 %** | 55 / 124 ms |
  | the internet (a public resolver) | **40 %** | 51 / 205 ms |

  Fetching YouTube's home page over HTTPS timed out at 15 s, and an AWS endpoint took 14.6 s to
  answer. DNS and a TCP connection to YouTube's RTMP ingest (`a.rtmp.youtube.com:1935`) worked.
- **Tailscale has logged trouble every hour since at least 18:45 MST yesterday.** The journal
  only goes back to 17:55 MST yesterday. The counts below are from `tailscaled`'s log: connections
  reset by peer, TLS handshake timeouts, failed DNS forwarding and lost relay (DERP) connections.

  | UTC hour, 2 Dec | resets | TLS timeouts | DNS fails | relay fails |
  |---|---|---|---|---|
  | 01 | 2 | 0 | 0 | 0 |
  | 02 | 10 | 1 | 2 | 2 |
  | 03 | 19 | 2 | 2 | 0 |
  | 04 | 21 | 0 | 0 | 7 |
  | 05 | 15 | 4 | 7 | 5 |
  | 06 | 16 | 2 | 6 | 5 |
  | 07 | 16 | 5 | 4 | 8 |
  | 08 | 21 | 2 | 10 | 4 |
  | 09 | 36 | 4 | 4 | 20 |
  | 10 | 21 | 3 | 4 | 7 |
  | 11 | 28 | 4 | 6 | 4 |
  | 12 | 17 | 5 | 6 | 1 |
  | 13 | 18 | 1 | 3 | 3 |
  | 14 (to 14:45) | 18 | 3 | 6 | 6 |

## What this points to

1. **24 Nov, 13:00: the camera stopped sending, but the camera Pi stayed online.** Every one of
   the 55 broadcasts afterwards needed a successful HTTPS call from the camera Pi to the Lambda,
   and the watchdog kept restarting a stream that sent nothing. A lossy network would probably
   still have let some video through, so some of those 55 broadcasts would have gone live with
   stalls. None did. The break also lines up exactly with a scheduled reboot, while
   the stream was fine 4 minutes before it. The most likely cause is that **the camera, or
   `rpicam-vid`, hasn't worked since that reboot**: for example, a loose or damaged camera
   ribbon cable that no longer gets detected at boot. Only the camera Pi's journal can confirm it.
2. **From 30 Nov: the camera Pi can no longer reliably reach the internet.** It missed 4 of its
   last 7 scheduled broadcasts. This fits the bench network the doser Pi sees today. The
   watchdog's Wi-Fi step doesn't fire, because it only acts when `wlan0` is disconnected, and here
   the Wi-Fi stays associated while packets are lost.
3. **Precedents.** On 4 Nov at 14:59 the same thing happened (8 empty broadcasts), and the 21:00
   reboot fixed it. On 21 Oct the camera was moved by hand and its Pi went offline
   (vertical-cloud-lab/streamingLambda#5). On 20 Oct the bench Wi-Fi dropped the stream for
   almost 6 hours (#186).

## Next steps

1. **At the bench:** check that the camera Pi is powered. Shut it down, reseat the camera's
   ribbon cable at both ends, then power it back on. Within about a minute, a new *powder doser
   stream picam-d1pr* broadcast should appear on the channel and go live. If one appears but
   stays "upcoming", the camera still isn't working: try another cable or camera.
2. **The bench network:** 45 % loss to the gateway with the Wi-Fi still associated looks like the
   access point or the campus side. Something may also have moved near the bench. Even with a
   working camera, the stream will stall on this link. If it persists, it's worth raising with
   OIT.
3. **To confirm the cause:** comment `@claude` on vertical-cloud-lab/streamingLambda#5, which has
   the camera Pi's login. Ask for a read-only look at the camera Pi:
   - `journalctl -u device.service` and `journalctl -t stream-watchdog` from 24 Nov 12:55 MST
   - `rpicam-hello --list-cameras`
   - `vcgencmd get_throttled`
   - its Wi-Fi state and packet loss
4. **Clean-up (optional):** 63 empty "upcoming" broadcasts sit on the channel: the 55 since
   24 Nov and 8 from 4 Nov. The Lambda's `end` call only ends live broadcasts. Removing them
   needs the channel's full-control token (streamingLambda's YouTube admin workflow).

## Files

- [`fetch_broadcasts.py`](fetch_broadcasts.py) writes [`broadcasts.csv`](broadcasts.csv): every
  `picam-d1pr` and `picam-ot2` broadcast created since 1 Nov, with YouTube's status and actual
  start and end times (YouTube Data API, public data only).
- [`plot_timeline.py`](plot_timeline.py) draws [`timeline.png`](timeline.png) from the CSV.
- [`last_live_thumbnail_ItPIEfRKgPk.jpg`](last_live_thumbnail_ItPIEfRKgPk.jpg) is YouTube's final
  thumbnail of the last broadcast with video. Its overlay reads 2026-11-24 12:56:40 MST.
