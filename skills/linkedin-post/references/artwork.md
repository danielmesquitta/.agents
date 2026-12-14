# Choosing artwork

Describe the five proposals before looking for any images. Make each visual specific to the subject. The Go examples often feature a gopher. For a systems topic, a traffic scene or a concrete diagram may explain more.

## Fill the cover

Plan the whole square. Keep the headline at the upper left and the largest drawing at the bottom right, close to the last headline line. Fill the remaining open areas with smaller drawings that belong in the same scene.

- Start with one or two medium drawings. Look first at the upper right and the space between the headline and the main action. Use a few small details to balance any gaps below the headline or along the edges. Vary their sizes and spacing.
- Match the main drawing’s colors, outlines and shading. Choose details that make sense for this topic. For a rocket on a launch pad, a ringed planet can fill the upper right, a satellite can sit above the rocket, and a few stars can fill smaller gaps. For a shipping port, try a distant cargo ship, a crane and a few gulls.
- Leave clear space around the website, headline and byline. Check the cover at phone size. The reader should see the headline and understand the main action first. Move or simplify any drawing that competes with either.

## Prepare the artwork

After draft approval and cover selection:

- Obtain the chosen image. Generate the main subject and supporting drawings as separate transparent cutouts. Keep text out of the artwork. Trim excess transparent margins so each drawing fills its allotted space. Use the available image tool and its returned file. For a web image, open the original asset page and check that the author or publisher allows this use, redistribution and any edits. Prefer public domain, CC0 or a clear reuse license. Follow applicable logo and attribution rules. Educational use alone does not establish permission. Skip unclear assets. If the chosen concept cannot be sourced, create an original interpretation or ask for another choice if necessary.
- The builder places the main cover image at the bottom right. To fill the space outside that image, use a post-local build script that adds the supporting drawings to the first PowerPoint slide as separate pictures before PDF export and validation. Save the script with the post so rebuilds keep the drawings. Give each picture a descriptive filename and alt text, and record it in `assets.json`. Keep the template background and editable text intact.
- For interior slides, use an image to explain a relationship, a sequence, a screen state or an example. Keep diagrams readable at phone size. Check arrows, labels and counts against the explanation. Use transparent graphics with contrast on the actual slide background. Keep tables and code editable.
- Save PNG or JPEG assets locally. Use assets/cover-N.png or .jpg for the selected number. Give each interior image a descriptive filename referenced in content.json. Include short alt text in the draft.
- Record provenance in assets.json beside content.json, keyed by the exact relative path. Use kind “generated”, “original”, “user” or “web”. For web files record source (original page URL), author, license and any changes. If a credit is required add credit with the complete visible wording, including links when needed. The builder prints credit beneath the picture and stores the full record in speaker notes. Verify credit legibility and that all license terms are satisfied in both outputs. Choose a different asset if the credit cannot fit. Do not rely on PowerPoint notes for public attribution.

Example after the user selects cover 2:

```json
{
  "assets/cover-2.png": {"kind": "generated", "alt": "A gopher untangles a queue of waiting workers."},
  "assets/queue.png": {"kind": "original", "alt": "Three workers wait for one receiver."}
}
```
