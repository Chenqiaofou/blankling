---
name: blankling
description: Fill the empty screens of an app. "No data", "No results", "Loading...", "Something went wrong", offline, 404 and all-done screens each become a small animated scene with the same little character, in the colours of the project, with one friendly sentence and a button that works, wired into the React, Vue, Svelte or HTML code. Use when someone says "fill my empty screens", asks for an empty state, a 404 page, or a loading, error, offline or no-results screen, or says that an app looks bare or unfinished when there is nothing in it.
license: MIT
compatibility: Python 3.9 or newer, standard library only. Chrome, Chromium or Edge for looking at the result.
metadata:
  version: "0.1.1"
---

# blankling

A script finds the empty screens and draws the scenes. You choose, write the words, and connect them. **Do not draw the character yourself**, and do not change the drawings by hand: the script keeps it the same on every screen.

`SKILL` below means the folder this file is in. Write its full path instead. Run the commands from the folder of the app, in any shell. **On Windows write `python` instead of `python3`** (or `py -3`). Nothing needs to be installed. If there is no Python 3.9 or newer, tell the user and stop: do not install it without asking.

**Every command ends with a suggested next step**, with the paths filled in for this machine. Follow it. What the user says comes first. No questions are needed: decide, do it, and say what you did.

## 1. Find them

```bash
python3 "SKILL/scripts/blankling.py" scan
```

It lists every empty screen with its file, line, kind and words, and what is not there at all. It also reads the colour, the corners and what the app is about. It reads line by line, so **open each place yourself**, and look for what it missed: lists, searches, data from the network, the last page of a flow.

Leave out:
- what is too small for a picture: a button, a form field, a line in a menu, a badge, a table cell;
- skeletons. Grey shapes in the place of the real things are better than a scene there;
- a mistake in a form: "wrong password" belongs next to the field.

What is "not there at all" is worth adding when people will really see it: a list that starts empty, a wrong address, a request that can fail. Add as little code as that needs.

Look out for screens that say the wrong thing: a request fails and the screen says "nothing found", or a filter hides everything and it says "you have none yet". The other way round too: nobody has typed anything, there is simply nothing yet, and it says "no match". Give each its own scene and its own words.

## 2. Draw

```bash
python3 "SKILL/scripts/blankling.py" draw empty search error notfound --prop pan
```

Only the scenes this app needs: `empty` `search` `loading` `error` `offline` `notfound` `done`. **Choose the prop** the way a person would: a pan for recipes, a plant for habits. The colour should be the one of this app's main button. If the script took another one, say `--colour "#E5484D"`. The files are written the way this project writes its components.

## 3. Put them in

Read `SKILL/references/screens.md`: what to say on each screen, and an example for React, Vue, Svelte and HTML. In short:

- The scene, **one short sentence**, and **one button that works**, in the middle of the space that is empty. `loading` has no button, and `done` needs none.
- Use what is there: the project's own button, classes, spacing, language and way of translating. No new package. No new styles if there are classes that fit.
- Connect the button to a function that exists already. If nothing fits, use a link or `location.reload()`. Never a button that does nothing.
- Change the empty screens and nothing else.

## 4. Check, and look

```bash
python3 "SKILL/scripts/blankling.py" check
```

It finds scenes that nobody uses, missing words and buttons, buttons that do nothing and text that does not fit on a small phone, and says how to fix each one. Then **open the picture it names and look at every row**. Build the app, or run its tests or its linter, the way the project does it. If you have a browser, open one of the screens for real. If the app cannot run here, say so instead.

Go on until you would be glad to land on these screens yourself. Never say you looked when you did not.

## 5. Tell the user

Short: which screens have a scene now, which places you left alone and why, what you could not try, and that the new files belong to the project. Say that one sentence changes it: "give it a cup instead of the pan".

To change something later, run `draw` again with the same scenes and another `--prop`, `--colour` or `--radius`. The other scenes follow, so that the character stays the same.
