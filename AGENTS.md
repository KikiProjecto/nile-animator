# Working on Nile Animator

- Read `SKILL.md` and the relevant guide before production or package changes.
- Keep the current user's requested duration, language and actual 2D/3D technique.
- Preserve the byte-identical source snapshots under `references/`; adapt portable
  behavior in root helpers/docs, and record deliberate source refreshes in manifests.
- Do not run an upstream source's setup, updater, uploader or publisher implicitly.
- Do not add secrets, accounts, private chat history, environments, dependency
  trees, weights, process state or restricted standalone stock media to the package.
- Use `python3 scripts/verify_package.py` and `python3 -B -m unittest discover -s tests`.
- Use the actual renderer and a final-container check for production claims.
- Preserve existing user work. No git contribution commands unless the current user
  explicitly authorizes executing them; a handoff document is not authorization.
