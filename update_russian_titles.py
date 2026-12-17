
import csv

from app import app
from database import db, Movie


POSTERS = {
    1: "toy_story.jpg",
    2: "jumanji.jpg",
    3: "grumpy_old_men.jpg",
    6: "heat.jpg",
    32: "twelve_monkeys.jpg",
    50: "usual_suspects.jpg",
    110: "braveheart.jpg",
    150: "apollo_13.jpg",
    260: "star_wars.jpg",
    296: "pulp_fiction.jpg",
    318: "shawshank.jpg",
    356: "forrest_gump.jpg",
    480: "jurassic_park.jpg",
    589: "terminator_2.jpg",
    593: "silence_of_the_lambs.jpg",
    2571: "matrix.jpg",
    2959: "fight_club.jpg",
    3578: "gladiator.jpg",
    4226: "memento.jpg",
    4993: "lord_of_the_rings.jpg"
}

def update_titles():
    with open("data/russian_titles.csv", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        updated = 0

        with app.app_context():
            for row in reader:
                movie_id = int(row["movieId"])
                russian_title = row["russian_title"]

                movie = db.session.get(Movie, movie_id)

                if movie:
                    movie.title = russian_title

                    if movie_id in POSTERS:
                        movie.poster = "posters/" + POSTERS[movie_id]

                    updated += 1

            db.session.commit()
            print(f"Обновлено русских названий: {updated}")


if __name__ == "__main__":
    update_titles()
