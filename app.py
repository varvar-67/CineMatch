from services.recommendation import get_recommendations
import os
import pandas as pd
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import (
    LoginManager,
    login_user,
    logout_user,
    current_user,
    login_required
)
from werkzeug.security import generate_password_hash, check_password_hash

from config import Config
from database import db, User, Movie, Rating, Favorite

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


with app.app_context():
    db.create_all()

    if Movie.query.count() == 0:
        csv_path = os.path.join(
            os.path.dirname(__file__),
            "data",
            "movies.csv"
        )

        movies_df = pd.read_csv(csv_path)

        for _, row in movies_df.iterrows():
            movie = Movie(
                id=int(row["movieId"]),
                title=row["title"],
                genres=row["genres"],
                description="",
                poster=""
            )

            db.session.add(movie)

        db.session.commit()

        print("Фильмы успешно загружены!")
    for movie in Movie.query.all():
        filename = f"{movie.id}.jpg"
        poster_path = os.path.join(
            os.path.dirname(__file__),
            "static",
            "posters",
            filename
        )

        if os.path.isfile(poster_path):
            movie.poster = f"posters/{filename}"

    db.session.commit()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/catalog")
def catalog():
    movies = Movie.query.all()
    return render_template("catalog.html", movies=movies)


@app.route("/movie/<int:movie_id>", methods=["GET", "POST"])
def movie(movie_id):
    selected_movie = Movie.query.get_or_404(movie_id)

    if request.method == "POST":
        if not current_user.is_authenticated:
            return redirect(url_for("login"))

        score = request.form.get("score", type=int)

        if score is None or score < 1 or score > 5:
            flash("Выберите оценку от 1 до 5")
            return redirect(url_for("movie", movie_id=movie_id))

        rating = Rating.query.filter_by(
            user_id=current_user.id,
            movie_id=movie_id
        ).first()

        if rating:
            rating.score = score
        else:
            rating = Rating(
                user_id=current_user.id,
                movie_id=movie_id,
                score=score
            )
            db.session.add(rating)

        db.session.commit()
        flash("Ваша оценка сохранена!")

        return redirect(url_for("movie", movie_id=movie_id))

    user_rating = None
    is_favorite = False

    if current_user.is_authenticated:
        user_rating = Rating.query.filter_by(
            user_id=current_user.id,
            movie_id=movie_id
        ).first()

        is_favorite = Favorite.query.filter_by(
            user_id=current_user.id,
            movie_id=movie_id
        ).first() is not None

    return render_template(
        "movie.html",
        movie=selected_movie,
        user_rating=user_rating,
        is_favorite=is_favorite
    )


@app.route("/favorite/<int:movie_id>", methods=["POST"])
@login_required
def toggle_favorite(movie_id):
    selected_movie = Movie.query.get_or_404(movie_id)

    favorite = Favorite.query.filter_by(
        user_id=current_user.id,
        movie_id=selected_movie.id
    ).first()

    if favorite:
        db.session.delete(favorite)
        flash("Фильм удалён из избранного")
    else:
        favorite = Favorite(
            user_id=current_user.id,
            movie_id=selected_movie.id
        )
        db.session.add(favorite)
        flash("Фильм добавлен в избранное")

    db.session.commit()

    return redirect(url_for("movie", movie_id=movie_id))


@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("index"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        if not username or not email or not password:
            flash("Заполните все поля")
        elif len(password) < 8:
            flash("Пароль должен содержать минимум 8 символов")
        elif User.query.filter_by(username=username).first():
            flash("Это имя пользователя уже занято")
        elif User.query.filter_by(email=email).first():
            flash("Этот email уже зарегистрирован")
        else:
            user = User(
                username=username,
                email=email,
                password=generate_password_hash(password)
            )

            db.session.add(user)
            db.session.commit()

            login_user(user)
            return redirect(url_for("index"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("index"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for("index"))

        flash("Неверное имя пользователя или пароль")

    return render_template("login.html")


@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("index"))


@app.route("/profile")
@login_required
def profile():
    ratings_count = Rating.query.filter_by(
        user_id=current_user.id
    ).count()

    favorites_count = Favorite.query.filter_by(
        user_id=current_user.id
    ).count()

    return render_template(
        "profile.html",
        ratings_count=ratings_count,
        favorites_count=favorites_count
    )


@app.route("/favorites")
@login_required
def favorites():
    user_favorites = Favorite.query.filter_by(
        user_id=current_user.id
    ).all()

    movies = [
        Movie.query.get(favorite.movie_id)
        for favorite in user_favorites
    ]

    return render_template(
        "favorites.html",
        movies=movies
    )


@app.route("/recommendations")
@login_required
def recommendations():
    movies = get_recommendations(current_user.id, limit=12)

    return render_template(
        "recommendations.html",
        movies=movies
    )


if __name__ == "__main__":
    app.run(debug=True)