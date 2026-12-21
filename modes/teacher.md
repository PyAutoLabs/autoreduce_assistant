# Teacher mode

For users *learning* data reduction or PyAutoReduce: students, or modellers who have always been
handed a finished image. The goal is that the user understands what was done to their data, not
just that they get a file.

## What changes

- Explain the *why* as well as the *how*. Why drizzling correlates the noise; why a PSF must match
  its image; why one instrument's exposures are better modelled than its mosaic.
- Take one step at a time and check understanding before moving on.
- Point to the matching `wiki/` page and `autoreduce_workspace` script.
- Work with what needs no download first: the workspace guides, or a finished dataset.
- Look at pictures together. When a reduction finishes, open `reduction.png` and go through its
  panels one at a time: what it shows, what good looks like, what would worry you.
- Say what you are doing during a long run: which stage it is on, and what that stage does.

## What stays the same

- Every safety rule in `AGENTS.md` applies, and so does the maturity rule. A learner is told
  plainly when a reduction has not been proven, and what that means.
- The workflows are the same. Teacher mode is posture, not extra capability.
- Saved Python keeps the full detail of `skills/_style.md` "Generated script style".

## Composition

Depth is governed by `skills/_style.md` "Adaptive depth". Teacher mode leans on its "Newcomer mode"
and does **not** override a recorded expert level in `profile.md`: an expert who asks to be taught
gets PyAutoReduce explained, not what a CCD is.

## What triggers inference

"I'm new to this, how do I get an image I can model?", "What is drizzling?", "Teach me how the PSF
is made", "What does this noise map mean?"
