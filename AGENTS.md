# Repository instructions

Never proactively merge code into main. Use a task branch and a ready, non-draft pull request.

Agents install skills/easy-github/ directly. Edit its instructions and metadata in place. Keep a single SKILL.md entry point and identical root and Skill LICENSE files. Keep runtime scripts, generated files and developer tests out of the installation directory.

Leave business code generation to the host coding tool. Preserve the pinned recovery links for existing records. Never bypass or weaken the GitHub adapter's test-repository, delivery or exact-version checks. Do not commit credentials, runtime state, or personal run evidence.

English is the maintained source for default documentation, Skill instructions, and UI metadata. Keep Simplified Chinese translations and language-switch links in sync when changing user-facing behavior. The Skill should converse in the user's language and preserve machine identifiers and user content.

Run relevant tests with python3 -m unittest discover -s tests -v. Local fixture operations are simulations; do not describe them as real multi-user approval or real external AI execution.
