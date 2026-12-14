# Choosing artwork

Describe the five proposals before looking for any images. Make each visual specific to the subject. The Go examples often feature a gopher. For a systems topic, a traffic scene or a concrete diagram may explain more. Keep the headline at the upper left. The cover picture sits in the bottom right corner, close to the headline. The builder places it there and makes it as large as the free space allows. Trim the image to the subject. Empty space around the subject pushes it away from the corner and from the headline. Favor an isolated subject with a transparent background, a clear silhouette and few details. Keep text out of the image.

After draft approval and cover selection:

- Obtain the chosen image. If generating, request only the subject on transparency, never a full slide. Use the available image tool and its returned file. For a web image, open the original asset page and check that the author or publisher allows this use, redistribution and any edits. Prefer public domain, CC0 or a clear reuse license. Follow applicable logo and attribution rules. Educational use alone does not establish permission. Skip unclear assets. If the chosen concept cannot be sourced, create an original interpretation or ask for another choice if necessary.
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
