// Site-wide settings. Edit these and everything updates.
export const SITE = {
  title: 'John Hammer Astrophotography',
  tagline: 'Deep-sky images, processing notes, and the occasional experiment.',
  author: 'John Hammer',
};

// Where the web-sized photos are served from.
// Today: /photos (placeholders in this repo). Later: set PUBLIC_PHOTO_BASE at build time
// (e.g. https://johnbhammer.com/photos or a CloudFront path) when photos are uploaded to S3.
export const PHOTO_BASE = (import.meta.env.PUBLIC_PHOTO_BASE ?? '/photos').replace(/\/$/, '');
