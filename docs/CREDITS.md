# Third-party credits

Everything RoamMate ships that it did not make, and the terms it ships under.

## In the app

| What | Source | Licence | Used for |
| --- | --- | --- | --- |
| World map outlines | [@svg-maps/world](https://github.com/VictorCazanave/svg-maps) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | The faint map behind the sign-in header (`assets/world-map.png`, built by `scripts/build-world-map.mjs`) |
| Caveat typeface | [The Caveat Project Authors](https://github.com/googlefonts/caveat) | [SIL Open Font License 1.1](https://openfontlicense.org) | The handwritten accents on the sign-in screen |
| Ionicons | [Ionic](https://ionic.io/ionicons) | MIT | Interface icons throughout |
| Google "G" | Google | [Brand guidelines](https://developers.google.com/identity/branding-guidelines) | The Continue with Google button, drawn to the guideline colours |

CC BY 4.0 requires the map credit to reach users. It is listed on the
**About** entry under Profile → Safety & legal alongside the licences.

## Not yet cleared

| What | Where | Status |
| --- | --- | --- |
| Sign-in hero photograph (`assets/hero-sunset.jpg`) | Sign-in screen | Cropped from the design mockup. Provenance is the mockup tool's. **Replace with a licensed photograph before release.** |

## Development only — never shipped

| What | Used for |
| --- | --- |
| [pravatar.cc](https://pravatar.cc) portraits, [picsum.photos](https://picsum.photos) landscapes | Seeded demo profiles in `supabase/seed.sql`. Loaded over the network by seeded accounts only; not bundled. |
