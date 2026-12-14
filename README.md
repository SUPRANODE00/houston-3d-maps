# Houston 3D Maps

An open project hub for an augmentable 3D map of Houston, designed to help
developers, sponsors, vendors, and city partners explore building locations,
reserved zones, reactive transmitters, and receptive barriers. The repository
also includes a clearly separated experimental Sims 4 mod companion project.

## Project status

The map is a visual prototype only. Its markers and neighborhood shapes are
illustrative placeholders, not verified sites, reservations, property data, or
infrastructure locations. No transmitter, barrier, ownership, availability, or
vendor data is connected.

The prototype supports category filtering and location proposal links. Before
adding real geospatial data, the project needs documented sources, licensing,
verification and update ownership, and privacy and safety review.

## Local preview

Open `index.html` in a browser, or run:

```bash
python3 -m http.server 8080
```

Then visit `http://localhost:8080`.

## Contribute

Sponsor and developer inquiries are welcome through GitHub Issues. Please
include the location area, intended use, and relevant Houston-area data source
in proposals. A proposal does not reserve or authorize access to a real
property or infrastructure.

## GitHub Pages

The repository includes a workflow to publish this static site from `main`.
In repository **Settings → Pages**, select **GitHub Actions** as the build and
deployment source. Subsequent pushes to `main` deploy automatically.

## Experimental Sims 4 companion

The independent Blacklight Poster mod prototype, tuning template, ReShade
examples, and exception watcher are in [`sims4-blacklight/`](sims4-blacklight/).
This is unrelated to the Houston map and uses no real-world map or location
data. See its README for compatibility caveats, tuning setup, and safe build
instructions; the package builder does not install into a game directory unless
explicitly asked.
