# Project 4: the night watch for a small team

**The story.** At night 2,000 log lines arrive. In the morning
somebody wants ten lines: what broke, since when, what now?

**It must**
1. read the logs in small pieces, as jobs in a queue
2. put the same error into one group, and count it
3. write a report with links to the lines that prove it
4. stop at a cost limit, and say so in the report

**You learn:** jobs, limits, cost, an agent without a chat.

**Finish line**
- the worker is killed 5 times: every line is read exactly once
- 6 hidden errors in 2,000 lines: at least 5 are in the report
- the price of one night is in the report, and under your limit

**Show it:** kill the worker while you speak. The report is right.
**Trap:** secrets and names in the logs. Cut them out first.
