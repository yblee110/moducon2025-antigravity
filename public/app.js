const searchInput = document.getElementById('searchInput');
const searchBtn = document.getElementById('searchBtn');
const resultsSection = document.getElementById('resultsSection');
const loadingIndicator = document.getElementById('loadingIndicator');
const heroSection = document.querySelector('.hero');

// Mock Data for demonstration
const MOCK_RESULTS = [
    {
        title: "It (2017)",
        poster_path: "https://image.tmdb.org/t/p/w500/9E2y5Q7WlCVNEhP5GiVTJhEhx1o.jpg",
        match_score: 98,
        description: "비 오는 날, 노란 우비를 입은 조지가 종이배를 띄우며 도로를 따라 뛰어가는 장면. 배가 하수구로 들어가고, 그 안에서 페니와이즈를 마주하게 된다."
    },
    {
        title: "Singin' in the Rain (1952)",
        poster_path: "https://image.tmdb.org/t/p/w500/lz1K3X2g4f2e5C8f6f8f6f8f6f8.jpg", // Placeholder or real path if available
        match_score: 45,
        description: "주인공이 비를 맞으며 가로등을 잡고 노래를 부르는 상징적인 장면. 우산을 접고 빗속에서 춤을 춘다."
    },
    {
        title: "My Neighbor Totoro (1988)",
        poster_path: "https://image.tmdb.org/t/p/w500/rtGDOeG9LzoerkDGZF9dnZhKTnZ.jpg",
        match_score: 30,
        description: "버스 정류장에서 사츠키가 토토로에게 우산을 빌려주는 장면. 토토로는 우산 위로 떨어지는 빗소리를 즐거워한다."
    }
];

searchBtn.addEventListener('click', performSearch);
searchInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') performSearch();
});

async function performSearch() {
    const query = searchInput.value.trim();
    if (!query) return;

    // UI Transition
    heroSection.classList.add('compact');
    loadingIndicator.classList.remove('hidden');
    resultsSection.innerHTML = '';
    resultsSection.classList.remove('visible');

    try {
        // API Call to Backend
        const response = await fetch('/search', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ query: query })
        });

        if (!response.ok) {
            const errorText = await response.text();
            console.error("Server Error:", errorText);
            try {
                const errorData = JSON.parse(errorText);
                throw new Error(errorData.error || `HTTP error! status: ${response.status}`);
            } catch (e) {
                throw new Error(`HTTP error! status: ${response.status}. Response: ${errorText.substring(0, 100)}...`);
            }
        }

        const data = await response.json();
        const results = data.results || [];

        renderResults(results);
    } catch (error) {
        console.error("Search failed:", error);
        resultsSection.innerHTML = `<p style="text-align:center; width:100%;">검색 중 오류가 발생했습니다.<br><small>${error.message}</small></p>`;
    } finally {
        loadingIndicator.classList.add('hidden');
        resultsSection.classList.add('visible');
    }
}

function renderResults(results) {
    if (results.length === 0) {
        resultsSection.innerHTML = '<p style="text-align:center; width:100%;">검색 결과가 없습니다.</p>';
        return;
    }

    results.forEach(movie => {
        const card = document.createElement('div');
        card.className = 'movie-card';

        // Handle poster image (fallback if broken)
        const posterUrl = movie.poster_path.startsWith('http')
            ? movie.poster_path
            : `https://image.tmdb.org/t/p/w500${movie.poster_path}`;

        card.innerHTML = `
            <div class="poster-wrapper">
                <img src="${posterUrl}" alt="${movie.movie_title} Poster" onerror="this.src='https://via.placeholder.com/300x450?text=No+Poster'">
            </div>
            <div class="card-content">
                <h3 class="movie-title">${movie.movie_title}</h3>
                <div class="match-score">Match Score: ${movie.match_score}%</div>
                <p class="scene-description">"${movie.description}"</p>
            </div>
        `;

        resultsSection.appendChild(card);
    });
}