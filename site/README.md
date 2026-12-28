# Giga Dictate website

React source of <https://netsvetoch.github.io/giga-dictate/>. `npm run build` writes the finished page to `../docs`, which GitHub Pages serves.

The page uses five [React Bits Pro](https://pro.reactbits.dev) components: Wave Lettering, Keycaps, Terminal Replay, Instrument Dial and Scroll Portal. Their license forbids publishing the source, so `src/components` is git-ignored. **Never commit it, and never build with source maps.** The MIT License of this repository does not cover these components or their compiled code in `docs/app`.

```bash
npm install
npm run components   # needs REACTBITS_LICENSE_KEY in .env.local
npm run dev
npm run check && npm run build
```

Texts for both languages are in `src/text.ts`.
