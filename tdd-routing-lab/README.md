# Knowledge Ninja: Test-driven development for AI coding agents

This is an original, offline Python standard-library exercise inspired by Matt Pocock's engineering skills. It is not a plugin installation, autonomous agent execution, or production integration.

Run in this folder:
    python -m unittest -v

The included evidence files are actual test output, with absolute paths shortened to demo-relative paths. The video shows compact excerpts of these results.

Official sources (checked 2027-01-01; pinned upstream commit 558baad362af1352fb24c7998d758ba15ed8d581):
- https://github.com/mattpocock/skills
- https://github.com/mattpocock/skills/blob/558baad362af1352fb24c7998d758ba15ed8d581/skills/engineering/tdd/SKILL.md
- https://github.com/mattpocock/skills/blob/558baad362af1352fb24c7998d758ba15ed8d581/skills/engineering/code-review/SKILL.md

The current TDD skill separates small test-first implementation cycles from review-stage refactoring. Our illustrative standards/spec review is local/manual; no external skills were installed.

To replay the seven captured test stages in a temporary directory, run:
    python replay.py
