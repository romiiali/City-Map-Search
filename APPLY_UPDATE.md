# Applying the Phase II integration update

This update is based on the supplied master ZIP (commit d01b78d52c4a7800b9a2ba11dc3970d89621aad1). It has not been pushed.

1. In the Git-connected folder, run git status. Save any local changes before changing branches.
2. Run git switch master; then git pull --ff-only origin master.
3. Run git switch -c shehab-phase2-integration.
4. Extract the integration update ZIP directly into the repo root. Review the changed files. The only existing source files replaced are main.py and tests/tune_hc_sa.py. The original core algorithms and problem.py are unchanged.
5. Run python -m pip install -r requirements.txt; python main.py; python bonus.py; python -m tests.test_integration; python tests/test_genetic.py.
6. Run git status, stage the intended files only, review git diff --cached --stat, commit and push the branch. Create a PR into master.
7. Add the confirmed member names/IDs and the recorded team video before final submission.

If master has changed since this ZIP, review differences before copying the update.
