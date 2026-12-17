
import os
import re
import requests

from app import app
from database import db, Movie


def extract_year(title):
    match = re.search(r"\((\d{4})\)", title)

    if match:
        return int(match.group(1))

    return None


def clean_title(title):
    return re.sub(r"\s*\(\d{4}\)", "", title).strip()


def search_movie(title, year, api_key, language):
    params = {
        "api_key": api_key,
        "query": title,
        "language": language
    }

    if year:
        params["year"] = year

    response = requests.get(
        "https://api.themoviedb.org/3/search/movie",
        params=params,
        timeout=15
    )

    response.raise_for_status()
    results = response.json().get("results", [])

    if not results:
        return None

    if year:
        matching = [
            movie for movie in results
            if movie.get("release_date", "").startswith(str(year))
        ]

        if matching:
            results = matching

    for result in results:
        if result.get("poster_path"):
            return result

    return None


def download_posters():
    api_key = app.config.get("TMDB_API_KEY")

    if not api_key:
        print("Ошибка: TMDB API-ключ не найден")
        return

    os.makedirs("static/posters", exist_ok=True)

    downloaded = 0
    skipped = 0
    not_found = 0

    with app.app_context():
        movies = Movie.query.order_by(Movie.id).limit(100).all()

        for movie in movies:
            if movie.poster and os.path.exists(
                os.path.join("static", movie.poster)
            ):
                skipped += 1
                continue

            title = clean_title(movie.title)
            year = extract_year(movie.title)

            try:
                result = search_movie(
                    title, year, api_key, "en-US"
                )

                if not result:
                    result = search_movie(
                        title, year, api_key, "ru-RU"
                    )

                if not result:
                    print(f"Не найдено: {movie.title}")
                    not_found += 1
                    continue

                poster_path = result["poster_path"]

                image_url = (
                    "https://image.tmdb.org/t/p/w500"
                    + poster_path
                )

                image = requests.get(image_url, timeout=15)
                image.raise_for_status()

                filename = f"{movie.id}.jpg"
                filepath = os.path.join(
                    "static", "posters", filename
                )

                with open(filepath, "wb") as file:
                    file.write(image.content)

                movie.poster = f"posters/{filename}"
                downloaded += 1

                print(f"Загружен постер: {movie.title}")

            except requests.RequestException as error:
                print(f"Ошибка для {movie.title}: {error}")

        db.session.commit()

    print("\nЗагрузка завершена!")
    print(f"Новых постеров: {downloaded}")
    print(f"Уже имелись: {skipped}")
    print(f"Не найдены: {not_found}")


if __name__ == "__main__":
    download_posters()
