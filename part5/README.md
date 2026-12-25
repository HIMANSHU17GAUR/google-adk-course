# Part 5: Production and Google Cloud

Code for **Part 5** of the free video course **"Google ADK: from zero to production AI agents"** on the YouTube channel **[Cloud Tech](https://www.youtube.com/@cloudtech2708)**.

Part 5 is a new edition from December 2026: twelve long lessons, each more than one hour. One agent runs through all of them: **StayDesk**, an assistant for a small, made-up hotel group. It starts on a laptop, with everything that is wrong with a laptop demo, and lesson by lesson it becomes something real guests could use.

- Built with **ADK 2.17.1** and **Gemini 3.5 Flash**.
- With a Gemini API key, Google now answers `gemini-3.5-flash` with `gemini-3.6-flash` ([source](https://ai.google.dev/gemini-api/docs/deprecations)). On Google Cloud, `gemini-3.5-flash` stays until at least 19 May 2027 ([source](https://docs.cloud.google.com/gemini/platform/models/model-versions)). Both work with this code.
- The hotels, guests and bookings are invented.
- Some measurements use a stand-in model, a small program that only pretends to be a model. The videos and the lesson pages say where.
- Answers and times change from run to run, so your numbers will differ from the videos.
- Watch Part 5: [Google ADK · Part 5: Production and Google Cloud](https://www.youtube.com/playlist?list=PLYgDk5vXCPwc). All twelve lessons are online.

## Lessons

| Lesson | Folder | What you learn |
|---|---|---|
| [1. Start here: from your laptop to real users](https://youtu.be/g36_r23kEOs) | [`lesson_01_start`](lesson_01_start) | What "production" really means: we break a working agent three times, build a readiness list of twelve questions, and take the first safe steps in Google Cloud. |
| [2. Build StayDesk: design, data, tools and the team](https://youtu.be/FDaeZ9Eap4M) | [`lesson_02_build`](lesson_02_build) | We design and build StayDesk properly: requirements first, then the data, safe tools that never sell a room twice, and a small team of agents. |
| [3. Build StayDesk: documents, people, a chat page and tests](https://youtu.be/1tznbDb7kiQ) | [`lesson_03_people_and_page`](lesson_03_people_and_page) | StayDesk learns to read the hotel's own documents, to hand a chat to a person, and to talk on a real web page. Then a gate of tests decides if it may go to the guests. |
| [4. Deploy to Cloud Run: containers and the key settings](https://youtu.be/ju83LCNUDhY) | [`lesson_04_cloud_run`](lesson_04_cloud_run) | Which home fits your agent, what a container really is, and how StayDesk goes to Cloud Run: every important setting of the form, the mistakes, and the repairs. |
| [5. Agent Runtime, GKE, secrets and your own page](https://youtu.be/J0unGUhZ5ws) | [`lesson_05_runtime_gke_secrets`](lesson_05_runtime_gke_secrets) | Two more homes for StayDesk, Agent Runtime and GKE. Then settings and secrets, your own web page in front of the agent, and eight real situations where you decide. |
| [6. State and data: nothing gets lost](https://youtu.be/8NetWDidbiQ) | [`lesson_06_state_and_data`](lesson_06_state_and_data) | A server can stop at any moment. We find out what gets lost, move the chats into a database, choose the right store for each kind of data, and prove that a backup really works. |
| [7. Speed: make one answer fast](https://youtu.be/goiEErX49tI) | [`lesson_07_speed`](lesson_07_speed) | Where do the seconds go? We measure one answer of an agent piece by piece, make the model side and our own side faster, and keep it fast with a test. |
| [8. Scale: many guests at once](https://youtu.be/8eZI_y0YlEg) | [`lesson_08_scale`](lesson_08_scale) | Many guests at once: we load the agent until it breaks, learn how to handle limits and errors, move long work out of the chat, and protect the database. |
| [9. Cost: what does one chat cost?](https://youtu.be/cSLBN1vKkQE) | [`lesson_09_cost`](lesson_09_cost) | What does one chat cost? We count tokens for each chat, find the expensive ones, spend less without getting worse, and set limits that hold. |
| [10. Logs, metrics, traces and alerts](https://youtu.be/0QcJ3migKZ8) | [`lesson_10_seeing`](lesson_10_seeing) | At two in the morning something goes wrong. We give the agent good logs, numbers and traces, build a dashboard and alerts, and walk through a real incident. |
| [11. Safe releases: change it without fear](https://youtu.be/8PrvpInJPcI) | [`lesson_11_safe_releases`](lesson_11_safe_releases) | How do you change an agent that real guests use every day? Names for every version, a pipeline with a gate, small steps, a quick way back, and changes to prompts, models and databases without fear. |
| [12. Run it for years: reliability, projects, interviews](https://youtu.be/Fa_z9g-2aEk) | [`lesson_12_years`](lesson_12_years) | The last lesson: failures, disaster plans, security reviews, daily work, complete project designs, and the questions you will hear in an interview. |

## Set up

You need Python 3.11 or newer (the videos use 3.12). Lesson 9 needs Python 3.12 or newer. From the repository root:

```bash
pip install -r part5/requirements.txt
```

This list is enough for all lessons, except two: lesson 5 (the deployment to Agent Runtime) and lesson 10 (its exporters) have more packages in their own `requirements.txt`. If you like it small, make one environment per lesson, and install only the file in the lesson folder.

Load your `.env` into the terminal as the main README shows under [Run a plain Python script](../README.md#run-a-plain-python-script). Then open the folder of a lesson: its README lists every command in the order of the video, and says what needs Gemini and what needs Google Cloud.

## Before you use Google Cloud

- Cloud steps can cost a little money. Each lesson page says which steps, and how to delete everything at the end.
- Set a budget with alerts first (lesson 1). A budget sends messages. It does not stop the costs.
- Never put a key, a password or your project number into a file that goes to GitHub.
