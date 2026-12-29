# Repository instructions

Never proactively merge code into main. Use a task branch and a ready, non-draft pull request.

Agents install skills/easy-github/ directly. Edit its instructions and metadata in place. Keep a single SKILL.md entry point and identical root and Skill LICENSE files. Keep runtime scripts, generated files and developer tests out of the installation directory.

Leave business code generation to the host coding tool. Preserve the pinned recovery links for existing records. Never bypass or weaken the GitHub adapter's test-repository, delivery or exact-version checks. Do not commit credentials, runtime state, or personal run evidence.

Maintain one English SKILL.md for all languages and keep UI metadata in English. Keep the English and Simplified Chinese homepages, examples and their language links in sync. The Skill should converse in the user's language and preserve machine identifiers and user content.

Run relevant tests with python3 -m unittest discover -s tests -v. Local fixture operations are simulations; do not describe them as real multi-user approval or real external AI execution.

For behavior changes, use `skill-creator` to evaluate `skills/easy-github/SKILL.md` with the relevant cases in `evals/evals.json`. Give the executor only each prompt and the Skill. Grade the simulated actions and replies in both languages against `expectations`. Keep runs offline and save results outside the repository.
