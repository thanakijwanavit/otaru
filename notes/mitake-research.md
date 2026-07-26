# Mitake / Okutama expansion — research notes

Groundwork for extending the guide beyond Otaru Akaiwa to the Okutama–Ome corridor
in western Tokyo. **Nothing here is route-level data.** It is background research to
plan the structure and to know which guidebooks to work from.

Researched July 2026. Access facts in this region change often — re-verify before
publishing anything derived from this.

## Scope: five venues, three disciplines

| Venue | Discipline | Scale | Notes |
|---|---|---|---|
| **御岳 Mitake** | Boulder | 250–400 problems | The flagship. Japan's most famous boulder field |
| **天王岩 Tennoiwa**, Hinode | Sport | ~45 routes | 5.10–5.12, the region's everyday sport crag |
| **御前岩 Gozen-iwa**, Okutama | Sport | Elite | Limestone. Permit only. Japan's hardest route |
| **越沢バットレス Koshizawa Buttress** | Trad, multi-pitch | 80 m, 3 lines | Alpine training, Roman-numeral grades |
| **日和田山 Hiwada-yama**, Saitama | Top-rope / training | ~20 short routes | ⚠️ climbing bans posted on parts of the hill |

Minor local venues along the Ome Line — 鳩ノ巣 Hatonosu, 白丸 Shiromaru, 川井 Kawai,
軍畑 Ikusabata, 数馬岩 Kazuma — are secondary. Hatonosu is the access point for
Koshizawa and has riverside boulders.

## "Iwa gozen" = 御前岩 (Gozen-iwa)

Resolved. Not 御前山 (Gozen-yama, a hiking peak in the Okutama Sanzan) and not
岩茸石山 (Iwatakeishi-yama, a hiking summit on the Takamizu Sanzan ridge). Neither
has an established crag.

御前岩 is a steep limestone sport crag (~105° overhanging; sectors Dragon Rock and
Elephant Rock). Announced 1987, banned within a year over access problems, reopened
2017 via the 奥多摩クライミング委員会 (Okutama Climbing Committee).

**Access rules — these must lead the page, not sit in a footnote:**
- Register on first visit
- ¥500 cooperation fee (入山協力金) per person per visit, plus parking
- Must be able to lead 5.11 consistently at other crags
- No new-route development

Landmark routes, both by 安間佐千 (Sachi Anma): **Maturity 5.15a** (FA 21 Dec 2017)
and **Soul Mate 5.15b** (FA 25 Mar 2018) — currently Japan's hardest route.

## Mitake bouldering

Riverbed of the Tama River (多摩川) at 御嶽駅, Ome City, inside Chichibu-Tama-Kai
National Park. Rock is **chert (チャート)** — river-polished, sometimes sharp.
Blocks from a few metres to ~5 m. Development began **1982, led by 池田功 (Isao
Ikeda)**.

Grade span roughly 6級 (V0) to 四段 (~V12). Counts vary by source: CLIMBING-net says
250+ problems, rocktopo.net area 108 catalogs 266, theCrag/UKC report 400+.

**忍者返しの岩 (Ninja-gaeshi boulder)** is the historic centrepiece — 25+ problems on
one block. 忍者返し 1級 is the national benchmark for the grade, one of Japan's
"three great classics" alongside デッドエンド (Dead End, also at Mitake) and
Ogawayama's エイハブ船長.

### ⚠️ The 2018 chipping — mandatory caveat

On the night of **24–25 December 2018** the Ninja-gaeshi boulder was deliberately
chipped. ROCK & SNOW / CLIMBING-net confirmed these problems were destroyed or
altered and are **no longer recognised as official**: 蟹, 虫, 蛙, 忍者返し, 蟹虫,
蜥蜴/蛙SD, 蟹亀返し, 忍者クライマー返し, 蟹忍者クライマー返し, 蟹蛙. Affected holds
judged ~1–1.5 grades harder afterwards.

**Every pre-2018 grade on this block must be labelled historic.** Same discipline as
the Akaiwa collapse warnings.

Separately: these are riverbed boulders. **Landings and grades change after floods,
and blocks submerge in typhoon season.** A boulder near the Museum area was washed
away by Typhoon Hagibis in 2019.

### Names I could NOT verify

神の手, ハイパーウルトラマン, 龍神岩, 見上げる岩 — no reliable topo source documents
these at Mitake. Do not publish grades for them without checking the physical
guidebook. Note also that クジラ岩 / エイハブ船長 is **Ogawayama, not Mitake** — a
common mix-up.

## Grades: the dan-kyu (段級) system

Bouldering here uses 級/段, which the current codebase does not handle at all.
Kyū (級) descends as difficulty rises; above 1級 it flips to Dan (段), which ascends.

| Dan-kyu | Font | V |
|---|---|---|
| 6級 | 4 | V0 |
| 5級 | 5 | V1 |
| 4級 | 6a | V2 |
| 3級 | 6b | V3 |
| 2級 | 6c | V4 |
| 1級 | 7a | V6 (1級− ≈ 6c+/V5) |
| 初段 1-dan | 7a+ | V7 |
| 二段 2-dan | 7b+ | V8 |
| 三段 3-dan | 7c+ | V11 (三段− ≈ V10) |
| 四段 4-dan | 8a+ | V12 |
| 五段 5-dan | 8b+ | V14 |
| 六段 6-dan | 8c+ | V16 |

Conversions vary by source — 1級 is given anywhere from V5 to V6, Font 6c+ to 7a.
Present as indicative, the way the Akaiwa YDS→French table already is.

## Source material

- **『御岳ボルダリングエリアガイド』(Mitake Bouldering Area Guide)** — Daihold, 1st
  ed. 20 Oct 2017, supervised by 室井登喜男 (Tokio Muroi). Successor to the 1999
  "黒本". **Already Japanese/English bilingual**, full colour, every boulder
  photographed with lines marked. 2022 revision covers Typhoon Hagibis damage.
  Out of stock at several retailers; **reprint due autumn 2026**. This is the spine
  for the Mitake section.
- **『フリークライミング日本100岩場 ②関東 増補改訂新版』** — 山と溪谷社. Standard
  sport/trad area guide; includes 御前岩 with Soul Mate, and the Mitake chipping note.
- **『日本ボルダリングエリア 上/下』** — 山と溪谷社. Vol. 1 covers Mitake.
- **ROCK & SNOW** (quarterly, 山と溪谷社) — topos and FA news. No. 078 (Dec 2017)
  covers the Gozen-iwa reopening.
- **rocktopo.net** — best Japanese online database, multilingual. Mitake = area 108.
  Already used to cross-check Akaiwa coordinates.
- **CLIMBING-net** (Yamakei) — authoritative area pages and news.
- **JFA / freeclimb.jp** — access status, the authority for restrictions.

⚠️ **東秀磯 (Hideki Higashi)'s "日本のボルダー / Japan Bouldering" series could not be
confirmed** by title or authorship. Verify before citing or crediting.

⚠️ Publishers differ — Daihold for the Mitake guide, 山と溪谷社 for the 100岩場 and
bouldering series. Permissions are per-publisher, not blanket.

## Access and logistics

- **Getting there:** JR Chuo Line Shinjuku → Ome, transfer to the Ome Line (青梅線)
  → 御嶽駅. About 1.5 h total. Boulders are a short walk to the riverbed. Don't
  confuse Mitake (mee-TAH-kay) with Mitaka.
- **Gear rental:** maunga (マウンガ), a used-gear shop ~1 min from the station —
  crash pads, brushes, shoes.
- **Parking:** 寒山寺 Kanzanji (free, nearest for Rocky Boulder, fills early);
  御岳苑地 (¥100/hr, max ¥800/day, free Dec–Feb); 御岳交流センター (free in winter).
  The 御岳1丁目 lot is toilet-stop only. Lots fill with kayakers and tourists.
- **Season:** late September to May; best Nov–March. Summer is hot and humid.
- **JFA rules:** no night bouldering, no campfires, no tents outside campgrounds.
  Don't block paths, keep noise down (busy tourist/kayak/fishing spot), brush off
  chalk, pack everything out. National park — collecting rocks or plants is banned.

### 御岳小橋 footbridge — still closed

Destroyed by **Typhoon Hagibis (Oct 2019)**. Partial walk-on repair July 2022. The
promenade closed 21 Jan – 17 Mar 2025 for removal of the old bridge, reopening
17 Mar 2025. Tokyo began building a replacement in **autumn 2025** — 111.5 m
cable-stayed span, raised ~5 m for flood resistance. **Construction runs through
roughly FY2027–2028, so as of mid-2026 the bridge is still not open.** Ninja-gaeshi
is reached via the road tunnel and the Yoshino-kaido or 鵜の瀬橋 detour.

## Access status flags — lead with these

Three of the five venues have live access sensitivities that must appear before any
topo, the same way Akaiwa's collapse zones do:

- **御前岩** — permit, fee, and a 5.11 lead requirement
- **天王岩** — **no climber parking.** The 秋川国際マス釣場 lot is closed to climbers
  after repeated manner violations. Use public transport or the 十里木 lots ~1.7 km away
- **日和田山** — climbing prohibitions posted by Hidaka City / Saitama Police on parts
  of the hill. Verify current legality before promoting it

## What this means for the codebase

`src/data.py` is Akaiwa-only: `ZONES` is a flat list and the whole build assumes one
area. Adding Mitake needs an `AREAS` layer above `ZONES`, and `protection.py` +
the grade scales need a bouldering path (dan-kyu, V, Font) alongside the existing
YDS/級 handling. See CLAUDE.md for the plan.
