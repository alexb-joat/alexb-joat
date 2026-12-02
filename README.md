<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/terminals-still.svg">
  <img alt="Three terminal windows, Linux, macOS and Windows. They introduce Alex Bubnov, AI engineer in Novi Sad, show the router's test result (205 of 315 held-out prompts, 65%, against 37% with keywords only) and list four tools. In each window someone tries to erase the system, an angry face refuses, and a face in nerd glasses says: use the code and agents with caution." src="assets/terminals.svg" width="846">
</picture>

I build AI tools and then check whether they work. My LLM router gets the route right for 65% of its test prompts. I published the other 35% too.

This page is written like my project READMEs, limits included.

<details>
<summary><h2>Quick start</h2></summary>

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/quick-start-still.svg">
  <img alt="A terminal running trioditis serve, an example session. Three requests arrive: code goes to local-coder on Ollama because an email address was found and kept local; reasoning goes to gpt on OpenAI; quick goes to local-general on Ollama." src="assets/quick-start.svg" width="720">
</picture>

```sh
pipx install trioditis
```

That's [Trioditis](https://github.com/alexb-joat/trioditis), an LLM router: one OpenAI-compatible endpoint that picks a route and a model for each prompt. Prompts its privacy detectors flag stay on local models.

Not ready to install anything? Read [the route study](https://github.com/alexb-joat/trioditis/blob/main/docs/route-accuracy.md) first: how often the router is right, and how we know.

</details>

<details>
<summary><h2>What's measured</h2></summary>

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/measured-still.svg">
  <img alt="Two grids of 315 squares, one per held-out prompt. Router: 205 filled, 65%, 95% interval 60 to 70%. Keywords only: 116 filled, 37%." src="assets/measured.svg" width="720">
</picture>

| Question | Result |
| --- | --- |
| Does the router send each prompt to the right route? | **65%** (95% interval 60–70%), against 37% with keywords only |

315 held-out prompts. The test that chose the router's setting was written down before the prompts existed and ran once. A second, blind labelling agreed on 308 of 315 (Cohen's kappa 0.97). [Method, data and misses](https://github.com/alexb-joat/trioditis/blob/main/docs/route-accuracy.md).

</details>

<details>
<summary><h2>Built in the open</h2></summary>

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/built-still.svg">
  <img alt="Four cards, one per tool, each with its current version and where to get it: trioditis and lunete and ninshubur on PyPI, euboulia on Firefox Add-ons." src="assets/built.svg" width="720">
</picture>

Four tools, all started in October 2026, each named after a helper from an old story.

**[Trioditis](https://github.com/alexb-joat/trioditis)** · the LLM router above, on PyPI.<br>
<sub><i>Hecate of the three ways, who stands where the road splits.</i></sub>

**[Lunete](https://github.com/alexb-joat/lunete)** · a live view of what an AI coding agent does in your project, on your own machine, with replay and a review list for the risky things you didn't do yourself.<br>
<sub><i>The damsel in Chrétien de Troyes' Yvain who gets the hero out of a trap.</i></sub>

**[Euboulia](https://addons.mozilla.org/en-US/firefox/addon/euboulia/)** · a Firefox extension that suggests the best-value model for the prompt you're typing. Nothing you type leaves the browser.<br>
<sub><i>Εὐβουλία: good counsel, the virtue of deciding well before acting.</i></sub>

**[Ninshubur](https://github.com/alexb-joat/ninshubur)** · a crawler that reads only sources a person has admitted, keeps only declared fields, and fails closed.<br>
<sub><i>The Sumerian messenger who did exactly what was asked, nothing more.</i></sub>

</details>

<details>
<summary><h2>Before this</h2></summary>

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/before-still.svg">
  <img alt="LeadGet, a five-person B2B outbound agency, January 2025 to December 2026, Director of Technology. Three tiles: over a million emails measured; gateway bounces traced to a cause; an LLM sorts replies and a person reviews." src="assets/before.svg" width="720">
</picture>

Director of Technology (Automation & Integrations) at LeadGet, a five-person B2B outbound agency, Jan 2025 – Dec 2026. I measured over a million emails of sending history, traced corporate-gateway bounces to their cause, and built an LLM workflow that sorts replies into the CRM with a person reviewing.

</details>

<details>
<summary><h2>Known limits</h2></summary>

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/limits-still.svg">
  <img alt="The face in nerd glasses pushes them up and says: 5 known limits, below. Read them before you trust the numbers." src="assets/limits.svg" width="720">
</picture>

- **Claude Code writes much of my code**, and my job is to doubt it: I decide what gets built, what it may touch and how we'd know it's wrong.
- **The router is wrong about one time in three.** [The study](https://github.com/alexb-joat/trioditis/blob/main/docs/route-accuracy.md) shows where the misses go.
- **The test prompts are synthetic**, in English and written by a language model. Your own prompts will give a different number.
- **One maintainer**, in Novi Sad, Serbia (CET). If something breaks, an issue is a favour, not a complaint.
- **What I can't do yet** would make a longer page than this one. It is what it is.

</details>

Python, TypeScript, Linux · [LinkedIn](https://www.linkedin.com/in/alexbjoat)

<!--
You opened the source. Good instinct.
Nothing is hidden here except this note: every number above links to its method.
The terminals and the tool cards rebuild themselves from PyPI once a day: tools/build_terminals.py.
-->
