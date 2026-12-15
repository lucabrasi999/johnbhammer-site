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

1. Export a web-sized JPEG or WebP (about 2000 px on the long side, 1-2 MB).
2. Upload it to the photos location (see below) and add an entry to `src/data/photos.json`.
3. Put a OneDrive or S3 link to the RAW original in `rawUrl`, or leave it `null`.

## Photos are not stored in Git

`public/photos/` only holds the placeholder images. Real photos, and especially RAW/FITS files, are ignored by `.gitignore` so the repository stays small and builds stay fast. They are uploaded to S3 separately. Set `PUBLIC_PHOTO_BASE` at build time to point the site at wherever they're served from (default: `/photos`).

## Deployment

Every push to `main` runs `.github/workflows/deploy.yml`: it builds the site, syncs `dist/` to S3 (leaving `photos/` alone), then clears the CloudFront cache. It signs in to AWS with short-lived OIDC credentials (no stored keys).

## Blog images

Images used inside blog posts live in `src/assets/blog/` and are referenced with a relative path (for example `../../assets/blog/photo.jpg`). Astro resizes and optimizes them at build time. Gallery photos are different: they stay out of Git and are uploaded to S3 under `photos/`.

## Blog categories

Each post needs `category:` in its front matter (`astro`, `it` or `other`). Add new categories in `src/data/site.ts`.
