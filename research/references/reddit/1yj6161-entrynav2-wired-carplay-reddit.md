# Reddit: Wired carplay for BMW Entryna2 / EntryEvo with no wifi port

- Subreddit: r/CarHacking
- Author: u/Kindly_Tooth6678
- Created: 2026-12-12 15:14 UTC
- URL: https://www.reddit.com/r/CarHacking/comments/1yj6161/wired_carplay_for_bmw_entryna2_entryevo_with_no/
- Archivabruf: Arctic Shift API, 2026-12-20 (Roh-JSON neben dieser Datei).

## Beitrag

My EntryNav2 has no Wi-Fi module, so factory CarPlay never starts, even with the FSC coded. The stock CarPlay software only does wireless.

After weeks of dead ends, deathwalker80 released **entry-carplay**, a wired CarPlay host for this exact unit. It had only been tested on a bench, so I ran it in my car and fixed what was missing:

* sound through the car's speakers
* steering wheel arrows skip tracks
* the picture fits the 1280x480 screen properly
* the reverse camera takes over in R, and CarPlay comes back above 12 km/h
* Google Maps turn arrows on the factory HUD (using Stratosphere08's HUD project)

The fixes went back to entry-carplay as pull requests. Full write-up, patches and credits:  
[https://github.com/zukica/Entrynav2-wired-carplay-no-wifi-port](https://github.com/zukica/Entrynav2-wired-carplay-no-wifi-port)

Caveats: it's tested on one car (2020 software, iPhone 13), and you need root SSH on the head unit. Siri's voice doesn't work yet, and the unit restarted twice during testing for reasons I never found. I did most of the work with Claude Code. The real credit goes to deathwalker80.

Questions welcome. If you try it on another car, let me know how it goes.

If it saved you some time or money and you feel like it, you can buy me a coffee: [https://ko-fi.com/zukica](https://ko-fi.com/zukica). No pressure at all.

## Kommentare


- **its-tonyy** (2026-12-13 04:53 UTC, score 1):

  hello bro im trying to do this in entrynav1 but im stuck on how I can activate root SSH?  it looks that for entrynav 1 is very diferent

  - **Kindly_Tooth6678** (2026-12-13 09:38 UTC, score 1):

    Yeah it is different process, i did not see anyone do it yet on entrynav 1
