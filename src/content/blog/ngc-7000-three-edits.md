---
title: 'NGC 7000: three edits of the same data'
description: 'The North America Nebula, processed from the same July 2023 data in 2023, 2025 and 2026.'
date: 2026-12-17T12:00:00Z
category: astro
tags: ['NGC 7000', 'processing', 'Siril', 'GraXpert']
cover: '../../assets/home/ngc7000-triptych.jpg'
coverAlt: 'Three versions of NGC 7000, the North America Nebula, side by side: a dim red 2023 crop, an orange-red 2025 reprocess and a pink and gold 2026 reprocess'
---
![Three versions of NGC 7000, the North America Nebula, side by side: a dim red 2023 crop, an orange-red 2025 reprocess and a pink and gold 2026 reprocess](../../assets/home/ngc7000-triptych.jpg)

*Left to right: my 2023 edit, my 2025 reprocess and my 2026 reprocess with Claude.*

One of the goals of this blog is to show how my processing has improved over time, so here is a first example. Below are three versions of NGC 7000, the North America Nebula. All three start from the same data, which I captured in July 2023 with my DSLR rig. Each one is a different edit of that data.

## The imaging train

This is the DSLR rig I used for this data:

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

I shot the data over two nights, July 10 and 11, 2023, at ISO 800:

- **Lights:** 99 frames of 180 seconds each, about 5 hours in total
- **Darks:** 30 frames, taken on July 7 and July 11
- **Flats:** 18 frames, taken on July 11
- **Bias:** 38 frames

For the 2026 reprocess I used 93 of the 99 lights. I left out six that were soft, had trailed stars or would not align.

## 2023: still learning Siril

[![NGC 7000, my 2023 edit: a dim, deep red nebula with dark dust lanes and many small stars](../../assets/blog/ngc7000-2023-original.jpg)](/gallery/ngc7000-2023-original/ "View larger, with object labels")

*My original 2023 processing, when I was still learning Siril. This version is heavily cropped, so it shows only part of the nebula.*

I used [Deep Sky Stacker](https://github.com/deepskystacker/DSS) to stack my images. Then I switched to the 2023 version of [Siril](https://siril.org/), doing my best to learn it from YouTube videos.

You can see the nebula, but the image is very dark.

## 2025: better with Siril, plus GraXpert

[![NGC 7000, my 2025 reprocess: a brighter red and orange nebula filling the frame, with a dark dust lane at lower right](../../assets/blog/ngc7000-2025-reprocess.jpg)](/gallery/ngc7000-2025-reprocess/ "View larger, with object labels")

*My 2025 reprocess of the same data.*

By 2025 I had become more comfortable with Siril, and I used some [GraXpert](https://www.graxpert.com/) in my processing.

## 2026: reprocessed with Claude

[![NGC 7000, my 2026 reprocess with Claude: a pink and gold nebula with a darker background and a dark dust lane at lower right](../../assets/blog/ngc7000-2026-reprocess-claude.jpg)](/gallery/ngc7000-2026-reprocess-claude/ "View larger, with object labels")

*My 2026 reprocess with Claude. I still use Siril and GraXpert, but Claude does the heavy lifting, as I described in [How I process my astrophotography images](/blog/my-astrophotography-processing-tools/).*

## What changed

At a high level, the three versions differ in four ways.

- **Framing.** The 2023 version is heavily cropped. The 2025 and 2026 versions show the whole nebula.
- **Brightness and detail.** The 2023 version is dark and subdued, with the nebula only slightly lifted above the background. The 2025 version is much brighter, so the broad glow of the nebula and the dark dust lanes stand out. The 2026 version keeps that detail and adds more contrast between the glowing gas and the dust lanes.
- **Color.** 2023 is a single deep red. 2025 is a warmer orange-red. 2026 separates the color into pink and gold, against a deeper background.
- **Noise and stars.** For the 2026 version, the stars and the nebula were processed separately and then combined again, the star colors were calibrated against star catalog data, and GraXpert was used to reduce noise in the nebula.
