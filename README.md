<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/terminals-still.svg">
  <img alt="Three terminal windows, Linux, macOS and Windows. They introduce Alex Bubnov, AI engineer in Novi Sad, show the router's test result (205 of 315 held-out prompts, 65%, against 37% with keywords only) and list four tools. In each window someone tries to erase the system, an angry face refuses, and a face in nerd glasses says: use the code and agents with caution." src="assets/terminals.svg" width="846">
</picture>

Hi, I'm Alex. Four open-source tools for working with language models live here, all started in October 2026. The router even comes with a published study of its own mistakes.

This page is written like my project READMEs, limits included.

<details>
<summary><h2>Quick start</h2></summary>

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/quick-start-still.svg">
  <img alt="A terminal running trioditis serve, an example session. Three requests arrive: code goes to local-coder on Ollama because an email address was found and kept local; reasoning goes to gpt on OpenAI; quick goes to local-general on Ollama." src="assets/quick-start.svg" width="720">
</picture>

```sh
pipx install trioditis
trioditis init --dir ~/trioditis && cd ~/trioditis
trioditis serve     # http://127.0.0.1:8787/v1, localhost only
```

That starts [Trioditis](https://github.com/alexb-joat/trioditis). Point any OpenAI-compatible client at it: it chooses a route and a model for every prompt, and anything its privacy detectors flag is kept on a local model. It expects [Ollama](https://ollama.com/download) with a few local models first: one line, in [step 1 of its quick start](https://github.com/alexb-joat/trioditis#quick-start).

Rather see a decision before trusting it with anything? `trioditis explain "Why does my python function raise KeyError?"` shows where that prompt would go and why, without calling any model.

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

How the number was made: 315 held-out prompts. The test that chose the router's setting was fixed in writing before those prompts were made, then run once. Every prompt was labelled a second time, blind, and 308 of 315 labels matched (Cohen's kappa 0.97). [The study](https://github.com/alexb-joat/trioditis/blob/main/docs/route-accuracy.md) has the method, the data and the misses.

Your prompts will score differently. To get your own number, put some in a CSV with the columns `prompt` and `expected_route` and run `trioditis eval-routes --labels your-prompts.csv`: accuracy with its interval, per route, no chat model called.

</details>

<details>
<summary><h2>Built in the open</h2></summary>

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/built-still.svg">
  <img alt="Four cards, one per tool, each with its current version and where to get it: trioditis and lunete and ninshubur on PyPI, euboulia on Firefox Add-ons." src="assets/built.svg" width="720">
</picture>

Each is named after a helper from an old story, and each can be tried today.

**[Trioditis](https://github.com/alexb-joat/trioditis)** · the router from the quick start.<br>
<sub><i>Hecate of the three ways, who stands where the road splits.</i></sub>

**[Lunete](https://github.com/alexb-joat/lunete)** · watch an AI coding agent work in your project as it happens, replay it later, and get a review list of the risky things it did that you didn't. `pipx install lunete`, then `lunete watch ~/projects/my-app`: it opens in your browser with a short tour, on your own machine.<br>
<sub><i>The damsel in Chrétien de Troyes' Yvain who gets the hero out of a trap.</i></sub>

**[Euboulia](https://addons.mozilla.org/en-US/firefox/addon/euboulia/)** · while you type into a chat site, it suggests the best-value model for that prompt, so the biggest model isn't spent on the smallest question. Nothing you type leaves the browser. Firefox 142 or later.<br>
<sub><i>Εὐβουλία: good counsel, the virtue of deciding well before acting.</i></sub>

**[Ninshubur](https://github.com/alexb-joat/ninshubur)** · a crawler that only reads sources a person has admitted, keeps only the fields it declared, and fails closed. From a clone, `ninshubur run --replay tests/samples` runs the real pipeline on the shipped samples, offline.<br>
<sub><i>The Sumerian messenger who did exactly what was asked, nothing more.</i></sub>

</details>

<details>
<summary><h2>Before this</h2></summary>

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/before-still.svg">
  <img alt="LeadGet, a five-person B2B outbound agency, January 2025 to December 2026, Director of Technology. Three tiles: over a million emails measured; gateway bounces traced to a cause; an LLM sorts replies and a person reviews." src="assets/before.svg" width="720">
</picture>

Director of Technology (Automation & Integrations) at LeadGet, a five-person B2B outbound agency, Jan 2025 – Dec 2026. A lot of the job was making email behave: measuring over a million emails of sending history, finding out why corporate gateways bounced us, and having an LLM sort the replies into the CRM, with a person checking its work.

</details>

<details>
<summary><h2>Known limits</h2></summary>

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/limits-still.svg">
  <img alt="The face in nerd glasses pushes them up and says: 5 known limits, below. Read them before you trust the numbers." src="assets/limits.svg" width="720">
</picture>

- **Claude Code writes much of the code here**, as the co-author lines in the history say. My part: what to build, how far it may reach, and which tests would catch it being wrong.
- **The router is wrong about one prompt in three**: 110 of 315, and 65 of those go to `quick`, the default route. [The study](https://github.com/alexb-joat/trioditis/blob/main/docs/route-accuracy.md) shows where the others go.
- **The test prompts are synthetic**, in English and written by a language model; `eval-routes` above is how you check yours.
- **One maintainer**, in Novi Sad, Serbia (CET). Every human commit is mine, and the only other contributor GitHub lists is Dependabot. Room for one more: issues and questions are welcome.
- **Young code.** Nobody has run these tools for a year yet, me included. Expect rough edges, and tell me where they cut.

</details>

Python, TypeScript, Linux · [LinkedIn](https://www.linkedin.com/in/alexbjoat)

<!--
You opened the source. Good instinct.
Nothing is hidden here except this note: every number above links to its method.
The terminals and the tool cards rebuild themselves from PyPI once a day: tools/build_terminals.py.
-->
