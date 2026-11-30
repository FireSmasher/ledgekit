# Ledge guards

These scripts are the hard gates of Ledge. Claude Code runs each one before a tool call (a PreToolUse
hook). A guard either stays silent, and the call goes ahead, or refuses it and says why. They are plain
Python 3 (standard library only) and they work with no model, no key and no network.
`test_redteam.py` throws invented dangerous calls at them; every one must be blocked.

| Guard | What it refuses | If the guard itself breaks |
|---|---|---|
| `stop_guard.py` | Everything except reading, while a file named `STOP` sits in LEDGE_HOME. | Still looks for `STOP` |
| `gmail_guard.py` | Sending mail to anyone but `owner.own_email`. Drafts are fine. Shell mail tools too. | Refuses the send |
| `ledge_submit_guard.py` | A browser Submit, unless `submit_allowed()` is true and the session is in LEDGE_HOME. Logs every allowed Submit to `04_RECORD/submit_log.jsonl`. | Refuses the Submit |
| `floor_guard.py` | Force push, history rewrite, publishing, code piped in or fetched from the internet, reading a Keychain secret, sending secret files or the environment out, moving or removing `STOP`, a real key written into a file, and posting or commenting on a website. These guards apply in every Claude Code session on this Mac, not only in Ledge. | Refuses the shell command |
| `config_guard.py` | Agent changes to `submit_mode` and `supervised_ramp` in `00_ME/ledge.config.json`, also through a pattern (`00_ME/*.json`), a hard link or a `cd`. Any agent write to the files the guards rest on: `ledgecfg.py`, this folder, and Claude Code `settings*.json` files. | Refuses if the call names a protected file |
| `write_boundary_guard.py` | In a Ledge session, any write outside LEDGE_HOME, including after a `cd`, through `tar -C`, `unzip -d`, `git clone` or a script with an outside path. | Refuses a file tool write |
| `delete_guard.py` | `rm`, `rmdir`, `unlink`, `find -delete`, `git clean`, emptying files, script deletes (Python, Node, Perl, Ruby), delete and trash tools. | Refuses the shell call |
| `browser_credentials_guard.py` | Typing a password (or any value shaped like one into a field that is not named), filling a saved login or a one-time code, account creation and "continue with" buttons, CAPTCHAs, card or bank details, sending messages on a website. Works for Claude in Chrome, Playwright and Puppeteer. | Refuses if the call names one of those |
| `emdash_guard.py` | The long dash in any file Ledge writes, written as the character, an escape or an HTML entity, while `style.no_em_dashes` is true. | Stays silent |

The submit guard counts a click on submit, apply, send (in many languages), confirm or finish on a form,
and the Enter key outside a search box, as a Submit. The send guard covers any MCP tool named send,
reply or forward (Gmail, Outlook and others) and shell mail, including mail APIs called with curl.

`_common.py` holds what they share. Every guard finds `ledgecfg.py` in `../Ledge/07_OPS` (next to this
folder) or in `$LEDGE_HOME/07_OPS`. The config guard refuses agent writes to both copies, so an agent
cannot change what the guards read.

Folder and file names are compared the way the Mac disk compares them (`fold()` in `_common.py`):
capitals, accent marks written either way, and the sharp s all count as the same name.

## Turning them on

`settings.snippet.json` holds the hook entries. The installer copies them into your user-level
`~/.claude/settings.json`, so they run in every Claude Code project on this Mac, not only in Ledge
(the submit, write boundary and parts of the floor guard look at whether the session is a Ledge one;
the others do not). The Submit gate reads how the agent describes a click: it stops a click labelled
as a Submit and any unlabelled click, not one described in harmless words, so the owner still checks
each form. The installer fills in these placeholders:

- `{{GUARDS_DIR}}`: the full path of this folder after install.
- `{{LEDGE_HOME}}`: the full path of your Ledge folder.

To do it by hand, replace both placeholders with your own paths and paste the `hooks` block into that file.
The send and submit hooks end in `|| exit 2`, so if Python itself fails the call is refused, not let through.

## Testing them

```
python3 -B guards/test_guards.py
```

Every case list in the tests is built from the guards' own word lists, with placeholder names
(Jane Doe, example.com), so a word you add to a guard is tested at once. Each test makes its own new
LEDGE_HOME from a copy of the kit's Ledge folder in the system temp folder (set `GUARD_TEST_ROOT` to
choose another place). Nothing else on the computer is touched.

## Things they do not try to catch

A guard reads the call, not your intent. A command can hide what it does (a script file you wrote earlier,
a variable, an alias). So Ledge's own prompts never write such scripts, and the delete, write and
floor guards read inline scripts too. The guards are strict on purpose: a few harmless
commands are refused too (for example `sed -n` on the config, or a commit message that contains the word
`rm`). Use the Read tool or `cat` and `grep` instead.
