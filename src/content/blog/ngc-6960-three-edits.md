---
title: 'NGC 6960: three edits of the same data'
description: 'The Western Veil Nebula, processed from the same July 2023 data twice in 2023 and again in 2026.'
date: 2026-12-28T12:00:00Z
category: astro
tags: ['NGC 6960', 'processing', 'Siril', 'GraXpert']
cover: '../../assets/blog/ngc6960-triptych.jpg'
coverAlt: 'Three versions of NGC 6960, the Western Veil Nebula, side by side: a dim 2023 edit, a brighter 2023 revision on a gray-blue sky and a teal and orange 2026 reprocess on a near-black sky'
---
![Three versions of NGC 6960, the Western Veil Nebula, side by side: a dim 2023 edit, a brighter 2023 revision on a gray-blue sky and a teal and orange 2026 reprocess on a near-black sky](../../assets/blog/ngc6960-triptych.jpg)

*Left to right: my 2023 edit, my 2023 revision and my 2026 reprocess with Claude. All three are cropped here to the brightest part of the nebula.*

To follow up on my post about [NGC 7000](/blog/ngc-7000-three-edits/), here is my progression with NGC 6960. Below are three versions of NGC 6960, the Western Veil Nebula. All three start from the same data, which I captured in July 2023 with my DSLR rig. Each one is a different edit of that data.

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

[![NGC 6960, my 2023 edit: pale and dim red filaments on a dark sky full of stars](../../assets/blog/ngc6960-2023-recomposed.jpg)](/gallery/ngc6960-2023-recomposed/ "View larger, with object labels")

*My original 2023 processing, from the same month as my NGC 7000 data, when I was still learning [Siril](https://siril.org/).*

You can see the nebula, but the filaments are faint, and the sky shifts from red at the top to blue at the bottom.

## 2023: a brighter revision

[![NGC 6960, my 2023 revision: pale and dim red filaments on a gray-blue sky full of stars](../../assets/blog/ngc6960-2023-edit.jpg)](/gallery/ngc6960-2023-edit/ "View larger, with object labels")

*My 2023 revision of the same data.*

This version is brighter, but the sky brightened along with the nebula, so the filaments look washed out.

## 2026: reprocessed with Claude

[![NGC 6960, my 2026 reprocess with Claude: teal and orange filaments with red patches on a near-black sky](../../assets/blog/ngc6960-2026-reprocess-claude.jpg)](/gallery/ngc6960-2026-reprocess-claude/ "View larger, with object labels")

*My 2026 reprocess with Claude. I still use Siril and GraXpert, but Claude does the heavy lifting, as I described in [How I process my astrophotography images](/blog/my-astrophotography-processing-tools/).*

## What changed

At a high level, the three versions differ in four ways.

- **Background.** The first 2023 version has a dark but uneven sky. The 2023 revision has a brighter, gray-blue sky. The 2026 version has an even, near-black sky.
- **Brightness and detail.** In both 2023 versions the nebula is only slightly lifted above the background. The 2026 version is much brighter, so the fine filaments stand out, along with fainter patches of gas across the frame.
- **Color.** The 2023 versions are mostly pale gray and dull red. 2026 separates the color into teal, orange and red.
- **Noise and stars.** For the 2026 version, the stars and the nebula were processed separately and then combined again, the star colors were calibrated against star catalog data, and [GraXpert](https://www.graxpert.com/) was used to reduce noise in the nebula. The stars are also smaller and less dominant. Claude did this by separating the stars from the nebula with StarNet2, brightening the nebula on its own, then slightly shrinking the stars before adding them back.
