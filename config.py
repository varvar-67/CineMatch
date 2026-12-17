
import os
from dotenv import load_dotenv

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

load_dotenv(os.path.join(BASE_DIR, ".env"))


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "local-cinematch-key")

    SQLALCHEMY_DATABASE_URI = "sqlite:///" + os.path.join(
        BASE_DIR, "data", "cinematch.db"
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    TMDB_API_KEY = os.getenv("TMDB_API_KEY")
