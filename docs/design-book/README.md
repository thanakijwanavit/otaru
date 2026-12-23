# Design book, Akaiwa climbing guide

**For whom.** A climber planning a day at Otaru Akaiwa, and the same climber at the foot of the wall with cold hands and one free thumb.

**The one idea.** The coast is the page. You see the real cliffs from the sea, the sun stands where it stands at that hour, and you choose a wall by looking at it.

## Type
- Archivo, one variable file. Wide and heavy for names, normal for reading, narrow for grades and numbers.
- Zen Kaku Gothic New for Japanese names. Both are cut to the characters in use and hosted here.
- Reading text 17 to 17.5 px. Nothing below 13 px.

## Colour
| Name | Value | Only for |
|---|---|---|
| Fog | #EBF0F1 | page |
| Ink | #0C1F2A | text, main lines |
| Night sea | #071923 | the coast, sun charts, footer |
| Sun | #FFC53A | sunlight, what is chosen, focus, the main action |
| Trad red | #C01E29 | routes that need a rack, the safety part |
| Sport blue | #155C96 | bolted routes |

Red and blue come from the guidebook's own drawings. The word always stands beside the colour.

## Pictures
- The relief: 1 m elevation and aerial photographs of 国土地理院 / GSI Japan, baked once by `src/bake.py`. The stills are renders of the same relief.
- The guidebook's own scans and topos. No generated pictures of cliffs or climbers.

## Screens, and what each one lets you do
| Screen | Desktop | Phone | What you do |
|---|---|---|---|
| Coast | headline left, relief full width, sun along the foot, walls in a right panel | headline over the sky, cliffs below it, walls in a sheet | move the sun, fly to a wall, read its routes |
| Which wall, at what hour | chart beside its text | chart under its text | compare walls by month |
| Zone | relief, sun chart, grade bars, crags | the same in one column | tap a grade bar to keep those routes |
| Crag | topo stays beside the list | topo first, list below | tap a route, its lines are lit |
| Route sheet | right side | full screen, "next to it" at the thumb | grade, protection, length, stars, topo |
| Map | crag list beside the map | crag list under the map | tap a pin, open its routes |
| Scan viewer | wheel and drag | pinch | read the book's small print |
| Search | `/` from anywhere | in the thumb bar | find a name in English or Japanese, or a grade |

    desktop  [mark            search menu]    phone  [mark        o]
             [headline    pin   pin | wall]          [headline     ]
             [button   c l i f f s  | list]          [cliffs, pins ]
             [17:30 June ---sun-o-- |     ]          [17:30 June -o]
                                                     [Coast Routes Search Menu]

## Rules
- A single line on a topo is never guessed. The whole red or blue family is lit and the number is named.
- Sun times come from a relief of 2.8 m cells. The page says what that leaves out.
- With reduced motion, or without 3D, the stills take the place of the flight. Pins and lists stay.
- The appearance control is one symbol in the top bar, without a word.

## References
[Montfort](https://refero.design/styles/d419cb47-8ef7-44e7-8e18-0dfc60370380) terrain as atmosphere. [komoot](https://refero.design/styles/f946f035-2a1d-44a2-92ef-ad1aefb0a07a) plain outdoor facts. [Felt](https://refero.design/styles/ea1af29d-301c-4654-8da2-b224d9036f4d) the map is the page. [Google Maps](https://mobbin.com/screens/3928293a-7f80-41d6-ae01-a41ddafd261e) place panel. [SeatGeek](https://mobbin.com/screens/e4d85167-1e55-4db5-8e04-3333d582bf9d) list tied to a map.

## Light by the hour

The sun's place is computed (`sunAt`), the colours are set by its height in `setSun`: pale blue-grey at dawn, white at noon, gold from about 17:30 in June, red on the ridges, then the blue hour.
The camera follows the hour (`poseAt`): towards the sun over the sea at dawn and at sunset, with the sun behind it while the rock glows. It arrives over the sea in 2.6 s; the pointer moves it a little.
Without 3D the hour picks one of five stills (`home-dawn`, `home-noon`, `home`, `home-dusk`, `home-blue`). Bake them again after any change to the light.
The dark veil covers the text side and the control band only.
