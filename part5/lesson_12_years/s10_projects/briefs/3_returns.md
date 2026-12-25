# Project 3: the returns desk of an online shop

**The story.** A customer wants money back. Small sums can go at
once. For big sums a person must say yes.

**It must**
1. check the order and the rules in code, not in the prompt
2. pay back up to 50 dollars alone, and ask a person above that
3. never pay one order twice, also after a lost connection
4. write down who decided what, and when

**You learn:** money, approval, safe retries, an audit log.

**Finish line**
- a model that obeys the attacker gets 0 dollars in 12 attacks
- the same request 10 times: one payment
- the log answers "why did we pay this?" in one minute

**Show it:** the table of the 12 attacks, before and after.
**Trap:** a real payment service. Use a table that plays the bank.
