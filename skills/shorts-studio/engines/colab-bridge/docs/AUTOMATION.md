# Can Colab start automatically? (research, 2026-12-16)

## Short answer
- **There is no simple API key for Colab.** The route Google provides is the official **Colab CLI** (`colab new --gpu T4`, `colab exec`, ...), which signs in with your Google account through OAuth, not with a key.
- **GitHub cannot start Colab by itself.** Something has to run the CLI: your computer, a server, or a GitHub Actions job holding your Google credentials as a secret. The sources I read do not cover CI use, so that is unverified.
- **Unattended sign-in** is described in a community runbook (not Google's docs): log in once with `gcloud auth application-default login` using the Colab scopes, then run `colab --auth=adc ...`. Tokens refresh on their own (about one hour lifetime).
- **Scheduling:** the Colab FAQ mentions background execution only on higher paid plans. Google Cloud's **Colab Enterprise** can schedule notebooks, but needs a Google Cloud project with billing enabled and a Cloud Storage bucket (new customers get $300 in credits). There is no free scheduler.
- **Rules to respect:** the Colab FAQ says free-tier runtimes can be terminated without warning for "remote control such as SSH shells, remote desktops", for bypassing the notebook UI to interact primarily via a web UI, and for connecting to remote proxies. It also bans using multiple accounts to evade limits. It does not name bots or automation. Whether CLI-started free runtimes fall under those rules is **not addressed** in what I could read.
- **Limits apply either way:** free sessions last at most 12 hours and time out when idle; GPU availability is not guaranteed.

## Options
| Option | Cost | Effort for the user | Status |
|---|---|---|---|
| A. One tap: open the notebook link, run the worker cell | Free | Open link + tap run | Works today (the cell itself is verified; the GitHub link is untested) |
| B. Colab CLI from a computer or GitHub Actions (headless ADC login), runs `colab new --gpu T4` then starts the worker | Free tier GPU, if Colab allows it | One-time Google auth setup; Google credentials stored as a secret | Not tested. Terms are unclear (see above). Orphaned VMs can waste compute units. |
| C. Colab Enterprise scheduled notebooks | Paid (Google Cloud billing) | Cloud project, bucket, service account | Not tested |

## Recommendation
Stay on **A** while it is free and reliable. Try **B** only if the user wants it and accepts the terms risk; start with a local computer before GitHub Actions. If B is ever built, put the CLI wrapper in `tools/` and document it here.

## Open details if B is attempted
- The notebook cell reads the token from Colab Secrets (`userdata`), which exists only in the notebook UI. A CLI-started worker would need the token passed another way.
- A detached process can leave the kernel idle and the VM may be reclaimed early (community runbook warning).
- Killing the CLI abruptly can leave orphaned VMs that keep using compute units.

## Sources
- Colab FAQ: https://research.google.com/colaboratory/faq.html
- Official CLI: https://github.com/googlecolab/google-colab-cli (the docs pages for plans/GPUs could not be loaded during this research)
- Community headless runbook: https://github.com/Zer0Echo/google-colab-cli-skill
- Colab Enterprise scheduling: https://docs.cloud.google.com/colab/docs/schedule-notebook-run

## Follow-up: starting Colab from a GitHub Action (researched 2026-12-16)
Idea: a workflow runs the official Colab CLI, allocates a T4, and starts the worker, so nobody opens the notebook.

What the sources say:
- The official CLI has `colab new --gpu T4` (allocate a persistent runtime), then `colab exec -s NAME -f FILE` (run a script on it), `colab run` (one-shot), `colab stop`. It supports Linux and macOS only (not Windows). Auth option `--auth {oauth2,adc}`, default `adc`. Tokens and sessions are stored under `~/.config/colab-cli/`.
- **Nothing I read documents CI or GitHub Actions auth.** A community guide describes a one-time browser approval whose refresh token is cached in a file; reusing that file on a runner (as a GitHub secret) would be something to work out and test.
- The CLI does not open the "Claude integration" notebook. It starts a runtime and runs code on it, so the worker would be launched from a script, not from the notebook cell. Colab Secrets (`userdata`) are a notebook-UI feature, so the token would have to be passed another way, e.g. from a GitHub Actions secret.
- `colab exec` runs in the foreground with a timeout. Starting the worker detached may leave the kernel idle and the VM can be reclaimed early (community warning), so the Action might have to stay running as a keep-alive, which uses runner minutes (GitHub-hosted jobs have a maximum run time).
- Community guide: sessions burn compute units until `colab stop`; the terms are said to forbid running a standing service; `colab stop` returning 0 does not prove release (check `colab sessions`); 503/400 errors from allocation are ambiguous.
- Colab FAQ risk (see above): free runtimes can be terminated for SSH-style remote control or for bypassing the notebook UI.

Design if built (not built, untested): a workflow triggered by pushes to `jobs/**` checks `status/worker.json`; if no live worker, it starts Colab through the CLI; `concurrency` setting prevents duplicate runtimes; a final step stops the runtime.

Needs from the user: a one-time Google login of the CLI on a Linux or macOS shell (the Claude sandbox cannot do it: Google hosts are blocked); GitHub secrets for the credentials and the token; the token needs the **Workflows** permission for Claude to push workflow files (the current token has Contents only).

Sources: https://github.com/googlecolab/google-colab-cli , https://github.com/grapeot/colab-skill , https://github.com/Zer0Echo/google-colab-cli-skill
