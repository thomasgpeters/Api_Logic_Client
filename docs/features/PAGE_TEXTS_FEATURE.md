# Page Texts - a section's header and footer; labels and paragraphs on a page

Author, 2026-12-08: "A section on a page needs a Header and footer. Header typically will be a Label and footer will
typically be caption text. We also need to be able to add static label and paragraph to a page that behaves
independent of other sections." Then: "initial placement is on the sheet, but user will later be able to see a mockup
of a page with handles on the sections and other elements in the designer, with ability to affect changes in that page
designer mockup. E.g., Fonts, text attributes, positioning."

## What the user sees

- **In the designer (Professional, Pages):**
  - A part's details (Add Entity…, Change Entity…, Page Details… of a part) have **Header** (placeholder: the title
    the card gets today, "Orders Details" / "Orders List") and **Footer** (a caption).
  - **Add Text…** (a button beside Add Entity…, and in the canvas's right-click menu) adds a text block to the page
    picked: **Style** Label or Paragraph, **Position** (Top of the page, After Orders, After Order Details, …; by
    default under the part picked) and the **Text** (a paragraph may have several lines: Option-Return).
  - On the canvas a page's card lists its text blocks among its parts, in order ("T  Label · Order Entry"); click one
    to pick it, double-click (or right-click, **Edit Text…**) to change it, right-click **Remove Text**.
  - The card's line for a part says `, header "…"` and `, footer` when it has them.
- **In the generated app:**
  - A part's header replaces its card's title; its footer is a caption at the card's foot (11 points, the secondary
    colour), inside the card, so it moves with the divider and hides with the card. A List with detail has the header
    on its first card and the footer on its last.
  - A **Label** is one line in the title's size and colour, bold; a **Paragraph** wraps to the page's width in the
    body text. Each sits between the parts where it was placed and takes only its own height; the parts share the rest.

## The format (`Pages.json`)

- A part: `"header"` (≤ 80 characters), `"footer"` (≤ 160), and optional looks `"headerLook"`, `"footerLook"`.
- A page: `"texts": [ { "id": "t1", "style": "label" | "paragraph", "text": "…", "at": 0, "look": { … } } ]`.
  `at` is the number of parts above the block (0: the top; the number of parts: the foot). Blocks are kept apart from
  the parts so a part's number - which follows, links and Save use - never changes. Removing a part moves the blocks
  below it up one (`texts_after_part_removed`).
- A look: `font` (a font's name), `size` (8-48), `bold`, `italic`, `align` (left, center, right), `colour` (label,
  secondary, accent, title). The designer does not set looks yet (the mockup will); the check, the generator and the
  runtime already honour them.

## How it works

- Reference: `tools/pages_reference.py` - `page_rows`, `text_positions`, `new_text_id`, `add_text`,
  `texts_after_part_removed`, `check_look`, `check_texts`, `check_header_footer`, `part_cards`, `text_row_hit`.
- Studio: `Page Parts.incl` (`PagesTexts`, `PagesTextAt`, `PagesRows`: the page's parts and blocks in order, used by the
  canvas and the generator), `Pages Model.incl` (`PagesTextPositions`, `PagesNewTextId`, `PagesTextsAfterPartRemoved`,
  the checks), `Page Designer State.incl` (`gPagesText`, `PagesStateSetText`, `PagesStateRemoveText`),
  `Page Editor.incl` (`PageEditorTextBlock`, the Header / Footer fields), `Page Designer Canvas.incl` (text rows),
  `Page Designer.incl` (Add Text…, the menu).
- Generator: `App Generator.incl` - `AppTextCard` (tags 400000 + page × 100 + block), `AppPartCardTexts` (header and
  footer on the part's cards), `AppLookLiteral`.
- Runtime: `App Shell.incl` - `ShellTextBlock` (made and measured at the page's width), `ShellPlaceTextBlock`,
  `ShellCardFooter` (part tag + 700000), `ShellCardHeaderLook`, `ShellTextLook`.

## Decisions

- Blocks are not parts: no entity, no binding, no record; they never take a part's number.
- The footer is inside the card box (the box's tag + `_shellCardFooterOffset`), not a view of the page.
- A paragraph's height is measured at the page's width when the page is built; it does not re-wrap when the window is
  resized (backlog).
- Next: the page mockup - the page drawn as the app will show it, with handles on the sections and the text blocks:
  fonts, text attributes and positions changed there (the looks above are its format).

## Verification

- `tools/pages_reference.py --test`: the rows' order, positions, ids, the checks, the cards' header and footer, a part
  removed.
- `tools/check_app_pages.py`: a label and a paragraph (with a line break and quotes) on the designed page, a header
  with a look, footers on a List and a Form; the generated file lints.
- On a Mac: `docs/TEST_SCENARIOS.md` S-43 (header and footer) and S-44 (labels and paragraphs).
