# The powder-doser livestream was down from 24 Nov to 2 Dec 2026

## Update, 8 Dec 13:50 MST: the camera is streaming, but the doser Pi has been off the tailnet since Sunday

#226 asked at 13:34 MST today why it is "no longer running again". I checked between 13:35 and
13:50 MST (20:35–20:50 UTC), read-only: the YouTube Data API, YouTube's public thumbnails and
channel page, and Tailscale status and ping from the runner.

- **The doser camera was streaming when the question was asked.** Broadcast
  [`U-xc5Df9T08`](https://www.youtube.com/watch?v=U-xc5Df9T08)
  (*powder doser stream picam-d1pr, 2026-12-08 UTC 20:00*) went live at 13:01:08 MST, right after
  the scheduled 13:00 reboot. Its live thumbnail read 13:34:09 MST and showed the bench as usual
  ([`live_thumbnail_U-xc5Df9T08_1334.jpg`](live_thumbnail_U-xc5Df9T08_1334.jpg)). The next one,
  13:39:09, shows a blue part and someone's sleeve right in front of the lens
  ([`live_thumbnail_U-xc5Df9T08_1339.jpg`](live_thumbnail_U-xc5Df9T08_1339.jpg)). At 13:44:09
  the camera looked up from low down at a blue part under the doser's frame
  ([`live_thumbnail_U-xc5Df9T08_1344.jpg`](live_thumbnail_U-xc5Df9T08_1344.jpg)). So someone was
  moving the camera or working right in front of it, and the stream kept sending throughout.
- **It has streamed without a break since 2 Dec 07:55 MST.** Since then the camera Pi has made
  21 broadcasts, and all of them received video. Each ran until a scheduled boot (05:00, 13:00,
  21:00), and the next went live 20–24 s later. The only unscheduled restart was on Mon 7 Dec: `y7W45bFDXBY` ended at 16:51:24 and
  `iRPxAOrru-I` went live at 16:51:45. The last frame YouTube kept of `y7W45bFDXBY` is from
  16:32:25, while the other broadcasts' last frames are 1–4 minutes before their end. So video
  probably stopped for about 15–19 minutes that afternoon, and the restart brought it back.
  [`final_frames.jpg`](final_frames.jpg) has the last frame of each of the 21 broadcasts. The
  camera was re-aimed between 04:58 and 12:59 MST on Fri 4 Dec. Since then it frames the doser
  and the balance's whole display.
- **Why it can still look offline:**
  1. **Every scheduled reboot gives the stream a new address.** The camera Pi ends its
     broadcast and starts a new one, so a tab or link to an earlier broadcast shows the stream as
     ended. Today's 13:00 reboot ended `cIwW43unNr0` (05:01–13:00) 34 minutes before the question.
     The links in the earlier comments on #226 (`ItPIEfRKgPk`, `iSGP-Yget4o`) now go to recordings.
  2. **The channel's Live page opens the atomizer camera.** Both cameras stream to the same
     channel, and at 13:36 MST `youtube.com/@byu-vcl-hardware-streams/live` resolved to the
     atomizer's broadcast (`30FIYURiIPc`, *atomizer stream picam-ot2*), not the doser's. Both
     broadcasts are public, so the doser's is on the channel's Live tab next to it.
- **What is offline is the doser Pi** (the Zero 2 W that drives the doser, and the one lab Pi on
  this repo's tailnet).
  - **Off the tailnet since Sun 6 Dec, 06:18:14 MST.** Tailscale's coordination server last saw
    it then. At 13:37 MST today, 3 Tailscale pings from the runner got no reply. Its node key has
    no expiry, so this isn't an expired key.
  - **The bench itself was fine at that time.** The camera Pi kept streaming without a break all
    through Sunday morning (`aCVaG3cF-vY`, 05:01–13:00 MST), and its frames from 04:57 and 12:56
    show the bench unchanged. So the bench's power and Wi-Fi were up. The doser Pi itself lost
    power, hung, or dropped off the Wi-Fi and didn't come back.
  - **Nothing on it reboots it on a schedule.** On 2 Dec it had been up since 21 Oct, so it won't
    recover by itself.
  - **Its journal held only about a day of logs on 2 Dec.** Power-cycling it will most likely
    erase whatever it logged on Sunday morning.
- **Next steps:**
  1. **At the bench:** check whether the doser Pi has power (its green activity LED). If it does
     but stays off the network, or if it doesn't, power-cycle it. Within a few minutes it should
     show up on the tailnet again; comment `@claude` to check it read-only (uptime, under-voltage
     flags, Wi-Fi, and whatever its journal still has).
  2. **To watch the doser camera:** open the channel's Live tab and pick *powder doser stream
     picam-d1pr*, rather than the Live page or an old link. A link that always points to the
     current doser broadcast would need a change in vertical-cloud-lab/streamingLambda, for
     example one long-lived broadcast instead of one per boot, or a redirect page.
  3. **Optional, with sudo on the doser Pi:** make its journal persistent (`Storage=persistent`
     in `/etc/systemd/journald.conf`) so the next drop-out leaves a trace. I didn't change anything
     on the Pi.

[`broadcasts.csv`](broadcasts.csv) and [`timeline.png`](timeline.png) are refreshed to 20:35 UTC
(13:35 MST) on 8 Dec.

## Update, 2 Dec 09:07 MST: it's back

After the stream was reported fixed on #226, I checked again between 15:56 and 16:07 UTC
(08:56–09:07 MST), read-only.

- **The camera has been streaming again since 07:55 MST.** The camera Pi created
  [`iSGP-Yget4o`](https://www.youtube.com/watch?v=iSGP-Yget4o)
  (*powder doser stream picam-d1pr, 2026-12-02 UTC 14:54*) at 07:54:55 MST, and YouTube received
  video 20 s later, at 07:55:15. It was still live at 09:07. 07:54 isn't one of the scheduled
  boots (05:00, 13:00 and 21:00).
- **Video keeps arriving.** YouTube refreshes a live broadcast's thumbnail every 5 minutes. The
  overlay read 08:55:26, then 09:00:26, then 09:05:26 MST, each fetched 1–2 minutes later
  ([08:55](back_live_thumbnail_iSGP-Yget4o_0855.jpg), [09:05](back_live_thumbnail_iSGP-Yget4o_0905.jpg)).
  The view is different from 24 Nov's: it now takes in the balance's display.
- **The bench network is healthy again.** On the doser Pi (same bench and Wi-Fi), read-only:

  | | 07:26–07:50 MST | 08:57–08:59 MST |
  |---|---|---|
  | loss to its own gateway (20 pings) | 45 % | **0 %** (avg 4.9 ms) |
  | loss to the internet (20 pings) | 40 % | **0 %** (avg 9.0 ms) |
  | YouTube's home page over HTTPS | timed out at 15 s | 200 in 1.0 s |
  | Tailscale pings from the runner | 1 of 15 | **10 of 10** |
  | Wi-Fi signal | −66 dBm, channel 6 | −64 dBm, channel 6 |

  Its `tailscaled` errors (connection resets, TLS and DNS timeouts, dropped relay connections)
  had come in every hour since at least 18:45 MST yesterday, dozens an hour this morning. **The
  last one was at 07:52:00 MST.** The doser Pi didn't reboot (still up since 21 Oct), and its Wi-Fi never dropped
  and kept the same signal. So whatever changed was outside it: the access point, the network
  behind it, or something near the bench.
- **The network and the camera came back 3 minutes apart:** the errors stopped at 07:52 and the
  broadcast went live at 07:55. Two readings fit, and what was done at the bench decides between
  them:
  1. The camera Pi was restarted by hand, for example to reseat the camera. If so, taking it off
     the Wi-Fi may also be what cleared the network.
  2. The network recovered first, and the camera Pi's own retry got through 3 minutes later (its
     watchdog acts after 3 minutes without video). Then the network, not the camera, may have
     caused the whole outage, although the camera Pi reached the Lambda 55 times after 24 Nov
     without getting any video through. The doser Pi's journal only goes back to 1 Dec, so the
     network on 24 Nov can't be checked from here.
- **Still to watch:**
  1. **Today's 13:00 MST scheduled reboot.** The outage began at a scheduled reboot, so the next
     one is the real test. A new broadcast should go live by about 13:01. If it stays "upcoming",
     the fault is back. `fetch_broadcasts.py` shows it.
  2. **63 empty "upcoming" broadcasts** (55 from this outage and 8 from 4 Nov) are still on the
     channel. Step 4 of [Next steps](#next-steps) still applies.

[`broadcasts.csv`](broadcasts.csv) and [`timeline.png`](timeline.png) are refreshed to 16:05 UTC
(09:05 MST). The rest of this file is the diagnosis as written at 07:50 MST, before the fix.

## The diagnosis (07:50 MST)

Issue #226 asked why the powder-doser livestream is offline, when it was last available,
and whether the Raspberry Pi shows as online in the tailnet. Everything here was read on
2 Dec 2026 between 14:26 and 14:50 UTC (07:26–07:50 MST), read-only. Nothing was changed on
either Pi, on YouTube or in AWS. Times are lab time (MST, UTC−7) unless marked UTC.

### Short answer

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

### Is the Pi online in the tailnet?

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

### What this points to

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

### Next steps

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
  Last run at 20:35 UTC on 8 Dec.
- [`plot_timeline.py`](plot_timeline.py) draws [`timeline.png`](timeline.png) from the CSV. Set
  its `NOW` to the time the CSV was fetched.
- [`last_live_thumbnail_ItPIEfRKgPk.jpg`](last_live_thumbnail_ItPIEfRKgPk.jpg) is YouTube's final
  thumbnail of the last broadcast with video. Its overlay reads 2026-11-24 12:56:40 MST.
- [`back_live_thumbnail_iSGP-Yget4o_0855.jpg`](back_live_thumbnail_iSGP-Yget4o_0855.jpg) and
  [`back_live_thumbnail_iSGP-Yget4o_0905.jpg`](back_live_thumbnail_iSGP-Yget4o_0905.jpg) are
  YouTube's live thumbnails of the broadcast after the fix. Their overlays read
  2026-12-02 08:55:26 and 09:05:26 MST.
- [`final_frames.py`](final_frames.py) writes [`final_frames.jpg`](final_frames.jpg) from the CSV:
  the last frame YouTube kept of every `picam-d1pr` broadcast with video since 2 Dec 07:55 MST,
  oldest first, with the camera's clock (MST) at the top of each. Public thumbnails, no token.
- [`live_thumbnail_U-xc5Df9T08_1334.jpg`](live_thumbnail_U-xc5Df9T08_1334.jpg),
  [`_1339.jpg`](live_thumbnail_U-xc5Df9T08_1339.jpg) and [`_1344.jpg`](live_thumbnail_U-xc5Df9T08_1344.jpg)
  are YouTube's live thumbnails of the broadcast that was live when the 8 Dec question came in.
  Their overlays read 2026-12-08 13:34:09, 13:39:09 and 13:44:09 MST.
