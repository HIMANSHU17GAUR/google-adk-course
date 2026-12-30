"""Reads the file .env, so that all scripts find your key or your project."""

import logging

from dotenv import load_dotenv

load_dotenv()
logging.getLogger("google_adk").setLevel(logging.ERROR)      # only for a clean picture in this lesson
