# The words, and how to put a scene into the code

## What to say

A person who sees one of these screens wanted something else. Say what is going on in eight words or fewer, then give them the next step. Use the words of the app: "No recipes yet", not "No data". Write in the language of the app.

| Screen | Say | Not | Button |
|---|---|---|---|
| `empty` | No recipes yet | No data available | Add a recipe |
| `search` | Nothing for "quinoa" | 0 results returned | Clear search |
| `loading` | Getting your recipes | Loading... Please wait | none |
| `error` | We could not load your recipes | Error 500: fetch failed | Try again |
| `offline` | You are offline | Network error | Try again |
| `notfound` | This page is not here | 404 Not Found | Go home |
| `done` | All done for today | 0 tasks remaining | none, or what comes next |

- A second, smaller line only if it helps: what will be here later, what to try, whether their data is safe.
- Say what they typed. "Nothing for "quinoa"" tells them more than "No results".
- Never blame them, no "Oops", no jokes about their lost work, no exclamation marks when something broke.
- The button says what happens: "Clear search", not "OK".

## Sizes

The scene is 240 by 136. That is right for a page, and for a card or a list that is wider than 400 px. In a narrow column, a side panel or a dropdown make it smaller: `width="160" height="91"`. Below 120 it is too small: keep the plain text there. Leave air around it, about 24 px, and put it in the middle of the empty space.

The scene is decoration and hidden from screen readers. So the sentence has to be real text next to it, never part of a picture. For something that appears by itself, add `role="status"`, and `role="alert"` when it is an error.

## React

```jsx
if (recipes.length === 0) {
  return (
    <div className="flex flex-col items-center py-16 text-center">
      <EmptyScene />
      <h2 className="mt-4 text-lg font-semibold">No recipes yet</h2>
      <p className="mt-1 text-gray-500">The ones you save will be here.</p>
      <button className="btn btn-primary mt-5" onClick={openEditor}>Add a recipe</button>
    </div>
  )
}
```

The class names are only an example: use the ones of the project. It takes `className` and every other property of an `<svg>`. In Next.js it works in server components too.

If the project has a component for this already, such as `EmptyState`, put the scene in there and give it the kind. Then every screen that uses it has one.

**404.** React Router: `<Route path="*" element={<NotFound />} />` as the last route. Next.js: `app/not-found.tsx`. **Errors.** Next.js: `app/error.tsx`, its `reset` is the button.

## Vue

```vue
<div v-if="!recipes.length" class="empty">
  <EmptyScene />
  <h2>No recipes yet</h2>
  <button class="btn" @click="openEditor">Add a recipe</button>
</div>
```

In `<script setup>` the import is enough. Without it, add the scene to `components: { }`. **404.** Vue Router: `{ path: '/:pathMatch(.*)*', component: NotFound }`. Nuxt: `error.vue`.

## Svelte

```svelte
{#each recipes as recipe}
  <Recipe {recipe} />
{:else}
  <EmptyScene />
  <h2>No recipes yet</h2>
  <button onclick={openEditor}>Add a recipe</button>
{/each}
```

Svelte 4 writes `on:click`. **404 and errors.** SvelteKit: `src/routes/+error.svelte`, and `page.status` says which one it is.

## HTML and plain JavaScript

```html
<div id="empty" class="empty" hidden>
  <img src="blankling/empty.svg" width="240" height="136" alt="">
  <h2>No recipes yet</h2>
  <button id="first-recipe">Add a recipe</button>
</div>
```

The files play by themselves in an `<img>`. If the script builds the page with `innerHTML`, put the same lines there, and connect the button afterwards. The path is counted from the page, not from the script. **404.** GitHub Pages, Netlify and Cloudflare Pages show `404.html` for a wrong address. Start its paths with `/`, or a folder in the address breaks them.

## Any other framework

`draw ... --as svg` writes plain `.svg` files. Use them in an `<img>` as above. This is also the way out when a page forbids inline styles (a strict Content-Security-Policy). React Native cannot play them.

## Loading

Only for a whole screen or a large part of it, and only when it often takes longer than a second. The scene waits 0.4 seconds before it appears, so that a quick answer never shows it. Not in a button, not for the next page of a list, and not where a skeleton is.

## Offline

Browsers know it: `navigator.onLine`, and the events `online` and `offline` on `window`. The simplest good way: where a request fails, show `offline` if `navigator.onLine` is false, else `error`.

## Dark mode, less motion

Nothing to do. The colours are chosen to work on light and on dark pages, so the same file fits both. For people who turned motion off it stands still. After a minute and a half everybody sits down and rests; only `loading` goes on.
