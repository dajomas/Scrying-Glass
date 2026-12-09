# Monster lookup providers

Scrying Glass can take monster statistics, images and statblocks from three public sources. None of
their data is bundled; use it only where its licence allows.

| Provider | What is used | Configuration |
|---|---|---|
| D&D Beyond | Public monster pages (no account, paywalled monsters are not offered): statistics, book, image, statblock | `display.dndbeyond_image_lookup` |
| 5e.tools | The bestiary JSON of the configured books, tokens as images, statblocks | `display.fivetools_fallback`, `fivetools_sources`, `fivetools_data_base_url`, `fivetools_image_base_url` |
| Open5e | The v2 API across all documents, statistics, statblocks and the few available images | `display.open5e_lookup`, `open5e_base_url` |

## Provider switches

A superadmin can switch each provider on or off under **Monster lookup providers** on the User
management page. Saved switches override the three configuration keys for candidate lookup, image
lookup, Refresh from source and statblocks, for every admin. The lookup message and the help text
name only the enabled providers. With all three off, no lookup requests are made.

## Combined lookup

A lookup by species searches every enabled provider and keeps every distinct provider, book and
edition as its own candidate with its own statistics and signed source identity; values are never
merged across candidates. The lookup **fails closed**: when any enabled provider fails, or a configured
5e.tools book is missing from its index, no candidates are offered at all, so a partial result is
never shown as complete.

The exception is choosing an image only (Select image from sources): it shows the images of the
providers that answered and names the ones that failed or timed out; statistics are never taken from
such a partial lookup.

Signed candidates bind the chosen values to the chosen source. A later manual edit, reset or another
selection clears that attribution; unsigned values are manual values.

## Mapping

- **Names** match after case and punctuation normalization.
- **AC** accepts numbers and AC objects; values that are only special text are not guessed.
- **HP** prefers a supported dice formula and otherwise the average. For Open5e the dice are used only
  when the formula reproduces the listed average.
- **Initiative bonus** comes from the source when it states one (an explicit 0 is kept); otherwise it
  is missing, not zero.
- **5e.tools** `_copy` entries without their own usable values are skipped for statistics (statblock
  preparation resolves them fully; see [Statblock pipeline](Statblock-Pipeline)).
- **Images** are remote URLs: D&D Beyond images, 5e.tools tokens (`tokenUrl`, or a generated WebP token
  path when `hasToken` is set) and Open5e illustrations (CC BY-NC 4.0). They are not downloaded or
  checked. D&D Beyond book metadata that is unavailable stays unavailable rather than guessed.

## 5e.tools sources

The default books are MM, XMM, PHB, XPHB, DMG and XDMG, in that order; the order is also the
presentation order. An explicit `fivetools_sources` list replaces them; `[]` disables 5e.tools data
requests. Entries from books that are not configured are never offered.

## Open5e

Open5e is searched by exact name across all v2 documents. Each returned creature is validated, because
the API silently ignores filters it does not support. Choices show the document, game system,
publisher and licence (OGL 1.0a, CC-BY-4.0 or CC0, depending on the document). No API key is needed.
`tools/check_open5e_live.py` checks the live API contract.

## Source catalog

The Source and Monster lists in Add monster use `/api/monsters/catalog/*`: the sources (each configured
5e.tools book and every Open5e document), the complete monster list of one source, and one monster's
signed candidate. D&D Beyond has no catalog (name search only). A list that cannot be loaded
completely is reported as unavailable.

## Fetching

JSON fetches are limited to 16 MB per file, use a five-second socket timeout and an in-process cache
of one hour with at most 32 entries; a restart clears it. 5e.tools source files are loaded one after
another, so more configured books make a first lookup slower. No credentials are sent to any
provider.
