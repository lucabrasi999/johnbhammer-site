# johnbhammer-site

Personal astrophotography site and blog for [johnbhammer.com](https://johnbhammer.com), built with [Astro](https://astro.build). It builds to plain static files (`dist/`), hosted on AWS (S3 + CloudFront).

## Run it on your computer

Requires Node 20 or newer.

```bash
npm install
npm run dev      # live preview at http://localhost:4321
npm run build    # writes the finished site to dist/
```

## Where things live

| To change...            | Edit...                                  |
| ----------------------- | ---------------------------------------- |
| Site title, tagline     | `src/data/site.ts`                       |
| Gallery photos          | `src/data/photos.json`                   |
| Photo overlay data      | `src/data/solves/*.json` (from the photos repo) |
| My edit vs. Claude's    | `src/data/comparisons.json`              |
| Blog posts              | add a `.md` file in `src/content/blog/`  |
| About page              | `src/pages/about.astro`                  |
| Colors and layout       | `src/styles/global.css`                  |

### Adding a blog post

Create `src/content/blog/my-post.md`:

```md
---
title: 'My post'
description: 'One-line summary'
date: 2026-12-20
---
Write in Markdown here.
```

The front page shows the newest post and the two before it, newest first, with no extra step. To give a post a picture there, add `cover: '../../assets/blog/photo.jpg'` and a `coverAlt:` description to its front matter.

Set `draft: true` in the front matter to hide a post until it's ready.

### Tables

Every table in a post gets the same style from `.prose table` in `src/styles/global.css`: a border on every cell, text centered vertically, a centered small-caps header row, and a centered, shaded, italic small-caps left column. A normal Markdown table needs nothing extra. For a wide table that should stack on phones, copy the HTML table (`class="versions"`) in `ngc-6960-three-edits.md`.

### Adding a photo

Each photo has its own page at `/gallery/<slug>/`: a web-sized image, an optional object overlay (hover on a computer, a button on a phone), the field data, and links to the full-size original and AstroBin.

1. Push the finished original to the private `johnbhammer-photos` repo (`originals/`) and add its target position to `solve-hints.json` there. A GitHub Action uploads it to the `photos/` folder of the S3 bucket and plate solves it into `solves/<name>.json`. (Run `git pull` there afterwards, because the Action commits the result.)
2. Copy `solves/<name>.json` from that repo to `src/data/solves/` here. The file name must match the original's name without its extension. Skip this if the image did not solve and you do not want an overlay.
3. Make a web-sized JPEG (about 1800 px on the long side, no metadata) and save it in `src/assets/gallery/`.
4. Make a small thumbnail (a 4:5 JPEG, about 640 x 800 px) and save it in `public/thumbs/`.
5. Add an entry to `src/data/photos.json`:
   - `slug`, `title`, `alt`, `caption`, `date` (a year), `target`, `equipment`, `exposure`
   - `submitted`: the day the photo was first added to the site (`YYYY-MM-DD`). The Gallery is grouped by it, newest first. Do not change it when you replace the photo with a newer version.
   - `post` (optional): the file name, without `.md`, of the blog post about the photo. It adds a "Read the blog post" button to the photo's page.
   - `thumb` (file in `public/thumbs/`), `width` and `height` of the thumbnail
   - `view` (file in `src/assets/gallery/`)
   - `original` (the S3 file name, exactly as uploaded) and `originalInfo` (for example `PNG, 45 MB`)
   - `astrobin` (optional): the link to the image on AstroBin. It adds a "View on AstroBin" button to the photo's page, and the footer link on that page goes to this image instead of to the general AstroBin profile. Use `null` if there is none.

## Photos are not stored in Git

Only the small thumbnails (`public/thumbs/`), the web-sized viewer images (`src/assets/gallery/`), the small overlay files (`src/data/solves/`) and the placeholder images are in Git. Full-size originals, and especially RAW/FITS files, are ignored by `.gitignore` so the repository stays small and builds stay fast. They live in the private `johnbhammer-photos` repo and are uploaded to S3 by its Action. Set `PUBLIC_PHOTO_BASE` at build time to point the site at wherever they're served from (default: `/photos`).

Object labels come from [OpenNGC](https://github.com/mattiaverga/OpenNGC) (NGC, IC, Messier and Caldwell; CC BY-SA 4.0) and, for Sharpless, Lynds (bright and dark) and Barnard objects, from catalogues saved in the photos repo (`catalogues/`, from CDS VizieR). Each photo page credits them. Labels are coloured by catalogue (the colours are `.fam-*` rules in `src/pages/gallery/[slug].astro`), and the page moves each label to a free spot so labels do not cover each other. How many objects of each catalogue are shown is set in `tools/plate_solve.py` in the photos repo, not here.

## Deployment

Every push to `main` runs `.github/workflows/deploy.yml`: it builds the site, syncs `dist/` to S3 (leaving `photos/` alone), then clears the CloudFront cache. It signs in to AWS with short-lived OIDC credentials (no stored keys).

## Blog images

Images used inside blog posts live in `src/assets/blog/` and are referenced with a relative path (for example `../../assets/blog/photo.jpg`). Astro resizes and optimizes them at build time. Gallery photos are different: they stay out of Git and are uploaded to S3 under `photos/`.

## Blog categories

Each post needs `category:` in its front matter (`astro`, `it` or `other`). Add new categories in `src/data/site.ts`.
