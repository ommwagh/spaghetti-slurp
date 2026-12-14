# 🍝 Spaghetti Slurp

Snake... but you're a **noodle**! Slurp meatballs and dive into the sauce.

A free HTML5 game for kids aged 5–10. The whole game is **one `index.html` file**:

- no libraries or game engine
- no images or sound files (everything is drawn and played by code)
- no ads, no tracking and no data collection
- works offline on phones, tablets and computers

**▶ Play online:** https://ommwagh.github.io/spaghetti-slurp/

<p align="center"><img src="screenshots/title.png" width="260" alt="Spaghetti Slurp title screen"> <img src="screenshots/play.png" width="260" alt="Spaghetti Slurp play screen"></p>

## How to play
Steer a hungry spaghetti noodle around the tablecloth. Slurp meatballs to grow longer. When the meter is full, a **sauce pot** appears: dive in to finish the level.

- 🟡 Golden meatballs are worth 3 points
- 🧂 Salt and pepper shakers get in the way from level 2
- 🪢 Cross over yourself and you tie a **knot**: tap 4 times to wiggle free. You have 3 hearts.

**Controls:** Phone: hold and drag your finger and the noodle follows it. Computer: move the mouse, or use the arrow keys / `WASD`. Press `M` to mute.

Your best score and your mute setting are saved on your own device.

## Run it yourself
Download this repo and double-click `index.html`. That's it. You don't need a server or to install anything.

## Put it on itch.io
1. On itch.io, choose **Upload new project**. Set **Kind of project** to `HTML` and **Pricing** to `No payments`.
2. Zip **just the `index.html` file** (not the folder), upload the ZIP, and tick **"This file will be played in the browser"**.
3. Embed options: set the viewport to **400 × 700**, tick **Mobile friendly** (Portrait), and tick **Fullscreen button**.
4. Use `screenshots/cover.png` (630 × 500) as the cover image, and add the other screenshots.

Store page text you can paste in:
- **Short description:** Snake... but you're a noodle! Slurp meatballs and dive into the sauce.
- **Genre:** Action
- **Tags:** snake, casual, kids, family-friendly, funny, food, mobile, arcade
- **Description:**

> You're a hungry spaghetti noodle! Slurp up meatballs to grow longer, then dive into the bubbling sauce pot to finish the level. Golden meatballs are worth extra. Careful: if you cross over yourself you get tied in a KNOT. Tap tap tap to wiggle free!
>
> Controls: phone: hold and drag your finger. Computer: move the mouse or use the arrow keys.
> Made for kids aged 5-10. Free, with no ads and no tracking.

## Tests
Automated play-tests run in a real browser (Chromium with Playwright). **17 checks pass with zero console errors.** In these tests, a bot played to level 3, and the tests also checked noodle growth, the sauce pot, salt shakers, knots and wiggling free, game over, arrow keys, and real finger dragging on a phone.

```bash
pip install playwright
python -m playwright install chromium
python tests/test_game.py
```

## Licence
[MIT](LICENSE) © 2026 Om Wagh
