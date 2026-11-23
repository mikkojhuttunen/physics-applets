# AAAS Teen: style guide for applets

Science (AAAS) palette, greyscale first, drawn in the teen cartoon line style (figure system style D, ages 12 to 16, level 3). Use it to give every applet the same look.

Files: `aaas-teen.style.json` (all tokens and rules), `aaas-teen.css` (variables, SVG classes, UI classes), `aaas-teen.js` (drawing helpers), this guide.

## 1. Idea in one paragraph
Grey and near-black carry the figure. One lead colour (navy) shows the main quantity. One key colour (red) marks the single most important thing, once per figure. Everything physical has a bold outline. Transparent media are filled with a few hard-edged bands of a pale navy tint. Rays are thick, outlines medium, construction lines thin and dashed. Labels are bold, rounded and haloed.

## 2. Colour

| Role | Token | Hex | On white |
|---|---|---|---|
| Paper | `--at-paper` | #FFFFFF | |
| Text, axes | `--at-ink` | #333333 | 12.6:1 |
| Drawing outline | `--at-outline` | #1B1919 | 17.5:1 |
| Grey dark / mid / light / pale | `--at-grey-*` | #4D4D4D / #666666 / #999999 / #CCCCCC | 8.4 / 5.7 / 2.9 / 1.6 |
| Construction | `--at-construct` | #808180 | 3.9:1 |
| Lead | `--at-navy` | #3B4992 | 8.2:1 |
| Key | `--at-red` | #EE0000 | 4.5:1 |
| Second | `--at-green` | #008B45 | 4.4:1 |
| Third | `--at-purple` | #631879 | 10.8:1 |
| Fourth | `--at-teal` | #008280 | 4.7:1 |
| Marker (metal, point sources) | `--at-marker` | #E8C547 | 1.7:1, always outlined |

Spare AAAS colours: violet #5F559B, magenta #A20056, crimson #BB0021.

Glass tints (navy mixed with white): glass #B5BAD6 / #CACEE2 / #E0E2EE (dark, mid, light), lens #D4D7E7 / #E4E6F0 / #EFF0F6, wash #EBEDF4.

Spectrum: long #EE0000, mid #008B45, short #3B4992. Spectra are the one exception to "red once per figure".

### Ratios (share of ink, grey included)
- Figures: 75 : 20 : 5 (grey and ink, navy, red).
- Spotlight plot: 90 : 10 (grey, red).
- Guided plot: 75 : 20 : 5 (grey, navy, red).
- Hero or overview graphic: 60 : 30 : 10.
- Categorical: up to 8 AAAS hues in the order navy, red, green, purple, teal, crimson, violet, magenta. Grey means other.

### Colour meaning (same in every applet)
Navy = incident or primary quantity. Red = key ray, answer, current-value marker. Green = second beam or transmitted. Purple = third. Teal = fourth.

### Text rules
Marks need 3:1, text 4.5:1. Red, green, teal and yellow are borderline for small text, so put text in ink and colour a swatch next to it (`.at-legend-item`). Grey light (#999) is for context marks only. Use construction grey (#808180) when a grey line must stay readable.

## 3. Drawing rules (520-wide viewBox)

| Element | Weight |
|---|---|
| Ray | 3.6 |
| Edge of a physical object | 2.6 |
| Wave trace | 2.2 |
| Outline | 2.0 |
| Construction, dimension, angle arc | 1.6 |

- Hierarchy: ray > edge > wave > outline > construction. Ray to construction at least 2 : 1.
- Scale the figure with the viewBox. Never change stroke widths to resize.
- Caps and joins round. Construction dash `7 5`.
- Arrowheads: filled triangle 19 x 14. Tip rule: the line is shortened so the sharp tip lands on the true endpoint (`AAASTeen.ray` does this).
- Separation rule: parallel rays or traces keep a gap of at least 2.5 x line width.
- Angle arcs: dotted, headless, never arrowed.
- Dots: radius 3.6, marker yellow, outlined.
- Labels: Trebuchet MS bold 17, ink, with a 5-unit paper halo drawn as a separate copy underneath (not `paint-order`).
- Symbols are bold sans, not italic serif.

### Materials
| Material | Look |
|---|---|
| Glass, prism | 5 hard bands dark, mid, light, mid, dark in glass tints, outlined |
| Lens | same bands in the lighter lens tints (mostly transparent), outlined |
| Interface, slab | 3 bands light to dark |
| Mirror, metal | marker yellow, outlined |
| Absorber | grey pale, outlined |
| Air, vacuum | no fill |

Bands, not smooth gradients. One hue family.

## 4. Plots
Paper background, ink axes (1.2), grey pale gridlines at 60% opacity, grey mid tick labels at 9 px, grey light context marks. Highlight with navy or red according to the ratio above. End-label highlighted lines in ink text. Check the greyscale preview before shipping.

## 5. Applet UI
In this repo the controls come from `assets/css/applet.css` and keep its geometry (1 px border, 8 px radius). The remap in section 6 gives them navy and the AAAS colours. The chunky 2 px outline is used on figure cards (`.at-card`) only. The rules below are the targets for new work.
- Font: Trebuchet MS, Segoe UI, Verdana, sans-serif. Title 20 / 700, body 16 / 400, label 14 / 700, small 13 / 400.
- Spacing scale 4, 8, 12, 16, 24, 32. Radius 8 for controls, 10 for panels.
- Controls: 2 px outline border. Primary = navy fill, white text. Secondary = paper fill, ink text. Tap target at least 44 px.
- Chrome (page, panels, headers) is grey and paper only. Colour is reserved for the physics.
- Slider: navy thumb and fill (`accent-color`), grey pale rail.
- Red marks the one live thing: the current-value marker, the key ray, the answer. For a number, use ink text with a red underline (`.at-key-value`).
- Figure cards stay white with an outline border, also in dark mode. Never invert a figure.
- Keyboard focus: 3 px navy outline.

## 6. Adopting it in an applet (physics-applets)
1. Set `data-style="aaas-teen"` on `<html>` and link, in this order, `base.css`, `aaas-teen.css`, `applet.css`, then the applet's own `<style>`. `../assets/css/` is the path from a course folder.
2. The remap changes `--violet` and `--blue` (so `--accent`) to navy, `--red`, `--green`, `--cyan` to AAAS red, green, teal, `--yellow` to the marker yellow, and the font to Trebuchet MS. `--orange` is left alone. Existing buttons, sliders and readouts follow without markup changes.
3. Put each SVG figure in a `.at-card` (white paper, outline border) and draw with the `.at-*` classes, or load `../assets/js/aaas-teen.js` and build figures with `AAASTeen.ray / edge / label / dot / angle / svg`.
4. For canvas drawing, read the `--at-*` tokens once with `getComputedStyle(document.documentElement)` and draw on a white background.
5. To restyle later, change only the tokens at the top of `aaas-teen.css` (and `T` in `aaas-teen.js`). Classes and helpers follow.
6. When an applet starts using the style, add `assets/css/aaas-teen.css` and `assets/js/aaas-teen.js` to `APP_SHELL` in `service-worker.js` (already done in the commit that added the style) and bump `CACHE_NAME` when they change.
7. Run the checklist below.

## 7. Checklist
- [ ] Greyscale first: remove colour in your head, the figure still reads.
- [ ] Red appears once.
- [ ] Rays thick, outlines medium, construction thin and dashed.
- [ ] Arrow tips on the true endpoints. No touching parallel traces.
- [ ] Angle arcs dotted and headless.
- [ ] Glass banded, lens lighter than prism.
- [ ] Labels have halos where they cross lines. No small text in red, green or yellow.
- [ ] Same colour means the same thing as in your other applets.
- [ ] Figure sits on a white card.

## 8. Deriving other age tiers
The teen tier is the middle of the figure system. The kids tier in the figure system scales line weights by about 1.8 for outlines and 1.45 for rays, drops symbols and dimension lines and uses flat bright glass. To keep an AAAS look in a lighter tier, keep navy, red and the greys, thicken the strokes by the same factors, and drop labels first.

## 9. Known limits
- The glass tints are navy-based, so glass looks indigo, not sky blue. That is the price of one hue family with AAAS navy.
- Navy and red differ in lightness (relative luminance 0.08 and 0.18), but the difference is modest, so also rely on weight, dash and labels in print.
- Marker yellow is outside the AAAS palette. It is used only for metal and point sources, always outlined.

## 10. Dark theme
`base.css` is dark by default. Figures stay on white paper in both themes, so the paper colours above never change. Colour used directly on the page (buttons, readouts, slider thumbs) goes through `--at-ui-*`:

| Token | Light theme | Dark theme | Why |
|---|---|---|---|
| `--at-ui-lead` | #3B4992 | #6C76AD | navy is 2.2:1 on the dark panel, the lift gives 4.1:1 and keeps white button text at 4.4:1 |
| `--at-ui-third` | #631879 | #9A69A8 | purple is 1.6:1 on the dark panel |
| `--at-ui-key`, `-second`, `-fourth` | #EE0000, #008B45, #008280 | same | already 3.8:1 or better on the dark panel |

The lifted navy and purple are mixes with white, not AAAS colours. Marker yellow on the light panel is 1.7:1, so it is used for fills with an outline only, never for text.
