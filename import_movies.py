
import pandas as pd

from app import app
from database import db, Movie


def import_movies():
    movies = pd.read_csv("data/movies.csv")

    with app.app_context():
        added = 0

        for _, row in movies.iterrows():
            movie_id = int(row["movieId"])

            existing_movie = db.session.get(Movie, movie_id)

            if existing_movie:
                continue

            movie = Movie(
                id=movie_id,
                title=row["title"],
                genres=row["genres"],
                description="",
                poster=""
            )

            db.session.add(movie)
            added += 1

        db.session.commit()

        print(f"Загружено фильмов: {added}")
        print(f"Всего фильмов в базе: {Movie.query.count()}")


if __name__ == "__main__":
    import_movies()
