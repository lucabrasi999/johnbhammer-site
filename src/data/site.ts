// Site-wide settings. Edit these and everything updates.
export const SITE = {
  title: 'John Hammer Amateur Astrophotography',
  tagline: 'Deep-sky images, processing notes, and the occasional experiment.',
  author: 'John Hammer',
  astrobin: 'https://app.astrobin.com/u/jbhammer',
};

// Where the web-sized photos are served from.
// Today: /photos (placeholders in this repo). Later: set PUBLIC_PHOTO_BASE at build time
// (e.g. https://johnbhammer.com/photos or a CloudFront path) when photos are uploaded to S3.
export const PHOTO_BASE = (import.meta.env.PUBLIC_PHOTO_BASE ?? '/photos').replace(/\/$/, '');

// Blog categories. Add a new one here, then use its key as `category:` in a post's front matter.
// A category's page and filter link appear automatically once it has a published post.
export const CATEGORIES: Record<string, string> = {
  astro: 'Astro',
  it: 'IT',
  other: 'Other',
};
