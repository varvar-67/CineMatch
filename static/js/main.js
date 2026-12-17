
const searchInput = document.getElementById("searchInput");
const genreFilter = document.getElementById("genreFilter");
const movieCards = document.querySelectorAll(".movie-card");

function filterMovies() {
    const searchText = searchInput.value.toLowerCase().trim();
    const selectedGenre = genreFilter.value.toLowerCase();

    movieCards.forEach(card => {
        const title = card.dataset.title || "";
        const genres = card.dataset.genres || "";

        const matchesTitle = title.includes(searchText);
        const matchesGenre =
            selectedGenre === "all" ||
            genres.includes(selectedGenre);

        card.style.display =
            matchesTitle && matchesGenre ? "block" : "none";
    });
}

if (searchInput && genreFilter) {
    searchInput.addEventListener("input", filterMovies);
    genreFilter.addEventListener("change", filterMovies);
}
