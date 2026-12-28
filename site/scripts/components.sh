#!/bin/sh
# Installs the React Bits Pro components this page uses. Needs REACTBITS_LICENSE_KEY in .env.local.
# Their source is licensed and git-ignored: never commit src/components.
set -eu
cd "$(dirname "$0")/.."
npx shadcn add -y -o \
  @reactbits-starter/wave-lettering-css \
  @reactbits-starter/keycaps-css \
  @reactbits-starter/terminal-replay-css \
  @reactbits-starter/instrument-dial-css \
  @reactbits-starter/scroll-portal-css
# Translatable name for the scroll scenes
sed -i \
  -e 's/aria-label="Scenes"/aria-label={label}/' \
  -e 's/^  scenes: ScrollPortalScene\[\];/&\n  label?: string;/' \
  -e '0,/^  scenes,$/s//  scenes,\n  label = "Scenes",/' \
  src/components/react-bits/scroll-portal.tsx
grep -q 'aria-label={label}' src/components/react-bits/scroll-portal.tsx
grep -q 'label = "Scenes"' src/components/react-bits/scroll-portal.tsx
# Decimal separator of the page language on the dials
sed -i \
  -e 's/^const formatter = (decimals: number) =>/const formatter = (decimals: number, locale = "en-US") =>/' \
  -e 's/new Intl.NumberFormat("en-US", /new Intl.NumberFormat(locale, /' \
  -e 's/format: formatter(places)/format: formatter(places, locale)/' \
  -e 's/^  }, \[statsKey\]);/  }, [statsKey, locale]);/' \
  -e 's/^export interface InstrumentDialProps {/&\n  locale?: string;/' \
  -e 's/^    stats = DEFAULT_STATS,/&\n    locale,/' \
  src/components/react-bits/instrument-dial.tsx
grep -q 'formatter(places, locale)' src/components/react-bits/instrument-dial.tsx
