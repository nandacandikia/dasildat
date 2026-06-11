document.addEventListener('DOMContentLoaded', () => {
    // ====== DOM ELEMENTS ======
    const form = document.getElementById('prediction-form');
    const resultPanel = document.getElementById('result-panel');
    const resultPrice = document.getElementById('result-price');
    const modelUsedBadge = document.getElementById('model-used');
    const predictTimeBadge = document.getElementById('predict-time');
    const btnPredict = document.querySelector('.btn-predict');
    const modelChoice = document.getElementById('model-choice');
    const toast = document.getElementById('toast');
    const toastTitle = document.getElementById('toast-title');
    const toastMessage = document.getElementById('toast-message');
    const themeToggle = document.getElementById('theme-toggle');
    const currentDateEl = document.getElementById('current-date');

    let currentPrice = 0;

    // ====== UTILITY FUNCTIONS ======
    function formatDate() {
        const options = { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' };
        const today = new Date().toLocaleDateString('id-ID', options);
        currentDateEl.textContent = today;
    }

    function formatCurrency(value) {
        return Number(value).toLocaleString('en-US', {
            minimumFractionDigits: 2,
            maximumFractionDigits: 2
        });
    }

    function showToast(title, message, type = 'error') {
        toastTitle.textContent = title;
        toastMessage.textContent = message;
        
        if (type === 'success') {
            toast.style.background = '#10b981';
        } else {
            toast.style.background = '#ef4444';
        }
        
        toast.classList.add('show');
        setTimeout(() => {
            toast.classList.remove('show');
        }, 4000);
    }

    function animatePrice(targetValue) {
        const start = currentPrice;
        const duration = 800;
        const startTime = Date.now();

        function update() {
            const elapsed = Date.now() - startTime;
            const progress = Math.min(elapsed / duration, 1);
            
            // Easing: easeOutQuad
            const easeProgress = progress * (2 - progress);
            const current = start + (targetValue - start) * easeProgress;
            
            resultPrice.textContent = formatCurrency(current);
            
            if (progress < 1) {
                requestAnimationFrame(update);
            } else {
                currentPrice = targetValue;
            }
        }
        
        requestAnimationFrame(update);
    }

    // ====== FORM SUBMISSION ======
    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        // Collect form data
        const formData = {
            age: document.getElementById('age').value,
            gender: document.getElementById('gender').value,
            bmi: document.getElementById('bmi').value,
            children: document.getElementById('children').value,
            smoker: document.getElementById('smoker').value,
            region: document.getElementById('region').value,
            occupation: document.getElementById('occupation').value,
            annual_income_usd: document.getElementById('annual_income_usd').value,
            exercise_level: document.getElementById('exercise_level').value,
            chronic_diseases: document.getElementById('chronic_diseases').value,
            doctor_visits_per_year: document.getElementById('doctor_visits_per_year').value,
            hospitalizations_last_year: document.getElementById('hospitalizations_last_year').value,
            alcohol_consumption_per_week: document.getElementById('alcohol_consumption_per_week').value,
            insurance_plan: document.getElementById('insurance_plan').value,
            model: modelChoice.value
        };

        // Disable button and show loading state
        btnPredict.disabled = true;
        btnPredict.innerHTML = '<i class="fas fa-spinner animate-spin"></i> Memproses...';

        const startTime = performance.now();

        try {
            // Determine endpoint
            let endpoint = '/predict';
            if (window.location.pathname.endsWith('.html') || window.location.pathname.includes('/web_app/')) {
                endpoint = 'predict.php';
            }

            // Make prediction request
            const response = await fetch(endpoint, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(formData)
            });

            const endTime = performance.now();
            const timeElapsed = Math.round(endTime - startTime);

            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.error || 'Server error');
            }

            const result = await response.json();

            // Display result
            resultPanel.classList.remove('hidden');
            animatePrice(result.prediction);
            modelUsedBadge.textContent = `Model: ${result.model_used}`;
            predictTimeBadge.innerHTML = `<i class="fas fa-clock"></i> ${timeElapsed}ms`;

            // Save to history
            saveToHistory({
                ...formData,
                prediction: result.prediction,
                model_used: result.model_used,
                timestamp: new Date().toLocaleString('id-ID')
            });

            showToast('Prediksi Berhasil', `Estimasi biaya medis Anda adalah $${formatCurrency(result.prediction)}`, 'success');

        } catch (error) {
            console.error('Prediction error:', error);
            showToast('Prediksi Gagal', error.message || 'Terjadi kesalahan saat memproses prediksi');
            resultPanel.classList.add('hidden');
        } finally {
            btnPredict.disabled = false;
            btnPredict.innerHTML = '<i class="fas fa-calculator"></i> Hitung Estimasi Biaya Medis';
        }
    });

    // ====== HISTORY MANAGEMENT ======
    function saveToHistory(data) {
        try {
            let history = JSON.parse(localStorage.getItem('insuranceHistory')) || [];
            history.push(data);
            // Keep only last 50 entries
            if (history.length > 50) {
                history = history.slice(-50);
            }
            localStorage.setItem('insuranceHistory', JSON.stringify(history));
        } catch (err) {
            console.error('Error saving history:', err);
        }
    }

    function getHistory() {
        try {
            return JSON.parse(localStorage.getItem('insuranceHistory')) || [];
        } catch (err) {
            console.error('Error reading history:', err);
            return [];
        }
    }

    // ====== THEME TOGGLE ======
    themeToggle.addEventListener('click', () => {
        const isDark = document.documentElement.classList.toggle('dark');
        localStorage.setItem('theme', isDark ? 'dark' : 'light');
        updateThemeIcon();
    });

    function updateThemeIcon() {
        const isDark = document.documentElement.classList.contains('dark');
        themeToggle.innerHTML = isDark ? '<i class="fas fa-sun text-slate-400"></i>' : '<i class="fas fa-moon text-slate-600"></i>';
    }

    // ====== NAVIGATION ======
    const navItems = document.querySelectorAll('.nav-item');
    navItems.forEach(item => {
        item.addEventListener('click', (e) => {
            e.preventDefault();
            navItems.forEach(nav => nav.classList.remove('active'));
            item.classList.add('active');
            
            const page = item.dataset.page;
            console.log('Navigate to:', page);
            // Implement page navigation as needed
        });
    });

    // ====== INITIALIZATION ======
    function init() {
        formatDate();
        updateThemeIcon();
        
        // Set update date every minute
        setInterval(formatDate, 60000);
    }

    init();
});
