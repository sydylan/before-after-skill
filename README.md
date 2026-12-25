# before-after-skill

A [Claude Code](https://claude.com/claude-code) skill that shows you every visible change as one picture: the real screen before, the real screen after, and red circles on what changed.

![A made-up shop's cart, before and after. Red circles mark the shipping line, the total and the button.](images/example.png)

*A made-up shop. Shipping used to show up on the next page. Now it's in the cart.*

Claude changes a button and tells you about it in four paragraphs. You read them twice and still can't picture it. With this skill it takes both screenshots, circles the difference and gives you the short version.

## Install

You need Claude Code, Python 3.8 or later, and [Pillow](https://pypi.org/project/pillow/).

```bash
git clone https://github.com/sydylan/before-after-skill.git ~/.claude/skills/before-after
```

```bash
python3 -m pip install pillow
```

Start a new Claude Code session. There is nothing to set up.

## Use

Claude should use it by itself whenever it changes something you can see. You can also ask:

- "Show me the before and after."
- "Circle what changed."
- "Go through my open pull requests one at a time and show me each one."

## What you get each time

1. The picture.
2. One line on what changes, then "now" and "after" in a sentence each.
3. Where to see it yourself.
4. The trade-off, and whether Claude thinks it's worth it.

## What it's careful about

- **Real screenshots only.** No mock-ups, and no picture of a different page standing in for the right one.
- **A fair match.** Same page, same account, same window size, fully loaded.
- **Few circles.** Only what changed, five at most.
- **Nothing private.** Claude is told to use made-up accounts, not real customers.

Claude takes the screenshots with whatever browser tool your session has. The skill doesn't include one.

## The script on its own

```bash
python3 ~/.claude/skills/before-after/scripts/before_after.py find before.png after.png
```

`find` lists the areas that differ. `make` draws the picture:

```bash
python3 ~/.claude/skills/before-after/scripts/before_after.py make before.png after.png --out out.png --circle 300,200,100,40
```

It can crop, zoom and mark each side on its own (`make --help`). It never goes online. It stops if a circle would fall outside the picture, or if nothing is circled.

## Tests

```bash
python3 -m unittest discover tests
```

They run on macOS, Linux and Windows for every change.

## License

MIT
