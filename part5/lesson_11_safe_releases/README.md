# Part 5, video 11: Change it without fear

In this video we give each version of StayDesk a name, let a machine check every change, show a new version to a few guests first, and change a database, a tool and a model while guests use them.

Watch the video: https://youtu.be/8PrvpInJPcI

StayDesk is the assistant of two small hotels. The hotels, the guests and the bookings are invented.

## The folders

| Folder | What it shows | Needs |
|---|---|---|
| [`s1_record`](s1_record) | What is new in this version? A record, a changelog, and a search for one bad change | Nothing |
| [`s2_prompt`](s2_prompt) | One more sentence in the prompt, and what is different then | Nothing |
| [`s3_lock`](s3_lock) | The same list of packages on three days, a lock file, and hashes | Nothing. Two scripts need the internet |
| [`s4_pipeline`](s4_pipeline) | Lint, tests, gate and a name: one good and one careless change | Nothing. The two pipeline files need Google Cloud |
| [`quiet_red`](quiet_red) | A red gate that looks green | Nothing |
| [`keyless`](keyless) | A door with signed notes, and without a key | Nothing |
| [`written_down`](written_down) | Terraform compares a page with the cloud. The cloud is a stand-in | Terraform, and the internet |
| [`s5_split`](s5_split) | All guests at once, or a canary | Nothing. `cloud_run.sh` and `clouddeploy.yaml` need Google Cloud |
| [`s6_shadow`](s6_shadow) | A copy answers, too, and nobody sees it | Nothing |
| [`s7_flag`](s7_flag) | A switch for a new tool, while the server runs | Nothing |
| [`s8_rollback`](s8_rollback) | How long is the way back? | Nothing |
| [`s9_database`](s9_database) | A new name for a column, while guests write | PostgreSQL |
| [`s10_old_chats`](s10_old_chats) | A chat waits for a yes, and the code changes | Nothing |
| [`s14_new_map`](s14_new_map) | A new embedding model, and an old library | Nothing |
| [`s15_note`](s15_note) | A release note for the front desk | Nothing |

- "Nothing" means: no account, no key and no cost. You only need Python, Git and the libraries.
- "PostgreSQL" and "Terraform" are free programs. You install them on your laptop. Here, they need no account and no key.
- "Google Cloud" means: you need a project, and it can cost a little. We did not run these files. You can leave them out.
- There are no folders `s11` to `s13`. Nothing is missing.

This lesson does not need Gemini.

Keep all folders together. StayDesk itself is in `s1_record/staydesk`, and five other folders use it from there.

## Set up

### Python and Git

You need Python 3.11 or newer, and Git 2.32 or newer. The video uses Python 3.12. Open a terminal in this folder (`lesson_11_safe_releases`). You do not need your `.env` file here.

```bash
git --version
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

This also installs `uv` and `ruff`. `uv` installs Python packages. `ruff` looks for mistakes in code. The files with the name `requirements.lock` are examples for the video. Do not install from them.

**You have Windows?** Use WSL. This is a Linux terminal inside Windows. Then follow the Linux commands. On Linux, you also need some small programs: `sudo apt install python3-venv git curl openssl`.

### PostgreSQL, only for `s9_database`

The video uses version 17. Did you install it for lesson 6, 7, 8 or 10? Then you only need the line with `export`.

Mac, with [Homebrew](https://brew.sh):

```bash
brew install postgresql@17
export PATH="$(brew --prefix)/opt/postgresql@17/bin:$PATH"
```

Linux (Ubuntu or Debian):

```bash
sudo apt update
sudo apt install postgresql
export PATH="$(ls -d /usr/lib/postgresql/*/bin | tail -1):$PATH"
```

The line with `export` tells your terminal where the programs are. Now look if it works:

```bash
pg_ctl --version
```

### Terraform, only for `written_down`

Install it from [the page of HashiCorp](https://developer.hashicorp.com/terraform/install). The video uses version 1.5.7. Then `terraform version` shows a number.

### Each new terminal

Activate Python again. For `s9_database`, type the line with `export` again. On a Mac, also type this once. Then the terminal ignores the words after `#`, and you can paste the commands below:

```bash
setopt interactive_comments
```

Did you type `export GOOGLE_GENAI_USE_ENTERPRISE=TRUE` or `export GOOGLE_GENAI_USE_VERTEXAI=TRUE` for another lesson? Then open a new terminal without it. All scripts here run without Google variables.

## The commands, in the order of the video

Each block starts in the folder `lesson_11_safe_releases`. Your times will be different from the video. Compare only the sizes.

### 1. What can change?

**What did we change yesterday?** The script makes a small Git project with two versions, in the folder `project`.

```bash
cd s1_record
bash history.sh              # two versions, three changed files
python one_word.py           # four small edits. Which ones reach the model?
cd ..
```

**Names that never move.** `s1_record/name_the_box.sh` is only to read here. It calls `build.sh` from [lesson 4](../lesson_04_cloud_run), and this one needs Google Cloud. See "Use it in Google Cloud" below.

**The version record.** The script is `record.py`. `history.sh` has already used it for both versions.

```bash
cd s1_record/project
git checkout -q main; python compare.py v1 v2
git diff -U0 v1 v2 -- requirements.lock | grep "^[-+][a-z]"
cd ..
python forgotten.py changes/first_note.md    # two parts are missing
python forgotten.py CHANGELOG.md             # not in the video: all is there
cd ..
```

**The same box tomorrow.** The first two scripts ask the public Python shop (PyPI) for its lists. They install nothing.

```bash
cd s3_lock
python three_days.py         # internet. The same four names, on three days
bash lock.sh                 # internet. Writes the lock file again
python same_name.py          # the same name, another inside
python twice.py              # packed twice, and not the same
cd ..
```

**Did the answers change?**

```bash
cd s2_prompt
python one_sentence.py       # one more sentence, five other answers
python which_one.py          # one change at a time
cd ..

cd s1_record
bash find_it.sh              # 40 commits, and Git finds the bad one. 10 seconds
cd ..
```

### 2. The pipeline

**One file, four steps.** The steps are in `steps.sh`.

```bash
cd s4_pipeline
bash try_it.sh good          # StayDesk as it is
bash try_it.sh careless      # one helpful little change
cd ..

cd quiet_red
bash quiet_red.sh            # the gate is red. Who notices it?
cd ..
```

**A door without a key.** The signatures are real. But the door is a toy. It is not Google and not GitHub.

```bash
cd keyless
python door.py               # six notes at the door
cd ..
```

**The two pipeline files.** `cloudbuild.yaml` is for Cloud Build, and `.github/workflows/staydesk.yml` is for GitHub. The script only reads them:

```bash
cd s4_pipeline
python check_yaml.py
cd ..
```

**The cloud, written on one page.** Terraform is real here. The cloud is a small program on your laptop, `small_cloud.py`.

> **Never take `small_cloud.tf` away from `main.tf`.** This file sends Terraform to the small program. Without it, Terraform talks to the real Google Cloud. `try_it.sh` stops if the file is missing. But if you type `terraform` yourself, nobody stops you.

```bash
cd written_down
bash try_it.sh               # loads the Google provider from the internet
cd ..
```

The provider is a big file, and each run loads it again. So this can take some minutes. The video shows the output in four parts.

### 3. A few guests first

**All at once, or a canary.** Each line starts three small servers, and sends 1,000 guests. This takes one to two minutes.

```bash
cd s5_split
(source start.sh 2; python release.py all)       # all guests get version 2
(source start.sh 2; python release.py canary)    # the same mistake, a canary
(source start.sh 3; python release.py canary)    # version 3 is repaired
cd ..
```

The video shows these lines without the brackets `( )`. With them, the servers stop at the end. Without them, they run until you close the terminal.

The hidden mistake is in `release_2.py`, the rule is in `release.py`, and the small door is in `splitter.py`.

**How long must we wait?** These scripts only calculate.

```bash
cd s5_split
python how_many.py           # how many bookings do we need?
python many_times.py         # 10,000 canaries, with the same rule
python sticky.py             # does a guest stay with one version?
cd ..
```

**The split in Google Cloud.** `s5_split/cloud_run.sh` and `s5_split/clouddeploy.yaml` are only to read. We did not run them.

**A shadow and a switch.**

```bash
cd s6_shadow
bash run.sh careless         # the copy books rooms, too
bash run.sh walls            # with two walls around the copy
cd ..

cd s7_flag
python try_it.py             # on and off, and the server keeps running
cd ..
```

**Is it better? And the way back.**

```bash
cd s5_split
python which_is_better.py    # how many guests does an A/B test need?
cd ..

cd s8_rollback
bash run.sh                  # the way back, measured. About half a minute
cd ..
```

### 4. The hard changes

**Two versions, one database.** First start our own small server:

```bash
cd s9_database
bash pg.sh start
```

You see `accepting connections`. The first time, it makes a new, empty server in the folder `s9_database/pgdata`. Only your laptop can reach it, on port 55111. It has no password. Never do this on a real server.

You are still in `s9_database`:

```bash
python change.py one         # one command, and one release
python change.py other       # first the code, then the column
python change.py three       # expand, move, contract
python change.py hurry       # the same steps, in another order
python lock_trap.py          # a harmless new column? About 20 seconds
cd ..
```

**Open chats and new code.**

```bash
cd s10_old_chats
python old_chats.py          # 11 new versions. One of them needs 15 seconds
python waiting.py            # who still waits for a yes?
cd ..

cd s14_new_map
python new_map.py            # a new map, and the old library
cd ..
```

In the video, the output of `old_chats.py` is in two parts: first the problems, then the repairs.

**The model has an end date.** The comparison of the models is an older run with the real Gemini. The script `compare_models.py` is in [part 3, `l17_compare`](../../part3/l17_compare). It needs Gemini, and it can cost a little.

**Tell people.** The example is [`s15_note/note_for_meera.md`](s15_note/note_for_meera.md).

## The tests

There are 85 small tests. They need no key. Many folders have files with the same name, so each folder is tested alone. These 77 tests need no PostgreSQL. They take less than one minute:

```bash
for folder in s1_record s2_prompt s3_lock s5_split s6_shadow s7_flag \
              s10_old_chats keyless; do
  (cd $folder && python -m pytest -q)
done
(cd s4_pipeline && bash steps.sh tests)
```

The other 8 need our PostgreSQL server. It must run:

```bash
(cd s9_database && python -m pytest -q)
```

## Try it yourself

1. **Break the bridge.** Open `s9_database/hotel.py`. In the search of code 2, take ` OR email = %s` out. Run the tests in this folder. The server must run. Which test is red, and why only this one? Then take your change back.

   <details>
   <summary>The answer</summary>

   `test_neighbours_understand_each_other[1-2]` is red. Code 1 writes only `email`. Now code 2 looks only into `contact`, so it does not find these guests. The other tests do not need this half of the search.

   </details>

2. **Your own new version.** Open `s10_old_chats/cases.py`. Add one more case to `CASES`. Run `python old_chats.py`. What does Asha see after her yes?

   <details>
   <summary>Two examples</summary>

   ```python
       "the last step has a new name": (
           OLD,
           v.desk(v.flow(book=nights.book_both)),
       ),
       "a new name and a new form": (
           OLD,
           v.desk(v.flow("reserve", steps=contact)),
       ),
   ```

   The first one books at the first yes. The last step has not started yet in the old chat, so its name does not matter. The second one asks again, because the tool has a new name.

   Now run `python -m pytest -q` here, too. It also plays your version with a new chat. If this test is red, your version has a problem of its own.

   </details>

3. **When does your model end?** Look at the page of Google: [model versions](https://docs.cloud.google.com/gemini/platform/models/model-versions). With a key from AI Studio, look at [deprecations](https://aistudio.google.com/docs/deprecations).
4. **A note for one real change.** Take `s15_note/note_for_meera.md` as an example. Give your note to a friend who does not write code.

## Use it in Google Cloud

We did not run this part. The files follow the documentation of December 2026. It can cost a little.

**Before you use `cloudbuild.yaml` or `staydesk.yml`:**

- Take only one of the two.
- Write your own project in the place of `my-project`. In `cloudbuild.yaml`, also write the service account of your pipeline.
- `s4_pipeline` has no web page and no `Dockerfile`. The StayDesk for the cloud is in [lesson 4](../lesson_04_cloud_run), in the folder `l017_cloudrun`. Bring the two together first.
- The gate here asks a stand-in model. A real gate asks the real Gemini, as in [lesson 3](../lesson_03_people_and_page).
- GitHub reads workflows only from the folder `.github/workflows` at the top of a repository. So the file in this lesson never starts by itself.
- For GitHub, make the two variables `PROVIDER` and `DEPLOYER` in the settings of your repository. How to make the provider: [Workload Identity Federation](https://docs.cloud.google.com/iam/docs/workload-identity-federation-with-deployment-pipelines). Never forget the condition for your own repository.
- The names of the tools, such as `@v3`, can move. GitHub explains safer ways: [secure use](https://docs.github.com/en/actions/reference/security/secure-use).

**The name on the box.** Copy `s1_record/name_the_box.sh` next to the `build.sh` of lesson 4. Save all files in Git. Then type `bash name_the_box.sh`. It starts a build in Google Cloud.

**The canary by hand.** The commands are in `s5_split/cloud_run.sh`. The file does not run as a whole. Copy one line at a time, and look at your numbers in between.

- First log in, and choose your project and your region, as in [lesson 4](../lesson_04_cloud_run). Your service must already run there.
- On a Mac, type `bash` first. In the normal terminal of a Mac, the short form `$S` does not work.
- `$BOX` is the address of your new box. Write it once, with your own project and your own version:

  ```bash
  BOX=us-central1-docker.pkg.dev/your-project-id/staydesk/app:your-version
  ```

- `staydesk-00041-kot` is an example. Write the name of your own old revision.

## Clean up

On your laptop, nothing costs money. Stop the server, and delete what the scripts made. Run this in the folder `lesson_11_safe_releases`:

```bash
bash s9_database/pg.sh stop
rm -rf s9_database/pgdata written_down/work s4_pipeline/project
rm -rf s1_record/project s1_record/many s1_record/records
find . -path ./.venv -prune -o -type f -name '*.db*' -exec rm {} +
find . -path ./.venv -prune -o \( -name .pytest_cache -o -name __pycache__ \) -prune -exec rm -rf {} +
```

Git ignores all these files. You have no PostgreSQL? Then the first line shows an error. This does not matter.

Did you try the part with Google Cloud? The boxes cost a little each month. Delete what you do not need any more. You cannot undo this. Write your own names in the place of `your-...`:

```bash
gcloud run services delete staydesk --region=us-central1
gcloud artifacts repositories delete staydesk --location=us-central1
gcloud builds triggers list --region=us-central1
gcloud builds triggers delete your-trigger --region=us-central1
gcloud iam service-accounts delete releaser@your-project-id.iam.gserviceaccount.com
```

- The first two lines also delete the StayDesk of lesson 4, with all its boxes.
- With the option `--immutable-tags`, you cannot delete one box with a tag. Switch the option off first, or delete the whole shelf.
- Did you make a door for GitHub? It costs nothing, but do not forget it. Delete it in the Console, under "Workload Identity Federation".

## About the stand-in model

No script here uses Gemini. A small piece of code plays the model. It is in `robot.py`, `listener.py` or `new_map.py`. It says what we wrote before. So it costs nothing.

- You learn how to see a change. You do not learn how Gemini answers after a change.
- In `s2_prompt`, the robot adds the beautiful courtyard to every answer, because we wrote it so. The real Gemini did it in lesson 3, but only when a guest asked for a price.
- In `s4_pipeline`, the green gate says that our code works. It says nothing about the answers of Gemini.
- In `s10_old_chats`, the errors and the lost yes come from the real ADK 2.17.1. What StayDesk writes after that comes from the robot.
- In `s14_new_map`, two invented models draw two invented maps. Two real models would give other results. But their maps do not fit together either.
- The robots have a wall: a wrong key, and an address where nobody listens. So a forgotten model cannot call Gemini. The wall works only without the two variables from "Each new terminal".

## What is made up

- The two versions in `history.sh`, and the 40 commits in `find_it.sh`.
- In `s5_split`, 8 of 100 guests have a letter like é or ü.
- 40 bookings a day in `how_many.py`. In `which_is_better.py`: 130 guests a day, and 30 of 100 book.
- The 20,000 old guests in `s9_database`. Two small helpers play our servers.
- The release note, and its date.

## Good to know

- You see the same commit numbers as in the video: `c25f611` and `6712439` in `s1_record`, `a818cf6` and `cb2c0c9` in `s4_pipeline`. Git calculates them from the files. If you change a file there, or put a new one into `s4_pipeline`, you get another number. The hidden file `.DS_Store` of a Mac counts, too. This is why `quiet_red` has its own folder.
- Is your mark under `tool forms` `915c37d6`, and not `b48ee678`? Then one of the two variables from "Each new terminal" is on. With it, ADK also sends the form of each answer.
- `python record.py v3` in `s1_record` makes a record of the files as they are now. `+ unsaved` means: something is not saved in Git.
- In `twice.py`, the two marks of the clock are new in each run.
- In the canary, your first numbers can be a little different, for example 833 or 818 guests. The 80, 2 and 0 errors stay the same.
- In `s6_shadow`, the robot chooses its words with a dice. So "other words" is different in each run.
- `splitter.py` and `shadow_door.py` are small examples. They are not Cloud Run.
- The scripts use the ports 8110 to 8112, 8120 to 8122, 8130, 8140 and 55111, only on your own laptop.
- We ran the scripts on a Mac with PostgreSQL 17.12, Terraform 1.5.7 and uv 0.10.0. The Linux commands are not tested.

## If something does not work

- **`connection refused`, port 55111.** The server does not run. Type `bash pg.sh start` in the folder `s9_database`.
- **`initdb: command not found`.** Type the line with `export PATH` again. Each new terminal needs it.
- **`No module named 'google.adk'`, or `uv: command not found`.** Python is not activated. Type `source .venv/bin/activate` in the folder `lesson_11_safe_releases`.
- **`No module named 'staydesk'`.** The folder `s1_record` is missing. Keep all folders of this lesson together.
- **`address already in use`.** Old servers still run. Did you type `source start.sh` without the brackets? Close this terminal, and open a new one.
- **Nothing happens after `start.sh` or `run.sh`.** The script waits for its servers. Read the lines above. If you see an error of Python, press Ctrl+C.
- **`terraform: command not found`.** Terraform is not installed. You only need it for `written_down`.
- **`Failed to query available provider packages`.** Terraform cannot reach the internet.
- **`three_days.py` ends with `CalledProcessError`.** `uv` cannot reach the internet.
