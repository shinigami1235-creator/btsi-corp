# Reviewing and improving a website

Notes from rebuilding btsi.com.ph, written down so the next site does not start
from nothing. Read this before touching a stylesheet.

The short version: **measure first**. Most of what was wrong with that site was
invisible to the eye and obvious to a script. Seventy-four pieces of text
failed the contrast minimum and every one of them looked fine.

## The order

1. **Look at the real site, at a real width, in a real browser.** Not a local
   copy and not a screenshot someone sent. A local build often cannot load the
   fonts or the photographs the live one uses.
2. **Run `audit.js` against it.** It reports what the eye cannot: contrast
   ratios, targets too small to tap, how many different text sizes and spacing
   values are in use, text that overflows, console errors.
3. **Decide what is worth fixing.** The audit reports everything. Some of it is
   a fault, some is a decision someone already made. Section 4 below separates
   them.
4. **Ask before anything that changes how the site looks.** A contrast fix is
   not a matter of taste. Redrawing the hero is. Confusing the two wastes a
   round.
5. **Fix, then measure again.** Same script, same widths, and compare the
   numbers rather than the impression.
6. **Verify what shipped, not what was built.** Section 6.

## What to measure

`audit.js` in this folder. Paste it into the browser console on any page, or
run it through Playwright with `sweep.py` for many pages and widths at once.

It reports six things:

| What | Why it matters |
|---|---|
| Contrast below the standard | 4.5 for body text, 3.0 for large. Usually traces back to one or two colour variables, so one edit fixes dozens of failures. |
| Targets under 24px | The accessibility minimum for anything tappable. Footer links and small dots fail it most. |
| How many distinct text sizes | Twenty-four sizes spanning three pixels means somebody kept inventing new ones. Nine is a scale. |
| How many distinct spacing values | Same argument, with a caveat in section 4. |
| Horizontal overflow | Something is wider than the screen. Invisible until you hit the width where it happens. |
| Console errors and heading count | A broken script or a page with two h1 elements or none. |

## Sweep widths, do not spot-check two

The worst bug on that site sat between about 861 and 1200 pixels: the
navigation overflowed by up to 39px. Earlier testing at 1440 and 390 missed it
completely, because those are the two widths everybody tests.

`sweep.py` runs ten widths from 360 to 1920 across as many pages as you give
it. A fault that only exists between two breakpoints is the normal kind.

## Which findings are real

The audit cannot tell a fault from a decision, so the calls worth knowing in
advance are below.

**Always fix.** Contrast below the minimum. Targets under 24px. Horizontal
overflow. A console error. Two h1 elements on a page, or none.

**Usually fix.** Text sizes a fraction of a pixel apart doing the same job.
Those are accidents. Collapsing them onto a named scale is invisible on any one
element and stops the next person inventing a twenty-fifth size.

**Think first.** Spacing off a 4px grid. On that site 30 of 40 values were off
the grid across 109 declarations. Snapping all of them would have shifted
layout the owner had already approved, so only the values a single pixel apart
were merged. A cleanup that moves everything is a redesign wearing a cleanup's
clothes.

**Leave alone.** Anything the brief chose on purpose. The site had an eyebrow
label above the hero heading, which one design guide bans outright. It stayed,
because the label carries the founding year and the on-air dot that the whole
identity is built on.

## The faults that keep turning up

Every one of these was present on that site and none was visible in a
screenshot.

- **One colour variable causing dozens of failures.** Secondary text grey, set
  once, used everywhere, a fraction under the minimum on every surface. Fix the
  variable and the count goes to zero.
- **A colour doing two jobs that pull opposite ways.** The same blue was text
  on a dark page and a fill under white text on a hover. Light enough to read
  on black is too light for white to sit on. It has to be two values.
- **Hover states that stick on a phone.** A tap counts as a hover, so a tapped
  card stays lit until something else is tapped. Every hover rule belongs
  inside `@media (hover: hover) and (pointer: fine)`.
- **Nothing responds to a press.** No `:active` state anywhere, so the page
  never acknowledges a tap. `transform: scale(.97)` over about 120ms on buttons
  and small controls, and about `.99` on anything full width, since a wide row
  scaled by three per cent looks broken rather than pressed.
- **Animating a layout property.** `padding`, `width`, `height` and `max-height`
  force a relayout on every frame. Use `transform` for movement and
  `grid-template-rows: 0fr` to `1fr` for an accordion. A guessed `max-height`
  also finishes early when the content is shorter, so the last part of the
  transition is dead time.
- **A photograph crushed under an overlay.** Held at 55% opacity under a veil
  reaching 97% black, a transmitter mast reads as a dark smudge. Make the veil
  directional instead: near solid where the words are, thin on the open side.
- **A value box sized for its contents.** A short word next to large figures
  floats above the line they sit on and drags its caption with it. Give the box
  the height of the tallest value and sit the contents on the bottom of it.
- **A component reused where its meaning evaporates.** A count beside a
  category heading means "18 products". The same component beside "What
  stations say" renders a bare "3" that reads as a footnote marker.

## Verify what shipped

The build being right does not mean the site is right. Three separate times on
that project the source was correct and the live page was not.

- **Check the deployed file rather than the repository.** Fetch the stylesheet
  from the live site and search it for the rule you just wrote.
- **Put a content hash in the address of every stylesheet and script**, as in
  `style.css?v=27436b1b`. A browser holding an old copy has never seen the new
  address, so there is nothing stale to serve. Without it an edit can sit
  behind a week-old cached file and no amount of reloading shifts it.
- **After a deploy, read the live page back.** The build checks the source and
  then trusts that what ships is what was built. A step that fetches the
  published page and asserts the stylesheet address matches the one just built
  turns a silently wrong deploy into a failed build and an email.
- **Never trust a write.** A file transfer that reports success has not
  necessarily happened. Read the file back and compare it, byte for byte,
  before saying it is done.

## Measuring without fooling yourself

- **Wait for the page to settle.** Measuring 200ms after load caught elements
  mid-reveal and reported a 101px row as 22px. At 700ms one row still did, so
  `sweep.py` waits a second. A measurement that disagrees with a screenshot of
  the same page is usually the measurement.
- **Group by what rendered, not by what the markup says.** Checking that four
  cells align is wrong when the grid has wrapped them onto two rows. Group by
  the row each one landed on, then compare inside each group.
- **Read the pixels when the question is visual.** Whether two things sit on
  the same line is answered by finding the lowest inked row of each in a
  screenshot, not by comparing box coordinates. A box bottom and a letter's
  baseline are different things.

## Files here

```
README.md    this
audit.js     the in-page audit, for a console or for Playwright
sweep.py     the same audit across many pages and widths
```
