# CLAUDE.md

Working notes for this repository. Read this before touching UI code.

## What this is

A Django app for recording medical equipment technical specifications used in
tenders. One long form per specification, a read-only detail view, an Excel
export, version history and drafts. Internal tool, no public marketing surface,
no anonymous users.

Stack: Django 6, SQLite (dev), vanilla JavaScript, Tailwind CSS v4 compiled to a
static file. No frontend framework, no Bootstrap, no jQuery, no icon library.

## Running it

```bash
venv/Scripts/python.exe manage.py runserver     # app
npm run build:css                               # rebuild the stylesheet once
npm run watch:css                               # rebuild on change while working
venv/Scripts/python.exe manage.py test specs    # regression tests
```

`static/css/app.css` is generated. Never edit it by hand. Edit
`static/css/src/app.css` and rebuild. The compiled file is committed so the app
runs without Node installed.

Tailwind scans `templates/` and `static/js/` for class names (configured with
`@source` in the CSS source). A class that exists only in a Python string or a
database value will not be generated.

---

## Design guardrails (hard rules)

These are bans. Do not add any of the following, and remove them on sight.
They apply to every page, partial, JS-generated element and future feature.

### Colour and surface

- No harsh gradients. Flat fills only.
- No rainbow or multi-hue colouring.
- No neon or saturated fluorescent colours.
- No basic pastel palettes.
- No purple-and-black scheme.
- No pure white (`#fff`) backgrounds. The page uses warm stone tones.
- No radial orbs, glows or blurred colour blobs.
- No dot grids or patterned backdrops.
- No liquid glass, frosted glass or backdrop blur.
- No drop shadows of any kind. Depth comes from 1px borders and tone shifts.
- No coloured left stripes on cards, rows, alerts or inputs. State is shown with
  a full border plus a light tint plus a text badge.

### Shape and motion

- No soft corner radius. Everything is square (`--radius-*` are all `0`).
- No hover animations, transitions on hover, lifts, scale or glow effects.
  Hover may change colour instantly.
- No animated arrows or moving decorative elements. The only transitions in the
  codebase are the comparison panel slide and its resize handle.

### Iconography and type

- No emojis anywhere, including button labels, flash messages, Excel cell text
  and `console.log`. (Emoji in `print()` crashed the dev server on Windows
  cp1252 consoles, so this one is load-bearing.)
- No Lucide icons, no sparkle icons, no icon libraries at all. Use words. If a
  glyph is unavoidable, hand-write an inline SVG.
- No checkmark bullets.
- No em dashes in UI copy, templates, comments or commit messages.
- No Inter, Geist or Space Grotesk. Type is the system sans stack for prose and
  the system mono stack for labels, IDs, buttons and metadata.

### Layout and content patterns

- No bento grids.
- No three-feature-card rows.
- No three-tier pricing blocks.
- No testimonials, fake or real.
- No terminal-window mockups.
- No "it's not X, it's Y" copy.
- No skeleton loaders. Pages render server-side, so show real content or a
  written empty state.
- No fabricated product demos, marketing screenshots or invented sample data
  presented as real records.
- No terms of service page.
- No privacy policy page.

The last five are phrased as absences because they describe things this app
should not grow. The reading is: do not add landing-page furniture to an
internal tool. Say so if a different reading was intended.

### What to do instead

Borders over shadows. Square over rounded. Mono uppercase micro-labels over
icons. Tinted plates with full outlines over accent stripes. Written empty
states over spinners and placeholders. Section numbers (`01`, `02`) over
decorative dividers.

---

## Design system

Tokens live in the `@theme` block of `static/css/src/app.css`. Use the token
names, never raw hex values, in templates or new CSS.

| Token | Use |
| --- | --- |
| `--color-paper` | page background, input fills |
| `--color-surface` | panels, bars |
| `--color-surface-sunk` | nested blocks, table headers |
| `--color-line` / `--color-line-strong` | hairlines and control borders |
| `--color-ink` / `--color-ink-soft` / `--color-muted` | text |
| `--color-accent` (deep pine) | primary actions, focus, active nav |
| `--color-required` / `--color-preferred` / `--color-neutral` | priority states |
| `--color-danger` | destructive actions and errors |

Component classes are defined in `@layer components` in the same file. Prefer
them over long utility strings for anything repeated:

- Layout: `.shell`, `.app-bar`, `.page-head`, `.page-title`, `.kicker`, `.lede`
- Panels: `.panel`, `.form-section`, `.detail-section`, `.section-title`,
  `.subsection-title`
- Controls: `.f-label`, `.f-input`, `.f-select`, `.f-select--mini`,
  `.f-textarea`, `.f-field`, `.f-grid`, `.f-req`, `.toggle`
- Buttons: `.btn` with `.btn--primary`, `.btn--quiet`, `.btn--danger`,
  `.btn--sm`, `.btn--lg`
- Status: `.badge`, `.priority-badge`, `.notice` (`--success`, `--error`,
  `--warning`, `--info`)
- Data: `.data-table`, `.detail-row`, `.detail-label`, `.detail-value`
- Repeatables: `.custom-field-item`, `.field-row`, `.field-row--split`,
  `.field-row__actions`
- Hierarchy: `.component-block`, `.subcomponent-block`,
  `.sub-subcomponent-block` and their `-item` read-only counterparts

Tailwind utilities are fine for one-off spacing and flex or grid work.

### Templates

`templates/base.html` owns the shell (head, top bar, footer, `ui.js`). Every
page extends it. Blocks: `title`, `extra_css`, `content`, `body_end`.

Shared partials:

- `partials/messages.html` renders Django messages as dismissible notices
- `partials/priority_field.html` renders one field plus its priority selector
- `partials/toggle_field.html` renders a checkbox that reveals one such field
- `partials/detail_row.html` renders one read-only row
- `partials/comparison_panel.html` renders the slide-out comparison table

Add fields through the partials rather than hand-rolling markup, so the priority
selector naming stays consistent.

### JavaScript

Three files, no bundler, no modules:

- `ui.js` (loaded on every page): notice dismissal, modal open and close, toast.
  It replaces the Bootstrap JS the app used to depend on. Use
  `window.openModal(id)` and `window.closeModal(id)`.
- `spec_form.js`: dynamic field rows, component hierarchy, section toggles,
  priority colour coding, serialisation into hidden inputs on submit.
- `comparison_panel.js`: the comparison table panel.

Markup generated in JS must use the same component classes as the templates.

---

## Functionality invariants (do not break)

The form is wired together by string matching between templates, JS and views.
Renaming any of the following breaks saving silently:

1. Every `name="..."` on the form. `views.py` reads `request.POST` by literal
   key. Priority selectors must stay `priority_<field_name>`, because the view
   builds `field_priorities` by stripping that prefix.
2. Element ids used by `spec_form.js`: the `*Toggle`, `*Block` and `*Input`
   triples, the `*Container` and `add*` pairs, `backToListBtn`, `submitBtn`,
   `saveDraftBtn`, `unsavedChangesModal`, `leaveWithoutSaving`, `saveAndLeave`.
3. Class hooks used for serialisation: `.custom-field-item`, `.priority-field`,
   `.priority-selector`, `.component-block`, `.subcomponents-container`,
   `.component-name`, `.component-description` and their sub-level variants.
4. `.optional-field` and `.optional-section` must stay `display: none` by
   default. Visibility is driven by inline styles set in the template and by JS.
5. The JSON payload names posted as hidden inputs: `custom_fields`,
   `clinical_applications`, `accessories_required`, `startup_consumables`,
   `components_data`, `medical_gases`, `comparison_table_data`, `is_draft`.

`specs/tests.py` asserts 1, 2 and 3 against the rendered HTML and round-trips a
full create, edit, draft, export, history and delete cycle. Run it after any
template or view change.

---

## Conventions

- Keep views free of presentation logic. Formatting belongs in templates or the
  `spec_filters` template tag library.
- No new runtime dependencies without a reason. The app ships CSS and JS as
  static files and has no build step for JS.
- Server logs stay ASCII.
- Match the surrounding code. It is plain and procedural on purpose.
