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
| `js/figures.js` | The person builder, clothing, props, walking, monster parts |
| `js/faces.js` | Painted faces and clothes |
| `js/world.js` | Elevator, hallways, lights, film look, portraits |
| `js/audio.js` | All sound, made live with Web Audio |
| `js/game.js` | Rules, pacing, menus, results |
| `vendor/three.min.js` | Three.js r159 (MIT) |

Speeds and timing windows are in `setupStop` in `js/game.js`; the mix of stops is in `planRide`.

The idea of a one-button elevator ride with disguised passengers comes from *The Last Elevator* by Hirako. The code, art, sound, characters and writing here are original.
