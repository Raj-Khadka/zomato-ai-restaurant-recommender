document.addEventListener('DOMContentLoaded', () => {
    const root = document.getElementById('root');

    const api = {
        cities: '/api/cities',
        priceTiers: '/api/price-tiers',
        recommend: '/api/recommend',
    };

    let cities = [];
    let priceTiers = [];

    const renderCities = (cities) => {
        const citySelect = document.getElementById('city');
        if (!citySelect) return;
        citySelect.innerHTML = '';
        const defaultOption = document.createElement('option');
        defaultOption.value = '';
        defaultOption.textContent = 'Select a city';
        defaultOption.disabled = true;
        citySelect.appendChild(defaultOption);
        cities.forEach((city) => {
            const option = document.createElement('option');
            option.value = city;
            option.textContent = city;
            citySelect.appendChild(option);
        });
    };

    const renderPriceTiers = (tiers) => {
        const priceSelect = document.getElementById('budget');
        if (!priceSelect) return;
        priceSelect.innerHTML = '';
        priceTiers.forEach((tier) => {
            const option = document.createElement('option');
            option.value = tier;
            option.textContent = `₹${tier}`;
            priceSelect.appendChild(option);
        });
    };

    const renderForm = () => {
        if (!root) return;
        root.innerHTML = `
            <section class="hero">
                <h1 class="hero__title">Restaurant picks, tuned to your locality and budget.</h1>
                <p class="hero__subtitle">A smarter way to find where to eat next.</p>
            </section>
            <div class="steps">
                <div class="step">
                    <span class="step__num">01</span>
                    <span class="step__title">Share your vibe</span>
                    <span class="step__desc">Set your locality, price tier, and any preferences — cuisine, diet, whatever matters.</span>
                </div>
                <div class="step">
                    <span class="step__num">02</span>
                    <span class="step__title">We rank it</span>
                    <span class="step__desc">Restaurants get filtered and ranked, powered by LLM reasoning.</span>
                </div>
                <div class="step">
                    <span class="step__num">03</span>
                    <span class="step__title">Pick &amp; go</span>
                    <span class="step__desc">Ranked picks with rating, cost, and a short note on why each one fits.</span>
                </div>
            </div>
            <h2>Zomato AI Restaurant Recommender</h2>
            <form id="search-form">
                <div class="form-row">
                    <div class="form-group">
                        <label for="city">City</label>
                        <select id="city" name="city" required>
                            <option value="" disabled selected>Select a city</option>
                        </select>
                    </div>
                    <div class="form-group">
                        <label for="budget">Budget (for two)</label>
                        <select id="budget" name="budget" required>
                            <option value="" disabled selected>Select budget</option>
                        </select>
                    </div>
                </div>
                <div class="form-group">
                    <label for="preferences">Preferences (optional)</label>
                    <textarea id="preferences" name="preferences" rows="3" placeholder="e.g. vegetarian, quiet, romantic"></textarea>
                </div>
                <div class="form-row">
                    <div class="form-group">
                        <label for="top_k">No of Recommendations</label>
                        <input type="number" id="top_k" name="Recommendations" value="10" min="1" max="50" required>
                    </div>
                    <div class="form-group form-group--action">
                        <button type="submit" class="btn-submit">Search</button>
                    </div>
                </div>
            </form>
            <div id="results"></div>
            <div class="footer">Zomato AI · Built on Groq · Ranked in real time</div>
        `;
    };

    const showLoading = () => {
        const results = document.getElementById('results');
        if (!results) return;
        results.innerHTML = '<p class="loading">Loading recommendations...</p>';
    };

    const renderResults = (data) => {
        const results = document.getElementById('results');
        if (!results) return;
        if (!data || !data.items || data.items.length === 0) {
            results.innerHTML = '<p>No results found. Try different criteria.</p>';
            return;
        }
        let cards = data.items.map((item) => `
            <div class="result-card">
                <h3>${item.name}</h3>
                <p>Rate: ${item.rate_numeric} ⭐</p>
                <p> approx. cost for two: ₹${item.approx_cost_for_two}</p>
                <p>Location: ${item.location}</p>
                <p>Cuisines: ${item.cuisines}</p>
                <p>Rationale: ${item.rationale}</p>
            </div>
        `).join('');
        results.innerHTML = `<h2>Results</h2>${cards}`;
    };

    const showError = (message) => {
        const results = document.getElementById('results');
        if (results) {
            results.innerHTML = `<p style="color: red;">Error: ${message}</p>`;
            return;
        }
        if (!root) return;
        root.innerHTML = `<p style="color: red;">Error: ${message}</p>`;
    };

    Promise.all([
        fetch(api.cities).then((res) => {
            if (!res.ok) throw new Error('Failed to fetch cities');
            return res.json();
        }),
        fetch(api.priceTiers).then((res) => {
            if (!res.ok) throw new Error('Failed to fetch price tiers');
            return res.json();
        }),
    ]).then(([citiesRes, tiersRes]) => {
        cities = citiesRes.cities;
        priceTiers = tiersRes.tiers;
        renderForm();
        renderCities(cities);
        renderPriceTiers(priceTiers);
    }).catch((err) => {
        console.error(err);
        showError(err.message || 'Failed to load data');
    });

    root.addEventListener('submit', (e) => {
        e.preventDefault();
        const city = document.getElementById('city').value;
        const budget = document.getElementById('budget').value;
        const preferences = document.getElementById('preferences').value || undefined;
        const top_k = parseInt(document.getElementById('top_k').value, 10);

        if (!city || !budget) {
            showError('Please select a city and budget');
            return;
        }

        showLoading();

        fetch(api.recommend, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ city, price: parseInt(budget, 10), preferences, top_k }),
        })
            .then((res) => {
                if (!res.ok) {
                    return res.json().then((errData) => { throw new Error(errData.detail || 'Recommendation failed'); });
                }
                return res.json();
            })
            .then((data) => renderResults(data))
            .catch((err) => {
                console.error(err);
                showError(err.message || 'Something went wrong');
            });
    });
});