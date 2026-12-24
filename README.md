<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/film-dark.svg"><img src="docs/film-light.svg" width="880" alt="blankling: you say one sentence to your agent, and the bare No data line in an app becomes a small animated scene with a sentence and a button that works. The same little character does the search, loading, error, offline, 404 and all-done screens, in the colours of each app"></picture></p>

<p align="center"><b>I fixed the bare “No data” screens that AI-built apps leave behind.</b> Each one gets a small animated scene, wired into your code.<br>English · <a href="README.zh-CN.md">中文</a></p>

Say one sentence to your coding agent. It finds the empty screens in your React, Vue, Svelte or HTML app, draws a scene for each, and adds a friendly sentence and a button that works.

## Start

**1.** In the folder of your app, run this and pick your agent in the list:

```bash
npx skills add chen256843-arch/blankling
```

**2.** Open your agent in the same folder and say:

> Fill my empty screens.

It answers with a list: which screens have a scene now, and which it left alone. If it does not know the skill, close it and open it again.

You need Python 3.9 or newer, and nothing else. With Chrome, Chromium or Edge on the machine, the agent can also look at the result.

<details><summary>Other ways to install</summary>

**Claude Code plugin**

```
/plugin marketplace add chen256843-arch/blankling
/plugin install blankling@blankling
```

**No Node, or an agent without skills?** Say this instead:

> Download https://github.com/chen256843-arch/blankling and copy its folder `skills/blankling` to `.agents/skills/blankling` here. Then follow the `SKILL.md` in it and fill my empty screens.

**For all your projects**: add `-g` to the first line.

</details>

## The seven screens

A blank page came alive. The folded corner is its ear: up when all is well, down when something broke.

<table>
<tr>
<td align="center"><img src="docs/scenes/empty.svg" width="200" alt="The character looks into an empty pan, a moth flies out, and it waves"><br><b>Nothing yet</b></td>
<td align="center"><img src="docs/scenes/search.svg" width="200" alt="It looks left and right through a magnifying glass, with one huge eye"><br><b>Nothing found</b></td>
<td align="center"><img src="docs/scenes/loading.svg" width="200" alt="It walks along with the pan on its head"><br><b>Loading</b></td>
<td align="center"><img src="docs/scenes/error.svg" width="200" alt="The pan is smoking, the ear hangs down, and it wears a plaster"><br><b>Something broke</b></td>
</tr>
<tr>
<td align="center"><img src="docs/scenes/offline.svg" width="200" alt="It holds a plug, and the cable is a little too short for the socket"><br><b>Offline</b></td>
<td align="center"><img src="docs/scenes/notfound.svg" width="200" alt="It looks out of a hole in the ground next to a 404 sign"><br><b>404</b></td>
<td align="center"><img src="docs/scenes/done.svg" width="200" alt="It sits next to the pan with a cup of tea"><br><b>All done</b></td>
<td align="center">One character,<br>all the way through.</td>
</tr>
</table>

## It takes your colours, your corners and your subject

<table>
<tr>
<td align="center"><img src="docs/scenes/look-music.svg" width="200" alt="Violet and very round, with headphones"><br>music, round corners</td>
<td align="center"><img src="docs/scenes/look-money.svg" width="200" alt="Amber, slim and crisp, with coins"><br>money, sharp corners</td>
<td align="center"><img src="docs/scenes/look-habits.svg" width="200" alt="Teal, with a plant"><br>habits</td>
</tr>
<tr>
<td align="center"><img src="docs/scenes/look-photos.svg" width="200" alt="Red, with a camera"><br>photos</td>
<td align="center"><img src="docs/scenes/look-code.svg" width="200" alt="Grey, with a terminal"><br>code, black and white</td>
<td align="center"><img src="docs/scenes/look-chat.svg" width="200" alt="Blue, with a speech bubble"><br>chat</td>
</tr>
</table>

The script reads them from your code: the colour of your buttons, the radius of your cards, and what the app is about. There are 27 things it can hold. Want another one? "Give it a cup instead."

## How is this different?

blankling does one narrow job from start to end: it reads the whole project, finds the empty screens, and fills them with a ready-made character.

| | What it is | Best for |
|---|---|---|
| **blankling** | a script that finds the empty screens, and seven scenes with one character that take your colours | an app that is finished except for these screens |
| [Ostraca](https://github.com/ahmedamr-r/ostraca) | an engine that draws any object you name as a small blueprint building, and animates it from state to state | a picture of your own object that follows live progress |
| [scenic](https://github.com/egebilge/scenic) | art direction for a whole product: footer, hero, empty states, 404, in one painted style | a landing page and a brand with its own world |
| [Spotkit](https://github.com/Devesh-Shirsath/spotkit) | abstract product illustrations from a description of a feature | explaining features |
| [ui-states](https://github.com/mrigankad/ui-states) | an audit of a screen for missing states, and specs for them | behaviour first, without pictures |

<sub>From each project's own README, December 2026.</sub>

The agent does not draw here. The scenes are finished templates, and a script fills in the colours, the shape and the thing it holds, so they come out the same whichever agent you use. If you want a style of your own, take one of the others.

## What ends up in your project

- **One small file per screen**, 3 to 6 KB, written the way your project writes its components: `.tsx`, `.jsx`, `.vue`, `.svelte`, or a plain `.svg`. No package, no library, nothing to load.
- **Light and dark** with the same file. The colours are chosen to work on both, so there is nothing to set up.
- **Quiet.** The movements are slow and small. After a minute and a half everybody sits down and rests, and your battery does too. Only `loading` goes on.
- **People who turned motion off** see a finished picture that stands still.
- **Real words.** The sentence is text next to the picture, so it can be translated, and a screen reader reads it.

## It checks its own work

After the agent has changed your code, the script looks at it and says what is wrong and how to fix it:

```
1 problem:
  x src/App.jsx:18: the button "Clear search" does nothing
    fix: connect it to what the app already does, or take it out
```

It finds scenes that nobody uses, missing buttons, words like "Error 500", and text that does not fit on a small phone. Then it makes one picture of every screen: light, dark and standing still. It leaves skeletons, buttons and form fields alone.

## Tried on

Three open source apps that it had not been made for, each by an agent that had never seen the project (Claude Haiku), with the one sentence above:

| | Scenes | Looked at |
|---|---|---|
| A recipe app in React | 5 places, one of them a 404 page that was missing | code compiled, app not started |
| A habit tracker in Vue | 2 places | code compiled, app not started |
| A finance page in plain HTML | 5 places | opened in Chrome, every new button pressed |

The React and the Vue app above have still not been started. To see the components run, there are three very small apps of our own, in React, Vue and Svelte 5, built with Vite. A script opened them in Chrome and clicked through them: loading, error, empty and search all moved, every button did its job, and with reduced motion switched on nothing moved.

For 0.1.1, two more agents that had never seen the project (Claude Haiku) each got the same small dog adoption app of ours, in React. Both filled every screen in one go, 8 places and 9, and a script pressed the buttons in Chrome. The first one left a screen that said "No dogs of this breed" when there were no dogs at all. The scan now points at that, and the second one got it right.

What the agents got wrong went back into the script. The components also go through the real compilers of React, Vue, Svelte 4 and Svelte 5. **Not tried yet**: Svelte 4 and SvelteKit in a browser, Next.js, Nuxt, and agents other than Claude.

## What it does not do

- React Native: it has no CSS, so the pictures cannot move there.
- Angular, Solid, Astro and others get plain `.svg` files, and the agent puts them in.
- It reads code line by line. A screen whose words come from a server or a translation file may be missed. The agent is told to look for those itself.

## Change it

Say it to your agent: "give it a cup instead", or "make it violet". That is all.

Or run it yourself, in the folder of your app. The skill is in `.claude/skills` if you chose Claude Code, and in `.agents/skills` for most others. On Windows, write `python`.

```bash
python3 .claude/skills/blankling/scripts/blankling.py draw empty error --prop cup --colour "#8B5CF6"
```

All scenes in a project follow, so the character stays the same everywhere.

MIT. The film at the top was made with [followshot](https://github.com/chen256843-arch/followshot).
