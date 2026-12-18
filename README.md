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

Set `draft: true` in the front matter to hide a post until it's ready.

### Adding a photo

1. Make a small thumbnail (a 4:5 JPEG, about 640 x 800 px) and save it in `public/thumbs/`.
2. Upload the full-size original to the `photos/` folder of the S3 bucket (S3 console, drag and drop). The file keeps its name.
3. Add an entry to `src/data/photos.json` with `thumb` (the thumbnail's file name), `original` (the S3 file name, exactly as uploaded), `originalInfo` (for example `PNG, 45 MB`) and `alt`. On the Gallery page, the thumbnail links straight to `/photos/<original>`.

## Photos are not stored in Git

Only the small thumbnails (`public/thumbs/`) and the placeholder images are in Git. Full-size originals, and especially RAW/FITS files, are ignored by `.gitignore` so the repository stays small and builds stay fast. They are uploaded to S3 separately. Set `PUBLIC_PHOTO_BASE` at build time to point the site at wherever they're served from (default: `/photos`).

## Deployment

Every push to `main` runs `.github/workflows/deploy.yml`: it builds the site, syncs `dist/` to S3 (leaving `photos/` alone), then clears the CloudFront cache. It signs in to AWS with short-lived OIDC credentials (no stored keys).

## Blog images

Images used inside blog posts live in `src/assets/blog/` and are referenced with a relative path (for example `../../assets/blog/photo.jpg`). Astro resizes and optimizes them at build time. Gallery photos are different: they stay out of Git and are uploaded to S3 under `photos/`.

## Blog categories

Each post needs `category:` in its front matter (`astro`, `it` or `other`). Add new categories in `src/data/site.ts`.
