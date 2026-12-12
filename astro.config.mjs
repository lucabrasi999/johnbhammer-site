import { defineConfig } from 'astro/config';

// Fully static output: the build goes in dist/ and is uploaded to S3 behind CloudFront.
export default defineConfig({
  site: 'https://johnbhammer.com',
  output: 'static',
  trailingSlash: 'always',
  build: { format: 'directory', inlineStylesheets: 'never' },
});
