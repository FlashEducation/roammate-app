/**
 * Renders the world map used behind the sign-in screen's header.
 *
 * The country outlines come from @svg-maps/world (CC-BY-4.0 — credited in
 * docs/CREDITS.md). Drawing 250 KB of paths through react-native-svg on every
 * render would be absurd for a backdrop at 12% opacity, so this writes one SVG
 * of every country in white on black. qlmanage (the only rasteriser on a stock
 * Mac) flattens transparency, so the black is deliberate: scripts/png-alpha.py
 * then turns luminance into alpha, giving white land on nothing.
 *
 *   node scripts/build-world-map.mjs > /tmp/world.svg
 *   qlmanage -t -s 2400 -o /tmp /tmp/world.svg
 *   sips -c 1582 2400 --cropOffset 409 0 /tmp/world.svg.png --out /tmp/world.png
 *   python3 scripts/png-alpha.py /tmp/world.png assets/world-map.png 1600
 *
 * The package ships an ES module without declaring one, so Node refuses to
 * import it; it is read as text and parsed instead.
 */
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const file = require.resolve('@svg-maps/world');
const source = readFileSync(file, 'utf8').replace(/^\s*export default\s*/, '').replace(/;\s*$/, '');
const world = JSON.parse(source);

const paths = world.locations.map((c) => `<path d="${c.path}"/>`).join('\n');
process.stdout.write(
  `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${world.viewBox}">\n` +
    `<rect width="100%" height="100%" fill="#000000"/>\n` +
    `<g fill="#FFFFFF" stroke="#FFFFFF" stroke-width="0.6" stroke-linejoin="round">\n${paths}\n</g>\n</svg>\n`,
);
