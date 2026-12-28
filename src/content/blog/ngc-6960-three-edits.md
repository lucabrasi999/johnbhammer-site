---
title: 'NGC 6960: three edits of the same data'
description: 'The Western Veil Nebula, processed from the same July 2023 data twice in 2023 and again in 2026.'
date: 2026-12-28T12:00:00Z
category: astro
tags: ['NGC 6960', 'processing', 'Siril', 'GraXpert']
cover: '../../assets/blog/ngc6960-triptych.jpg'
coverAlt: 'Three versions of NGC 6960, the Western Veil Nebula, side by side: a washed-out 2023 edit on a gray-blue sky, a darker 2023 revision and a teal and orange 2026 reprocess on a near-black sky'
---
![Three versions of NGC 6960, the Western Veil Nebula, side by side: a washed-out 2023 edit on a gray-blue sky, a darker 2023 revision and a teal and orange 2026 reprocess on a near-black sky](../../assets/blog/ngc6960-triptych.jpg)

*Left to right: my 2023 edit, my 2023 revision and my 2026 reprocess with Claude. All three are cropped here to the brightest part of the nebula.*

To follow up on my post about [NGC 7000](/blog/ngc-7000-three-edits/), here is my progression with NGC 6960. Below are three versions of NGC 6960, the Western Veil Nebula. All three start from the same data, which I captured in July 2023 with my DSLR rig. Each one is a different edit of that data. For the first two versions, I used [Deep Sky Stacker](https://github.com/deepskystacker/DSS) to stack the images, and I did not use GraXpert. When I started to leverage Claude for the last version, I dropped Deep Sky Stacker and introduced [GraXpert](https://www.graxpert.com/).

## The imaging train

This is the same DSLR rig I used for NGC 7000:

- **Mount:** Sky-Watcher Star Adventurer GTi
- **Telescope:** Apertura 60ED doublet refractor, f/6
- **Field flattener:** Apertura field flattener
- **Camera:** Canon EOS Rebel T7 DSLR
- **Filter:** Antlia Triband RGB Ultra filter
- **Controller:** ZWO ASIAIR Mini
- **Guidescope:** Apertura 120 mm
- **Guide camera:** ZWO ASI224MC (I use a ZWO ASI120MM now)

I describe each piece in [my gear post](/blog/my-astrophotography-gear/).

## The data

I shot the data over two nights, July 19 and 21, 2023, at ISO 800:

- **Lights:** 100 frames of 180 seconds each, about 5 hours in total
- **Darks:** 36 frames
- **Flats:** 39 frames
- **Bias:** 40 frames

I leveraged Claude for the 2026 reprocess. It used only 80 of the 100 lights, and left out 20 that were soft, had trailed stars or showed too few stars.

## 2023: still learning Siril

[![NGC 6960, my 2023 edit: pale and dim red filaments on a gray-blue sky full of stars](../../assets/blog/ngc6960-2023-edit.jpg)](/gallery/ngc6960-2023-edit/ "View larger, with object labels")

*My original 2023 processing, from the same month as my NGC 7000 data, when I was still learning [Siril](https://siril.org/).*

I did not perform any star removal and was stretching the entire image. I was still uncomfortable with star removal and while I was trying to increase the stretch on the nebulosity, I managed to "wash out" the entire image.

## 2023: a revision with star removal

[![NGC 6960, my 2023 revision: pale and dim red filaments on a dark sky full of stars](../../assets/blog/ngc6960-2023-recomposed.jpg)](/gallery/ngc6960-2023-recomposed/ "View larger, with object labels")

*My 2023 revision of the same data.*

For this version, I used StarNet to remove the stars, then processed and stretched the star and starless files separately. The sky is darker, so the nebula is easier to pick out, but the filaments are still faint, and the sky shifts from red at the top to blue at the bottom.

## 2026: reprocessed with Claude

[![NGC 6960, my 2026 reprocess with Claude: teal and orange filaments with red patches on a near-black sky](../../assets/blog/ngc6960-2026-reprocess-claude.jpg)](/gallery/ngc6960-2026-reprocess-claude/ "View larger, with object labels")

*My 2026 reprocess with Claude, which does the heavy lifting now, as I described in [How I process my astrophotography images](/blog/my-astrophotography-processing-tools/).*

For this version, I still used Siril, but I dropped Deep Sky Stacker, introduced GraXpert, and relied heavily on Claude. It launched and managed both Siril and GraXpert using the command line and it created Python scripts to help refine the image.

Image processing is highly mathematical, so it leveraged calculated values, using my input. Sometimes, I would give it commands similar to *"Version A is too dark, Version B is too bright. Can you split the difference between them?"* And it would figure out how to reprocess.

I am not sure if I like the Teal in this image yet, but I do like how Claude helped me bring out the nebulosity.

## What changed

At a high level, the three versions differ in five ways.

<table class="versions">
<thead>
<tr><th scope="col">Difference</th><th scope="col" class="year"><span>2023</span> edit</th><th scope="col" class="year"><span>2023</span> revision</th><th scope="col" class="year"><span>2026</span> reprocess</th></tr>
</thead>
<tbody>
<tr><th scope="row">Stacking</th><td data-label="2023 edit">Deep Sky Stacker.</td><td data-label="2023 revision">Deep Sky Stacker.</td><td data-label="2026 reprocess">Siril, for calibration, alignment and stacking.</td></tr>
<tr><th scope="row">Background</th><td data-label="2023 edit">Bright, gray-blue sky.</td><td data-label="2023 revision">Darker, but still uneven.</td><td data-label="2026 reprocess">Even, near-black sky.</td></tr>
<tr><th scope="row">Brightness and detail</th><td data-label="2023 edit">Nebula only slightly lifted above the background.</td><td data-label="2023 revision">Nebula only slightly lifted above the background.</td><td data-label="2026 reprocess">Much brighter, so the fine filaments stand out, along with fainter patches of gas across the frame.</td></tr>
<tr><th scope="row">Color</th><td data-label="2023 edit">Mostly pale gray and dull red.</td><td data-label="2023 revision">Mostly pale gray and dull red.</td><td data-label="2026 reprocess">Separated into teal, orange and red.</td></tr>
<tr><th scope="row">Noise and stars</th><td data-label="2023 edit">No star removal. No GraXpert.</td><td data-label="2023 revision">Used StarNet to remove the stars, then processed and stretched the star and starless files separately. I did not use GraXpert for any processing in this version.</td><td data-label="2026 reprocess">Stars separated from the nebula with StarNet2, each processed on its own, then combined again. Star colors calibrated against star catalog data. <a href="https://www.graxpert.com/">GraXpert</a> used to reduce noise in the nebula. Stars slightly shrunk, so they are smaller and less dominant.</td></tr>
</tbody>
</table>

## How did the stars shrink so much in the 2026 version?

The stars and the nebula were brightened separately. When you brighten a whole image to bring out faint gas, the stars get brighter and fatter too. Claude avoided that by working on them separately:

1. **Separate the stars.** [StarNet2](https://siril.readthedocs.io/en/1.2/processing/stars/starnet.html), run through Siril, removed the stars from the stacked image. That left one image with only the nebula and a second layer with only the stars.
2. **Brighten the nebula on its own.** The faint gas came up without the stars growing along with it.
3. **Shrink the stars.** Claude ran a filter called erosion on the star layer. For each pixel, erosion looks at the pixels right next to it and keeps the darkest value. At the edge of a star, that is dark sky, so a thin layer is trimmed off all the way around. In the middle of a bright star, the neighbors are bright too, so the core stays bright. Claude ran it twice, then mixed the result with the untouched stars to keep the effect gentle.
4. **Meet in the middle.** I compared a version with full-size stars to one with the smaller stars, and I asked for something halfway between. Claude averaged the two star layers 50/50.
5. **Put the stars back.** The star layer was added to the nebula with a screen blend, which brightens the image without blowing out the star cores.

Several programs did the work. Siril calibrated, aligned and stacked the frames, StarNet2 separated the stars, and GraXpert reduced the noise in the nebula. A Python script that Claude wrote handled the finishing, including steps 2 through 5. Python wasn't essential, because Siril and Photoshop can also shrink stars and blend layers by hand. The script made it easy to compare versions with exact settings and to repeat the one I picked.
