# Recipe Box: handoff for Claude Code

Attach with this file: `recipe-box-sync.html` (the current app) and the backup file (`recipe-box-backup-YYYY-MM-DD.json`, from More > Backup / restore).

## Goal
Move the app from a Claude artifact (one HTML page with Claude's built-in database) to a standalone web app hosted on GitHub Pages, so it opens full-screen from the iPhone Home Screen with no Claude bar. Used by two people (the owner and his wife). **No Anthropic API and no paid services**, so the whole app is free to run.

## Decisions already made
- Host: GitHub Pages (public repo is fine, but never commit secret keys).
- Sync and sign-in: Firebase (free tier). Auth: Google sign-in. Database: Firestore.
- Remove every Claude/AI feature (they only work inside Claude and would need a paid API key).
- Keep everything else, same look and behaviour.
- Add PWA basics: manifest, app icon, apple-touch-icon, status bar meta, "Add to Home Screen" friendly.
- Restore must read the app's own backup file (format below).

## Data model (currently Claude artifact `db`)
Shared between both users:
- `recipes` docs: title, servings, ing (text, one per line, heading lines end with a colon, `[[Recipe Name]]` links another recipe), method (text), src, img (small JPEG/SVG data URL), nut (saved nutrition estimate), t
- `extras` (manual shopping items: text), `checks` (ticked item ids), `pantry` (id = normalised ingredient key; n, u, has, q), `hidden` (hidden recipe-derived list items), `lists` (saved shopping lists: name, items), `settings/usuals`, `settings/cats` (category overrides map)
- `plan` (old week plan, no longer used; safe to drop)

Private per user (path `data/users/<uid>`; in Firestore use `users/{uid}/...` with rules so only that user can read/write):
- docs distinguished by field `k`: `e` diary entry (date YYYY-MM-DD, meal b/ms/l/as/d/ds, name, brand, qty, kcal, c, f, p, rid?, t), `food` (name, brand, ref amount, unit, kcal, c, f, p), `meal` (name, items[]), plus single docs `targets` (active, sets cut/maint/bulk each {kcal,c,f,p as % split}) and `prefs` (start screen)
- Browser-local only: remembered recipe scale (`rbscale`), start screen fallback (`rbstart`)

## Backup file format (version 2)
`{app:'recipe-box', version:2, exported, recipes[], pantry[], extras[], lists[], settings:{usuals,cats}, diary:{foods[], meals[], entries[], targets, prefs}}`. Each item carries its old `id`. Restore skips anything already present. An older format (plain array of recipes) must still restore.

## Features to keep (all in the current file)
- Recipes: A-Z list with photo, search, add via type-in / paste text / website / Paprika export (.paprikarecipes, a zip of gzipped JSON). Recipe screen: Ingredients and Instructions (side by side on iPad/PC, scroll independently), scale buttons and custom multiplier (scales ingredient amounts, g/kg/ml/l in the method, and brackets), timers from times in the method, `[[recipe]]` links, bold headings, swipe left to delete, add to shopping list picker, log to diary.
- Shop: aisle categories (keyword matcher + user overrides by long-press), merge duplicates, tap row to tick, Purchased section, swipe/x to remove, long-press to edit, + menu (add recipe, add saved list), ticking moves to Pantry.
- Pantry: same categories, long-press to recategorise, "Used up".
- Diary: totals vs targets, day strip, six meals with swipe-right to copy yesterday, meal detail view, add food (Foods, Meals, Recipe, Quick add), tap an entry to change its amount, save as meal (choose items), saved foods with manufacturer, any unit (g, ml, egg...), 100 g / 1 g toggle, kJ input.
- More: start screen, three target plans, saved foods page, saved lists, usual ingredients, backup/restore.
- Mobile layout: bottom tab bar, search/add bar above it, iOS-style.

## Remove / replace
- Remove: Estimate nutrition, Estimate with Claude (quick add), Scan nutrition label, Paste a recipe splitter (AI), Draw with Claude, AI fallback in "From a website", the nutrition note on recipes. Remove the "Usual ingredients" card (only fed the AI), or keep it as a plain note.
- Recipe nutrition without AI (planned next): estimate from the user's saved foods. Match each ingredient line to a saved food (user maps once, remembered), convert amounts, sum. Use weights in brackets when given; allow per-food conversions like 1 cup = 125 g; flag missing ingredients.
- Website import without AI: needs a tiny serverless function (Cloudflare Worker or Netlify Function) to fetch the page, then read its JSON-LD `Recipe` data. Do this after the base move.

## Known problems to re-test once it runs on its own address
- iPhone keyboard: the tab bar should be hidden behind the keyboard while typing in the bottom search/add bar, and the page should not shift. Several workarounds exist in `fit()`, `#app`, `#sc`, `#bar`, `#nav`; simplify or remove them if iOS behaves normally outside Claude.
- Paste-photo button (clipboard API) was blocked inside Claude; long-press paste works.
- The artifact code assumes `claude.use('db')`; replace with Firebase calls behind a thin wrapper so UI code barely changes.

## First steps for Claude Code
1. Create the repo structure: `index.html`, `manifest.webmanifest`, icons, a small `db.js` wrapper.
2. Replace the `claude.use(...)` calls with Firebase Auth + Firestore (sign-in screen, Firestore rules for the private subtree).
3. Remove the AI features above.
4. Test in a browser, then commit and push; enable GitHub Pages.
5. Restore the backup file in the new app and compare counts.
