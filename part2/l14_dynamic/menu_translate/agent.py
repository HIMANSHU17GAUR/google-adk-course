"""The flow as Python code: if, while and gather."""
import asyncio

from google.adk import Agent, Context, Event, Workflow
from google.adk.workflow import node

LANGS = ["Hindi", "Tamil", "French"]
MAX_CHARS = 60

translate = Agent(
    name="translate",
    model="gemini-3.1-flash-lite",
    instruction="Translate the menu text as asked. Reply "
                "with the translation only.",
)

shorten = Agent(
    name="shorten",
    model="gemini-3.1-flash-lite",
    instruction="Shorten this menu text to under 60 "
                "characters, same language. Text only.",
)


@node(rerun_on_resume=True)
async def one_language(ctx: Context, node_input: dict):
    lang, dish = node_input["lang"], node_input["dish"]
    ask = f"Into {lang}: {dish}"
    text = await ctx.run_node(translate, ask)
    tries = 0
    while len(text) > MAX_CHARS and tries < 2:   # a loop
        text = await ctx.run_node(shorten, text)
        tries += 1
    return {"lang": lang, "text": text, "tries": tries}


@node(rerun_on_resume=True)
async def translate_menu(ctx: Context, node_input: str):
    if len(node_input) > 200:                     # a branch
        return Event(message="Please send a shorter text.")
    jobs = [ctx.run_node(one_language,
                         {"lang": lang, "dish": node_input},
                         use_sub_branch=True)
            for lang in LANGS]
    results = await asyncio.gather(*jobs)         # parallel
    lines = [f"{r['lang']} ({r['tries']} shortened): "
             f"{r['text']}" for r in results]
    return Event(message="\n".join(lines))


root_agent = Workflow(
    name="menu_translate",
    edges=[("START", translate_menu)],
)
