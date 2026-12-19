"""The OWASP Top 10 for Agentic Applications (2026), and
where each risk shows up in the back-office agent.

    python agentic_map.py
"""
ASI = [
    ("ASI01", "Agent Goal Hijack",
     "a web page turns 'summarise' into 'email the list'"),
    ("ASI02", "Tool Misuse and Exploitation",
     "refund used for amounts no one approved"),
    ("ASI03", "Identity and Privilege Abuse",
     "every staff member has every power"),
    ("ASI04", "Agentic Supply Chain",
     "tools and MCP servers we did not write"),
    ("ASI05", "Unexpected Code Execution",
     "arrives with run_report (module 8)"),
    ("ASI06", "Memory and Context Poisoning",
     "a saved note steers a later session"),
    ("ASI07", "Insecure Inter-Agent Communication",
     "arrives with agent teams and A2A"),
    ("ASI08", "Cascading Failures",
     "one bad note, many wrong refunds"),
    ("ASI09", "Human-Agent Trust Exploitation",
     "staff approve what the agent suggests"),
    ("ASI10", "Rogue Agents",
     "an agent acting outside its job"),
]

if __name__ == "__main__":
    for code, name, here in ASI:
        print(f"{code}  {name:<36}{here}")
