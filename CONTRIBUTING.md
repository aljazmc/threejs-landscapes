# Contributing

Thanks for your interest in contributing to this project! Here is how you can help.

## Reporting Bugs

Before creating a new issue, please check the existing issues to make sure it hasn't already been reported. If it hasn't, open a new issue and include:

- A clear, descriptive title
- Steps to reproduce the bug
- Expected behavior vs. what actually happened
- Screenshots or error logs (if applicable)

## Suggesting Features

If you have an idea for a new feature or improvement, open an issue to discuss it first. Describe the problem you are trying to solve and how your idea would help.

## Submitting Pull Requests

1. **Fork** the repository and create a new branch from `main` (e.g., `git checkout -b fix/your-issue-name`).
2. **Make your changes** and keep them focused on a single bug or feature.
3. **Test your code** to make sure everything works and existing tests pass.
4. **Commit your changes** with a clear, descriptive message.
5. **Open a Pull Request** against the `main` branch and briefly explain what you changed and why.

## CI on localhost

CI runs on `ubuntu-latest` on GitHub. [act](https://github.com/nektos/act), e.g. as the `gh act` extension of the GitHub CLI, runs the same jobs on localhost, the scripts in [aljazmc/actions-alpine](https://hub.docker.com/r/aljazmc/actions-alpine) and the build in [aljazmc/chromium-alpine](https://hub.docker.com/r/aljazmc/chromium-alpine), with Alpine's Chromium:

```sh
gh act               # in the Alpine images, on Node 26
gh act -j scripts    # one job
.github/act.sh       # in the Alpine images and, if they fail, in the Debian ones
```

act can't fall back to other images, so only `.github/act.sh` tries `aljazmc/actions-debian` and `aljazmc/chromium-debian`.

Nothing is versioned, released or published there.

## Code Style

Please follow the existing code style and formatting used in the repository. Update comments and documentation if you change how things work.
