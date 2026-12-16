# Design directions

Three Apple-inspired directions for Forge, each built as a working prototype of Right Variant,
plus a page that shows them side by side. Published as the private artifact "Forge design
directions" (https://claude.ai/artifact/6kKggoPE7LhXgQA8yf9Qgw).

- A. Native: iPhone app patterns (large title, grouped lists, segmented controls, sheets).
- B. Showroom: an online store's configurator (option tiles with prices, sticky summary, dark band).
- C. Liquid Glass: a weather-app look (one giant price on a colour field, glass modules, a dock).

`../audit.md` holds the UX audit these answer and the UI/UX skills they draw on.

## Build

```bash
python3 design/directions/build.py
```

It reads the Right Variant dataset from `tools/right-variant/index.html` and fills each `src/*.html`:
`/*@FXCSS*/` and `/*@FXJS*/` take the shared motion kit (`src/fx.css`, `src/fx.js`), `/*@CORE*/` the
answer logic (`src/rv-core.js`, the same rules as the live tool) and `@DATA@` the dataset. The output
in `dist/` is what the artifact serves; `dist/img/` holds the desktop screenshots the side-by-side page shows.

The phones on the side-by-side page load `a-native.html#phone` and so on: the hash hides scrollbars
inside the frames. All three prototypes keep their state under the same localStorage key, so a
change in one phone shows in the others.
