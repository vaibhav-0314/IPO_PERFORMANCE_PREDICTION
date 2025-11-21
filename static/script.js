// FEATURE IMPORTANCE CHART
function renderFeatureImportance(labels, values) {
    const canvas = document.getElementById("fiChart");
    if (!canvas) return;

    const ctx = canvas.getContext("2d");

    new Chart(ctx, {
        type: "bar",
        data: {
            labels: labels,
            datasets: [{
                data: values,
                backgroundColor: "#38bdf8",
            }]
        },
        options: {
            plugins: { legend: { display: false } },
            scales: {
                x: { ticks: { color: "#94a3b8" } },
                y: { ticks: { color: "#64748b" } }
            }
        }
    });
}

// PROBABILITY BARS
function applyProbabilityBars() {
    const lossBar = document.querySelector(".prob-bar-fill-loss");
    if (lossBar && lossBar.dataset.probLoss) {
        lossBar.style.width = (parseFloat(lossBar.dataset.probLoss) * 100) + "%";
    }

    const profitBar = document.querySelector(".prob-bar-fill-profit");
    if (profitBar && profitBar.dataset.probProfit) {
        profitBar.style.width = (parseFloat(profitBar.dataset.probProfit) * 100) + "%";
    }
}
