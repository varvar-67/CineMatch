
from database import Movie, Rating


def get_recommendations(user_id, limit=10):
    # Получаем все оценки пользователя
    user_ratings = Rating.query.filter_by(
        user_id=user_id
    ).all()

    # Если оценок пока нет — показываем последние фильмы
    if not user_ratings:
        return Movie.query.order_by(
            Movie.id.desc()
        ).limit(limit).all()

    # Рассчитываем предпочтения по каждому жанру
    genre_scores = {}

    for rating in user_ratings:
        movie = Movie.query.get(rating.movie_id)

        if not movie or not movie.genres:
            continue

        # Оценка от 1 до 5 превращается в значение от -2 до +2
        preference = rating.score - 3

        for genre in movie.genres.split("|"):
            if genre == "(no genres listed)":
                continue

            genre_scores[genre] = (
                genre_scores.get(genre, 0) + preference
            )

    # Исключаем фильмы, которые пользователь уже оценил
    rated_ids = [
        rating.movie_id for rating in user_ratings
    ]

    candidates = Movie.query.filter(
        ~Movie.id.in_(rated_ids)
    ).all()

    recommendations = []

    for movie in candidates:
        if not movie.genres:
            continue

        genres = [
            genre for genre in movie.genres.split("|")
            if genre != "(no genres listed)"
        ]

        if not genres:
            continue

        # Рассчитываем среднюю предпочтительность жанров
        total_score = sum(
            genre_scores.get(genre, 0)
            for genre in genres
        )

        personal_score = total_score / len(genres)

        recommendations.append(
            (personal_score, movie)
        )

    # Сначала показываем фильмы с наибольшим баллом
    recommendations.sort(
        key=lambda item: (item[0], item[1].id),
        reverse=True
    )

    return [
        movie
        for score, movie in recommendations[:limit]
    ]
