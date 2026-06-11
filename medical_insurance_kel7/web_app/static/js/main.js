document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('prediction-form');
    const resultBox = document.getElementById('result-box');
    const priceValue = document.getElementById('price-value');
    const modelBadge = document.getElementById('model-badge-used');
    const predictTime = document.getElementById('predict-time');
    const btnPredict = document.getElementById('btn-predict');
    const modelChoice = document.getElementById('model-choice');
    
    // Status Options
    const optSvr = document.getElementById('opt-svr');
    const optDt = document.getElementById('opt-dt');

    // Toast Elements
    const toast = document.getElementById('error-toast');
    const toastTitle = document.getElementById('toast-title');
    const toastMsg = document.getElementById('toast-message');
    const btnCloseToast = document.getElementById('btn-close-toast');

    let currentPrice = 0.00;

    // Toast Controller
    function showToast(title, message) {
        toastTitle.textContent = title;
        toastMsg.textContent = message;
        toast.classList.add('show');
        setTimeout(() => {
            hideToast();
        }, 5000);
    }

    function hideToast() {
        toast.classList.remove('show');
    }

    if (btnCloseToast) {
        btnCloseToast.addEventListener('click', hideToast);
    }

    // Dynamic Model Status Checker
    async function checkModelStatus() {
        try {
            let statusEndpoint = '/model_status';
            if (window.location.pathname.endsWith('.php') || window.location.pathname.includes('/web_app/')) {
                statusEndpoint = 'model_status.php';
            }
            const response = await fetch(statusEndpoint);
            if (!response.ok) throw new Error('Failed to fetch status');
            
            const status = await response.json();
            
            // Enable/disable option tags in select menu
            if (optSvr) {
                if (status.svr.available) {
                    optSvr.disabled = false;
                    optSvr.textContent = "Support Vector Regression (SVR) (Rizky)";
                } else {
                    optSvr.disabled = true;
                    optSvr.textContent = "Support Vector Regression (SVR) (Rizky) [TERKUNCI]";
                }
            }
            
            if (optDt) {
                if (status.dt.available) {
                    optDt.disabled = false;
                    optDt.textContent = "Decision Tree (Nanda)";
                } else {
                    optDt.disabled = true;
                    optDt.textContent = "Decision Tree (Nanda) [TERKUNCI]";
                }
            }
        } catch (err) {
            console.error('Error checking model status:', err);
        }
    }

    // Initial status check
    checkModelStatus();

    // Number roll animation for premium feel
    function animatePriceValue(targetPrice) {
        const start = currentPrice;
        const duration = 600; // ms
        const startTime = performance.now();

        function update(currentTime) {
            const elapsed = currentTime - startTime;
            const progress = Math.min(elapsed / duration, 1);
            
            // Easing function (easeOutQuad)
            const easeProgress = progress * (2 - progress);
            
            const value = start + (targetPrice - start) * easeProgress;
            priceValue.textContent = value.toLocaleString('en-US', {
                minimumFractionDigits: 2,
                maximumFractionDigits: 2
            });

            if (progress < 1) {
                requestAnimationFrame(update);
            } else {
                currentPrice = targetPrice;
            }
        }
        
        requestAnimationFrame(update);
    }

    // Form submission prediction request
    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        // Get values for all 14 fields
        const age = document.getElementById('age').value;
        const gender = document.getElementById('gender').value;
        const bmi = document.getElementById('bmi').value;
        const children = document.getElementById('children').value;
        const smoker = document.getElementById('smoker').value;
        const region = document.getElementById('region').value;
        const occupation = document.getElementById('occupation').value;
        const annual_income_usd = document.getElementById('annual_income_usd').value;
        const exercise_level = document.getElementById('exercise_level').value;
        const chronic_diseases = document.getElementById('chronic_diseases').value;
        const doctor_visits_per_year = document.getElementById('doctor_visits_per_year').value;
        const hospitalizations_last_year = document.getElementById('hospitalizations_last_year').value;
        const alcohol_consumption_per_week = document.getElementById('alcohol_consumption_per_week').value;
        const insurance_plan = document.getElementById('insurance_plan').value;
        const model = modelChoice.value;

        // Visual feedback
        btnPredict.disabled = true;
        btnPredict.innerHTML = '<i class="fa-solid fa-circle-notch fa-spin"></i> Menghitung...';

        const startTime = performance.now();

        try {
            let predictEndpoint = '/predict';
            if (window.location.pathname.endsWith('.php') || window.location.pathname.includes('/web_app/')) {
                predictEndpoint = 'predict.php';
            }
            const response = await fetch(predictEndpoint, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    age,
                    gender,
                    bmi,
                    children,
                    smoker,
                    region,
                    occupation,
                    annual_income_usd,
                    exercise_level,
                    chronic_diseases,
                    doctor_visits_per_year,
                    hospitalizations_last_year,
                    alcohol_consumption_per_week,
                    insurance_plan,
                    model
                })
            });

            const endTime = performance.now();
            const timeElapsed = Math.round(endTime - startTime);

            if (!response.ok) {
                const errData = await response.json();
                throw new Error(errData.error || 'Server error');
            }

            const data = await response.json();
            
            // Unhide result card
            resultBox.style.display = 'flex';
            
            // Animate target price roll
            animatePriceValue(data.prediction);
            
            // Update labels
            modelBadge.textContent = `Model: ${data.model_used}`;
            predictTime.innerHTML = `<i class="fa-regular fa-clock"></i> ${timeElapsed} ms`;

        } catch (error) {
            console.error('Prediction Error:', error);
            showToast('Gagal Prediksi', error.message);
        } finally {
            btnPredict.disabled = false;
            btnPredict.innerHTML = '<i class="fa-solid fa-calculator"></i> Hitung Estimasi Biaya';
        }
    });
});
