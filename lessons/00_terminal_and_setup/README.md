# Lesson 0: Terminal, Git & setup

> **Design lesson:** your tools are part of the job. A developer who is comfortable in the terminal is faster, and less afraid of error messages.

## Why the terminal?

Graphical apps are great for doing what their designers imagined. The terminal lets you **combine** small tools, **repeat** things exactly, and **automate** them. Every real data or LCA pipeline ends up being run from a terminal or by a script that does the same thing.

## 1. Open a terminal

- **macOS:** `Cmd + Space` → type *Terminal*.
- **Windows:** Start → *PowerShell* (or install *Windows Terminal*).
- **Linux:** you probably know already: `Ctrl + Alt + T`.
- **VS Code:** *View → Terminal* opens one inside your editor, already in your project folder.

## 2. The ten commands you'll use 90% of the time

| What | macOS / Linux | Windows PowerShell |
|---|---|---|
| Where am I? | `pwd` | `pwd` |
| What's here? | `ls` (`ls -la` for hidden files too) | `ls` / `dir` |
| Go into a folder | `cd lessons` | `cd lessons` |
| Go up one level | `cd ..` | `cd ..` |
| Go to your home folder | `cd ~` | `cd ~` |
| Show a file | `cat data/emission_factors.csv` | `cat data\emission_factors.csv` |
| First lines of a file | `head -5 data/emission_factors.csv` | `Get-Content data\emission_factors.csv -Head 5` |
| Search inside files | `grep steel data/*.csv` | `Select-String steel data\*.csv` |
| Clear the screen | `clear` (or `Ctrl + L`) | `cls` |
| Stop a running program | `Ctrl + C` | `Ctrl + C` |

**Tab completion:** type the first letters of a file or folder and press `Tab`. It saves typing and prevents typos. Press `↑` to get your previous commands back.

### Try it

From the repository root:

```bash
ls data
head -5 data/emission_factors.csv
grep plastic data/emission_factors.csv
grep -c "" data/emission_factors.csv     # count lines (macOS/Linux)
```

Questions:

1. How many materials are in `emission_factors.csv`? (Careful: the header is a line too.)
2. Which material has the biggest factor? Try `sort -t, -k3 -n -r data/emission_factors.csv | head -3`. Can you work out what `-t,`, `-k3`, `-n` and `-r` mean? Use `man sort` (press `q` to quit).

## 3. Exit codes: how programs say "it worked"

Every program returns a number when it ends: **0 means success**, anything else means failure.

```bash
python scripts/check_setup.py
echo $?            # macOS/Linux: prints the exit code of the last command
```

```powershell
python scripts/check_setup.py
echo $LASTEXITCODE  # Windows PowerShell
```

This matters because scripts and automation tools (like GitHub Actions) use exit codes to decide whether to continue. You'll make your own programs return proper exit codes in lessons 2 and 6.

## 4. stdout vs stderr, and redirection

Programs have two output channels: **stdout** for results and **stderr** for errors and logs. You can send them to different places:

```bash
python scripts/check_setup.py > result.txt    # stdout goes into a file instead of the screen
cat result.txt
rm result.txt                                 # tidy up (Windows: del result.txt)
```

You'll use this in lesson 6, when errors go to stderr so they never pollute your results.

## 5. Virtual environments

```bash
python3 -m venv .venv          # create (once per project)
source .venv/bin/activate      # activate (every new terminal) - Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
which python                   # macOS/Linux: should point INSIDE .venv
deactivate                     # leave the environment
```

**Why?** Different projects need different package versions. A virtual environment keeps each project's packages separate, and `requirements.txt` lets anyone rebuild the exact same environment. That's why `.venv/` is in `.gitignore`: you share the *recipe* (requirements.txt), not the *cake*.

## 6. Git in five minutes

Git is a time machine for your code. Think of each **commit** as a save point with a message.

```bash
git status                     # what changed?
git diff                       # show me exactly what changed
git add lessons/01_factor_lookup/lookup.py   # stage a file for the next save point
git commit -m "Implement load_factors"       # create the save point
git log --oneline              # list save points
git checkout -b my-work        # create & switch to your own branch
git branch                     # list branches (* = current)
```

Good commit messages say **what and why** in the imperative: *"Add negative-mass check to calculate_footprint"*, not *"stuff"* or *"fixed it"*.

**This course uses two branches:**

- `main`: starter code with TODOs (what you cloned).
- `solutions`: reference solutions. Compare with `git diff main origin/solutions -- lessons/01_factor_lookup`.

## 7. Check your setup

```bash
python scripts/check_setup.py
python scripts/run_all_tests.py    # everything shows TODO for now, and that's expected!
```

## ✅ Checklist

- [ ] I can open a terminal and move between folders with `cd`, `ls` and `pwd`.
- [ ] I have a `.venv` and my prompt shows `(.venv)` when it's active.
- [ ] `python scripts/check_setup.py` shows all `[OK]` and exits with code `0`.
- [ ] I created my own branch with `git checkout -b my-work`.

## 💡 Stretch

- Make a terminal **alias** (macOS/Linux): add `alias act="source .venv/bin/activate"` to `~/.zshrc` or `~/.bashrc`.
- Look at `scripts/check_setup.py`. How does it detect that a virtual environment is active?

➡️ Next: **[Lesson 1: Emission factor lookup](../01_factor_lookup/README.md)**
