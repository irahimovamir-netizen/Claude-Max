# Doors Closing

A first-person elevator horror game for the browser. Ride from floor 50 to floor 1, let the residents in, and close the doors on everything else.

**To play:** open `index.html` in a browser. Nothing to install or build. It works on phones too, and there is an Android app (below).

## Rules
- The doors open by themselves and stay open until you press **Close** (button, Space or Enter).
- Wait for the Aboard number to go up, then close.
- One monster aboard ends the ride for everybody.
- Every ride deals all 20 residents and all 20 monsters into 30 stops, in a new order. A full ride takes about four minutes.

Other keys: P or Esc pauses, M is sound, R rides again from the result screen. "Flashing reduced" softens strobes and shaking.

## Files
| File | What it holds |
| --- | --- |
| `js/roster.js` | The 20 residents and 20 monsters: names, looks, lines, tells |
| `js/game.js` | Rules, pacing, menus, results, the 60 fps governor |
| `js/ready.js` | Loading screen work: builds, paints and compiles the whole cast before the ride |
| `js/cards.js` | The 40 portraits, pre-rendered |
| `css/fonts.css` | Barlow, embedded, so nothing is fetched while playing |
| `js/world.js` | Elevator, hallways, lights, portraits |
| `js/doors.js` | The lift doors with their old glass and grille, and the shaft that slides past |
| `js/breach.js` | A monster breaks a window of the shut doors and reaches for the player, who backs into the corner |
| `js/beasts.js`, `js/beasts-art.js` | The 20 monsters: bodies grown from pictures (mesh, skeleton, skin) and how each one moves |
| `js/figures.js`, `js/body.js`, `js/anatomy.js` | People: walking, bodies and clothes, heads, eyes, hair, hands |
| `js/faces.js`, `js/photos.js`, `js/fabrics.js`, `js/materials.js` | Painted and photographed faces, cloth, materials |
| `js/makeup.js`, `js/flesh.js`, `js/wear.js` | Photographed skins, pores, wounds, teeth and garments, and the code that puts them on bodies |
| `js/surfaces.js`, `js/stone.js`, `js/masonry.js` | Relief and photographed surfaces of walls and floors, stains |
| `js/detail.js`, `js/scatter.js` | Mouldings and hardware; thousands of small things on the floor |
| `js/sun.js`, `js/air.js` | Golden hour; smoke, dust and wind |
| `js/lens.js` | Everything between the scene and the screen, and the five graphics levels (`G.LEVELS`) |
| `js/wreck.js` | Blood, footprints, breakable objects and lamps |
| `js/voices.js`, `js/audio.js` | Voices, doors and the building, computed live; the place and echo of every sound in the hall |
| `js/foley.js` | Recorded-style footsteps, water, glass, claws and wheels (one strip of sound and its cuts) |
| `js/souls.js` | Voices as drifting light |
| `vendor/three.min.js` | Three.js r159 (MIT) |

Graphics can be set to Auto, Low, Medium, High, Ultra or Cinematic on the title and pause screens. Auto measures the machine behind the loading screen and never goes above High. On every setting the game aims at 60 frames a second: if frames come late it lowers the render resolution, then the costliest effects, and restores them when there is room.

Open `index.html?quick` to skip the loading screen (for tests: characters are then built as they are needed).

Speeds and timing windows are in `setupStop` in `js/game.js`; the mix of stops is in `planRide`.

## Android app
`android/build.sh` puts the game into `android/out/DoorsClosing.apk` (Android 7 or newer, no permissions, works offline). It needs a JDK, curl and, on Ubuntu, `apt-get install aapt apksigner zipalign`; the other tools are downloaded.

The signing key is made on the first build in `android/.keys/`, which git ignores. Keep that folder private and safe: Android installs an update over the old app only if it is signed with the same key. Raise `VERSION` in the script for every release.

The idea of a one-button elevator ride with disguised passengers comes from *The Last Elevator* by Hirako. The code, art, sound, characters and writing here are original.

Faces, cloth, walls, floors and blood were generated with Magnific; the people in them do not exist. `VERSIONS.md` lists every saved version and how to go back to one. `AUDIT.md` has the graphics audit and measurements.
