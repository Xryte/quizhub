// Таймер прохождения теста: обратный отсчёт и автоотправка, когда время вышло.

const timerEl = document.getElementById("timer");
const textEl = document.getElementById("timer-text");
const progressEl = document.getElementById("timer-progress");
const form = document.getElementById("quiz-form");

const total = parseInt(timerEl.dataset.seconds, 10);
const deadline = Date.now() + total * 1000;
let submitted = false;

form.addEventListener("submit", () => { submitted = true; });

// Предупреждение, если пользователь пытается уйти со страницы во время теста
window.addEventListener("beforeunload", (e) => {
    if (!submitted) { e.preventDefault(); e.returnValue = ""; }
});

function tick() {
    const left = Math.max(0, Math.round((deadline - Date.now()) / 1000));
    const m = Math.floor(left / 60);
    const s = String(left % 60).padStart(2, "0");
    textEl.textContent = `${m}:${s}`;
    progressEl.style.width = `${(left / total) * 100}%`;

    if (left <= 30) {
        timerEl.classList.replace("bg-primary", "bg-danger");
        progressEl.classList.add("bg-danger");
    }
    if (left === 0) {
        clearInterval(interval);
        if (!submitted) {
            submitted = true;
            form.submit();
        }
    }
}

const interval = setInterval(tick, 250);
tick();
