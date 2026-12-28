"""The ready made file search of ADK. Fast to build, but it does not know what your dates mean."""

import asyncio
import time

from google.adk.tools.retrieval.files_retrieval import FilesRetrieval
from llama_index.embeddings.google_genai import GoogleGenAIEmbedding

from scripts import helper  # noqa: F401  (switches off the log)

start = time.time()
handbook = FilesRetrieval(
    name="search_handbook",
    description="Searches the handbook of the staff.",
    input_dir="handbook",
    embedding_model=GoogleGenAIEmbedding(model_name="gemini-embedding-2", embed_batch_size=1),
)
print(f"built in {time.time() - start:.0f} seconds\n")


async def main():
    for question in ("I am ill. From which day do I need a paper?", "When is payday?",
                     "What does a shop manager earn?"):
        text = await handbook.run_async(args={"query": question}, tool_context=None)
        print(question)
        print("  found:", text.split("title: ")[1].split("\n")[0], "|", len(text), "letters")


asyncio.run(main())
