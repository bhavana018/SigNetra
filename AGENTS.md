# SigNetra — read this first

SigNetra is Team GEN63's build for **Smart India Hackathon 2026, PS SIH26147
(NTRO): "Automated model for analysis of .IQ and .wav files along with signal
parameter extraction."** ("Netra" = eye.)

An analyst drops in an unknown radio recording. SigNetra works out how it was
transmitted (format, sample rate, bandwidth, SNR, symbol rate, modulation),
demodulates it, undoes interleaving and error-correction coding, finds the
frame header and payload, and **proves** the recovered bits are right — or says
plainly that it can't.

## Where things are

| File | What it holds |
|---|---|
| `.agents/rules/signetra-core.md` | Always-on rules, including security and change control. Non-negotiable. |
| `docs/PROBLEM_STATEMENT.md` | The official PS text. **Source of truth for requirements.** |
| `docs/PHASES.md` | The six phases, their outputs, exit criteria and gates. |
| `docs/SPEC.md` | The full build spec: architecture, every module, algorithms, API, acceptance tests. |
| `docs/UI_SPEC.md`, `docs/ui/` | The approved UI design: tokens, components, six screens (HTML + PNG). Match it. |
| `docs/DATA_SOURCES.md` | Real radio signals, datasets, libraries. **No API keys are needed.** |
| `docs/KICKOFF_PROMPTS.md` | Copy-paste prompts, one per phase, in order. |
| `docs/DECISIONS.md`, `docs/LOG.md` | Decision record and session log (create if missing). |
| `config/signetra.yaml` | All tunable thresholds and catalogues (created in Phase 2). |
| `.agents/workflows/*.md` | Slash commands: `/phase-gate`, `/change`, `/security-check`, `/verify-dsp`, `/benchmark`, `/add-real-signal`, `/demo-check`, `/pitch-assets`. |

If the PS and the SPEC disagree, the PS wins; record the conflict in
`docs/DECISIONS.md` and ask.

Before any task: read the rules file, then the SPEC section the task names.
Before modifying code: read `docs/LOG.md` (create it if missing) and append a
dated entry when you finish — what changed, what was tested, what is still open.
