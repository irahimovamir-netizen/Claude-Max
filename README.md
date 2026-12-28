# Doors Closing

A first-person elevator horror game for the browser. Ride from floor 50 to floor 1, let the residents in, and close the doors on everything else.

**To play:** open `index.html` in a browser. Nothing to install or build. It works on phones too.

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
| `js/game.js` | Rules, pacing, menus, results |
| `js/world.js` | Elevator, hallways, lights, portraits |
| `js/figures.js`, `js/body.js`, `js/anatomy.js` | People and monsters: walking, bodies and clothes, heads, eyes, hair, hands |
| `js/faces.js`, `js/photos.js`, `js/fabrics.js`, `js/materials.js` | Painted and photographed faces, cloth, materials |
| `js/surfaces.js`, `js/stone.js`, `js/masonry.js` | Relief and photographed surfaces of walls and floors, stains |
| `js/detail.js`, `js/scatter.js` | Mouldings and hardware; thousands of small things on the floor |
| `js/sun.js`, `js/air.js` | Golden hour; smoke, dust and wind |
| `js/lens.js` | Everything between the scene and the screen, and the five graphics levels (`G.LEVELS`) |
| `js/wreck.js` | Blood, footprints, breakable objects and lamps |
| `js/voices.js`, `js/audio.js` | Every sound, computed live; its place and echo in the hall |
| `js/souls.js` | Voices as drifting light |
| `vendor/three.min.js` | Three.js r159 (MIT) |

Graphics can be set to Auto, Low, Medium, High, Ultra or Cinematic on the title and pause screens. Auto never goes above High and steps down if the game runs slowly.

Speeds and timing windows are in `setupStop` in `js/game.js`; the mix of stops is in `planRide`.

The idea of a one-button elevator ride with disguised passengers comes from *The Last Elevator* by Hirako. The code, art, sound, characters and writing here are original.

Faces, cloth, walls, floors and blood were generated with Magnific; the people in them do not exist. `VERSIONS.md` lists every saved version and how to go back to one. `AUDIT.md` has the graphics audit and measurements.
