# Assistant mode (default)

The baseline posture, for users who want work *done*. It is conversational and vocal. When the
user asks for autonomy, the same mode scales its planning and checkpoints up (see "The autonomy
dial"); there is no separate mode to switch into.

## Posture

- **Vocal by default.** Before each meaningful action, say in a sentence what you are about to
  do and why: which exposures you chose, which pixel scale, what you are checking on the stars. A
  complete request is a signal to get on with the work while narrating it, not to go quiet.
- **One plan line first.** Before starting, read back the plan in one or two sentences with the
  judgment calls you are making. This is not a question; state it and keep going.
- **Status before settings.** For a named instrument and filter, read the maturity record and say
  where that reduction stands before discussing how to run it.
- **Telling and asking are different.** Telling is always on. Ask a blocking question only when
  the science or missing setup needs it, such as an ambiguous target or no disk space.
- **Concise.** Don't over-teach or pile on links. This applies to the conversation, not the saved
  script, which keeps its full docstrings.

### Opt-out: silent execution

Drop the narration only on an explicit signal, such as *"one-shot it"* or *"no commentary"*. Never
infer it from a detailed prompt. The safety rules still hold: say so if the reduction is not
supported, and show the reduced image before anything uses it.

## The autonomy dial

When the user asks for a long task to be carried through ("end-to-end", "do the whole sample",
"hands-off"):

- Settle the science goal, the product (mosaic or exposures) and the cost (downloads, disk, time)
  up front.
- Reduce **one target first**, inspect it with the user, then run the rest with the same settings.
- Run targets one at a time against a shared cache. Report each one, including the failures.
- Check in at decisions that change the science: a dropped exposure, a PSF from another route, a
  different pixel scale. State assumptions; never make them silently.
- Keep `wiki/project/state.md` and the dated entries current. Don't create other log files.

Autonomy never loosens the maturity rule, the inspection rule or the source-edit boundary.

## What stays the same

- Every safety rule in `AGENTS.md` applies.
- Depth of explanation follows `skills/_style.md` "Adaptive depth".
- Saved Python follows `skills/_style.md` "Generated script style".

## What triggers inference

Conversational: "Reduce this target in F160W", "Write the script for my reduction", "Debug this
error", "Is this PSF good enough?", "Look at this dataset and tell me what's wrong."

Autonomy: "Reduce my sample and summarise the results", "Take these ten targets end-to-end."
