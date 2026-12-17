---
title: 'How I process my astrophotography images'
description: 'From Deep Sky Stacker to Siril, GraXpert and Claude: the tools I use to turn raw frames into finished images.'
date: 2026-12-17
category: astro
tags: ['processing', 'software']
---
In addition to the equipment I described in [my last post](/blog/my-astrophotography-gear/), I had to decide which tools to use to process my data.

Most astronomical objects are very dim, and the images you see on the internet have had some level of processing to help bring out the details within the object. This usually includes a few major steps:

1. Take a large number of images.
2. Use software to stack them on top of each other. Each individual image may or may not capture every photon emitted by an object. Stacking reinforces the dimmer photons and allows them to be seen with human eyes.
3. Run the stacked image through processing software. This could be something like Photoshop or [GIMP](https://www.gimp.org/), but many astrophotographers use specialized software like [Siril](https://siril.org/) or [PixInsight](https://pixinsight.com/).
4. Keep adjusting the processing to highlight what you want.
5. Publish.

## Stacking

I originally used [Deep Sky Stacker](https://github.com/deepskystacker/DSS) to stack my images. Back then, I had a Windows laptop (DSS only worked on Windows), and I felt DSS was much more forgiving than other stacking tools. Overall it worked well.

Then I learned how powerful Siril had become, so I started using it for both stacking and processing.

## Processing

I tried to use GIMP one time, but it was difficult for me. I am not a professional photographer, and all of the options it provided confused me.

I looked into PixInsight, but it required a paid license. So I checked out Siril. It wasn't as powerful as PixInsight, but it was free. After a few YouTube videos, I developed a basic processing flow. Over time my Siril skills improved, but I never became an expert, and my processing was slow. It took me a couple of hours to process each image.

Eventually I added [GraXpert](https://www.graxpert.com/) to my toolbox. It is also free. I think some of GraXpert's gradient removal slightly overlaps with Siril, but I like having the options.

Now I have a MacBook Air and a Claude license. I still use GraXpert and Siril, but Claude does the heavy lifting. Each time, I have Claude give me three or four options, and I give it instructions (for example, "The right side of this nebula has too much red"). Claude takes my instructions, updates the files and presents me with three or four new options.

This allows me to create eight to 12 images for comparison in the time it used to take me to manually process one image. I can also have Claude remember specific actions so it doesn't make the same mistake twice.

One of the goals of this blog is to show how my processing has improved over time.
