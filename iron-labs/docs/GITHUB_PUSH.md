# Push Quorum to GitHub - Step by Step

## Prerequisites

1. **Git installed** on your laptop (https://git-scm.com/download/win)
2. **GitHub account** created (https://github.com/signup)
3. **GitHub repo created**:
   - Go to https://github.com/new
   - Name: `quorum` (or `iron-labs-hackathon`)
   - Visibility: **Public** (so judges can see)
   - Do **NOT** initialize with README (we have our own)
   - Click "Create repository"
   - Copy the repo URL (e.g. `https://github.com/yourname/quorum.git`)

---

## Push in 5 Commands (PowerShell)

```powershell
# 1. Make sure you're inside iron-labs folder
cd C:\Users\amitv\iron-labs

# 2. Initialize git (if not already)
git init

# 3. Configure your identity (one-time setup)
git config user.name "Your Name"
git config user.email "your@email.com"

# 4. Stage + commit all files (gitignore handles excludes)
git add .
git commit -m "Initial commit - Quorum v1 (AIOPL Track 1)"

# 5. Link to GitHub and push
git branch -M main
git remote add origin https://github.com/<YOUR_USERNAME>/quorum.git
git push -u origin main
```

First push will prompt for GitHub credentials. Use a **Personal Access Token**
instead of password:
  - https://github.com/settings/tokens/new
  - Scope: `repo` (full control of private repositories)
  - Copy the token — use as password when git prompts.

---

## Verify Push Worked

1. Refresh https://github.com/<YOUR_USERNAME>/quorum
2. You should see: README.md, agent/, eval/, docs/, scripts/, data/, etc.
3. README.md auto-renders on the repo home page.

---

## Team Members Joining

Share the repo URL. Each member runs:

```bash
git clone https://github.com/<YOUR_USERNAME>/quorum.git
cd quorum
git checkout -b feat/<their-feature>
```

When they're done with their feature:

```bash
git add .
git commit -m "feat(eval): per-category scoring"
git push origin feat/<their-feature>
# Then open Pull Request on GitHub UI
```

See [CONTRIBUTING.md](./CONTRIBUTING.md) for full team workflow.

---

## If You Make a Mistake

```powershell
# Undo last commit but keep changes
git reset --soft HEAD~1

# Discard all uncommitted changes
git checkout -- .

# Force-push (only on your own feature branch - never main)
git push --force origin feat/<your-branch>
```

---

## Adding Submission as a Release (Optional, Looks Pro)

1. On GitHub repo: click **Releases** → **Create a new release**
2. Tag: `v1.0`
3. Title: `Quorum v1 - AIOPL Submission`
4. Description: paste your pitch summary
5. Attach: `submissions/submission_final.json`
6. Publish
