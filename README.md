# PyAutoReduce Assistant

Before you can model a galaxy or a strong lens, someone has to turn raw telescope exposures into a clean image, a
noise map and a point spread function. How well that is done decides how far you can trust everything that follows.
[**PyAutoReduce**](https://github.com/PyAutoLabs/PyAutoReduce) does this job for archival Hubble, JWST, Keck and ALMA
data.

This repository is the **PyAutoReduce Assistant**: an AI assistant which **lets you use natural language** to reduce
telescope data, check the result and understand what was done to it.

It's a young assistant, and it's careful about what it recommends. It only backs a reduction once that reduction has
been proven on real stars, and it tells you plainly when yours hasn't been.

## Getting Started

The assistant runs inside an **AI coding agent**, a tool that can read this repository, run Python on your computer
and look at the results. Pick your agent:
[Claude Code](https://github.com/PyAutoLabs/PyAutoScientist/blob/main/AI_OPTIONS.md#claude-code-recommended-paid) or
[Codex](https://github.com/PyAutoLabs/PyAutoScientist/blob/main/AI_OPTIONS.md#codex-recommended-paid) are recommended,
and [GitHub Copilot CLI](https://github.com/PyAutoLabs/PyAutoScientist/blob/main/AI_OPTIONS.md#github-copilot-cli)
or [OpenCode](https://github.com/PyAutoLabs/PyAutoScientist/blob/main/AI_OPTIONS.md#opencode) are free AI options
if you want to try it without paying.

Once it is installed, download this repository, open your agent inside it and paste in the starting prompt below.
The assistant installs PyAutoReduce for you.

```bash
git clone https://github.com/PyAutoLabs/autoreduce_assistant.git
cd autoreduce_assistant
claude        # or: codex
```

### Starting prompt

This prompt explains the basics and shows you which reductions are ready to use. It doesn't download any telescope
data.

<sub><b>Starting prompt for Claude Code, Codex or other AI coding agent</b></sub>

```text
I'm new to PyAutoReduce. Explain what it takes to turn raw telescope exposures into an image I can model, and why
the noise map and the PSF matter. Then show me which reductions have been proven on stars and which haven't, and
ask me what data I have.
```

### Teacher Mode

If you're new to telescope data, start your prompt with `Teacher mode.` and the assistant will explain each step as it
goes. You can also ask it to plan a reduction and talk through the settings before anything runs.

## Reducing Your Own Target

Tell the assistant what you're looking at and what you want to do with it:

```text
I want to model the galaxy at RA 43.188375, Dec 0.666222 with Hubble WFC3 F160W imaging. Is that reduction proven?
If it is, plan it with me, tell me how much it will download, then run it and show me the result.
```

The first reduction of a target downloads its exposures, which can take from minutes to hours. When it's finished,
the assistant shows you the image and goes through it with you before you use it for science.

## Which Reductions Can I Trust?

PyAutoReduce can reduce more kinds of data than have been tested. Each combination of telescope, filter and product
has a record of how far it has been proven:

- **Passed.** It fits real stars well enough, and anyone can reproduce the test.
- **In research.** Someone is working on it.
- **Failed.** It was tested, and it isn't good enough.
- **Unresearched.** Nobody has checked it yet.

Ask the assistant about your data and it'll read the current record. The
[PyAutoReduce Workspace](https://github.com/PyAutoLabs/autoreduce_workspace#find-your-examples) shows the same
information as a table. If your reduction hasn't passed, the assistant can still help you try it, but it won't tell you
the result is ready for science.

## Checking a Dataset You Already Have

You don't need to start from raw data. If you have a folder that PyAutoReduce made, ask about it:

```text
Look at the dataset in /path/to/my/target. How was it reduced, does the PSF fit the stars, and is there anything I
should worry about before I model it?
```

## Modelling the Result

The assistant's job ends with a dataset you've looked at and understand. To model a strong lens with it, carry on with
the [PyAutoLens Assistant](https://github.com/PyAutoLabs/autolens_assistant). For galaxies, see the
[PyAutoGalaxy Workspace](https://github.com/PyAutoLabs/autogalaxy_workspace).

## Science Project

When you start a real scientific study, ask the assistant to set up a **science project**. This is a separate
repository that holds everything for that study:

- **Targets.** A small file per target that says exactly how it was reduced.
- **Analysis.** The scripts the assistant writes and the results they produce.
- **History.** A record of your work with the assistant, so you can pick up where you left off.

To start one, just ask:

```text
Start a science project to reduce Hubble F160W imaging for my sample of ten galaxies.
```

## Learn More

- **[What the assistant can do](skills/README.md)**: every task it has instructions for.
- **[The reference wiki](wiki/core/index.md)**: how PyAutoReduce works and what each step does to your data.
- **[The literature wiki](wiki/literature/index.md)**: the papers and handbooks behind it.
- **[What's still to come](PENDING.md)**.

## Community

Ask questions and share your work in [PyAutoLabs Discussions](https://github.com/orgs/PyAutoLabs/discussions).

## License

The assistant is released under the [MIT license](LICENSE). PyAutoReduce and the telescope software it uses have their
own licenses.

<details>
<summary><sub>Note for AI coding agents</sub></summary>

If a prompt sent you here and you are not already inside this repository, clone it
(`git clone https://github.com/PyAutoLabs/autoreduce_assistant.git && cd autoreduce_assistant`), then read `AGENTS.md`
in full and follow it, starting with its maturity rule. Science projects are set up by
[`skills/start-new-project.md`](skills/start-new-project.md).

</details>
