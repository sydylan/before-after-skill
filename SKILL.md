---
name: before-after
description: Show any change people can see as one picture, the real screen before and the real screen after, with red circles on exactly what changed. Use it every time a visible change is built, proposed, reviewed or about to be merged, without being asked. That covers a pull request, a design or wording fix, a page, a button, an email, a slide or an app screen. Use it too when the user says "show me", "before and after", "what changed", "circle it", "I don't get it" or "where is that" about something visual. Not for changes nobody can see, such as security, speed or database work, where a plain sentence is better.
---

# Before and after

People decide about a visible change by looking at it. A diff or a paragraph makes them imagine it. So let the picture do the explaining and keep the words short.

## 1. Take two real screenshots

- **Before** is what people see today: the live site when it's public, else a local copy of the main branch.
- **After** is the same screen with the change in it. Run the branch locally if it isn't live.
- Never draw one, and never use a picture of a different page as a stand-in. The reader will go looking for what they saw and not find it.
- Keep everything else equal: same page, account, window size, theme and sample data. A page caught while still loading shows differences that aren't real, so wait for it to settle.
- If only some people see the screen (a free plan, a new account, phones), use a made-up account of that kind, and say why the reader may not see it on their own.
- Look at both before sending. If something else differs, such as an image missing on the local copy, retake it or crop it out.
- Keep private things out of the picture: real customers' names, emails and balances, addresses, keys.

Any screenshot tool works. Use the one the session or the project already has.

## 2. Make one picture with circles

The script is `scripts/before_after.py`, next to this file. It needs Python 3.8+ and Pillow.

```bash
python3 scripts/before_after.py find before.png after.png     # lists the areas that differ, as x,y,w,h
python3 scripts/before_after.py make before.png after.png --out out.png \
  --crop 240,150,1200,300 --circle 250,276,640,56             # numbers are pixels in the full screenshot
```

- `--circle` marks the same spot on both. When the thing moved, use `--circle-before` and `--circle-after`. Each can be repeated.
- `--crop-after` when the page shifted, so the two halves line up.
- `--zoom 3` for small changes. Tell the reader it's zoomed in.
- `--stack` puts them one above the other, `--side` next to each other. By default it picks.
- Something removed is circled in Before only; something added, in After only.
- Circle only what changed, five at most. Circles on everything point at nothing.

Open the result and check that each circle sits around the thing, without cutting through the words.

## 3. Show it, then explain

Show the picture in the chat itself if the session can send images; otherwise save it in the project and link it. Then, in this order and in everyday words:

1. **One line:** what changes.
2. **Now** and **After**, a sentence each, pointing at the circles.
3. **Where to see it:** the exact link, or why they can't.
4. **The trade-off**, if there is one.
5. **Net positive or negative**, in your judgment.
6. What to do next, if anything.

If they say "what?" or "explain", cut it to one line. Don't add more.

One change per picture. For several, go one at a time and wait for an answer.

## No screen to show

For a change nobody can see, say so in one plain sentence with an example of what happened before and what happens now. Don't make a picture just to have one.
