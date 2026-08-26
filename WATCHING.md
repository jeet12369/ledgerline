# Watching the agent work

The agents are editing **this** checkout — not a copy that gets pushed later. What you are looking at is
the working tree they are changing, on the branch the ticket is about.

## The terminal

A terminal titled **Watch the agent** opens by itself and attaches to the session the agents run every
command in. If you closed it, or opened a different terminal:

```bash
watch-agent          # or: tmux attach -t agentforge
```

Scroll with the mouse wheel. (Not `-r`: a read-only client cannot send tmux any input at all, including
the mouse, so the wheel stops working and you can only see the last screenful.)

You will see each command as it is run and every test as it scrolls, including the counts:

```
$ cd /workspaces/ledgerline && ( python -m pytest tests/ -q ) 2>&1 | tee /tmp/af-out.12
........................................................................ [ 49%]
146 passed in 0.42s
```

## The editor

Files open by themselves as the run reaches them — the test being written, then the module being blamed
with the cursor on the line, then the fix. Leave a file open and it updates underneath you.

## Source Control

Modified files appear as the agents write them. The diff there is the diff that becomes the pull request.

## What you are seeing, in order

```
triage          reads the ticket and classifies it
reproduction    runs the repository's own tests — they PASS, because none of them covers this bug,
                which is why it reached production in the first place
repro_author    WRITES the missing test and proves it fails            <- the failing test
root_cause      names the file and line                                <- a tab opens there
fix             edits that file                                        <- the file changes
test_runner     runs the WHOLE suite again                             <- the regression check
reviewer        approves, or sends it back for another attempt
```

The run ends with a real commit and a real pull request, opened against the branch the bug lives on.
