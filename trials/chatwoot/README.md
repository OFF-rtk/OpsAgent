# Trial: what can Chatwoot really do?

`trial.py` takes OpsAgent's place for a minute: invented customers write, the notices arrive, and the script checks the
signature, reads, replies, writes a private note and assigns to a person. It also answers some notices badly on purpose, to
see which ones Chatwoot repeats, and looks into the inbox as the staff member. What came back is in [docs/integrations/chatwoot.md](../../docs/integrations/chatwoot.md).
Run it again after every new version of Chatwoot.

## Run it

Start Chatwoot first ([helpdesk/README.md](../../helpdesk/README.md)). Nothing else may listen on port 8000. Then, from the
repository's main folder:

```bash
python trials/chatwoot/trial.py
```

This leaves out the browser, and says so. For the browser part, install Playwright once, outside the repository (about 300 MB):

```bash
python -m venv ~/.local/share/opsagent-trial-browser
~/.local/share/opsagent-trial-browser/bin/pip install playwright==1.66.1
~/.local/share/opsagent-trial-browser/bin/playwright install chromium --only-shell
```

and run the trial with it:

```bash
~/.local/share/opsagent-trial-browser/bin/python trials/chatwoot/trial.py
```

"did not work" for the read-only key is expected (D-100). Every other ability must say "worked".

## What it saves

`last-run/`, which git ignores, gets the results, pictures of the chat window and of the staff's inbox, and Chatwoot's answers. The answers have every
text, name, address and number replaced before they reach the disk. The ones worth keeping are in `examples/`, for the tests
of later issues:

- The same number always gets the same replacement, so the files still fit together. The replaced numbers are **not** in
  order; the order of a list is the real one.
- A replaced notice no longer fits its signature. A test signs the example itself, with a secret of its own.

Tests of the scripts, which need no Chatwoot: `uv run --with pytest pytest helpdesk trials/chatwoot`
