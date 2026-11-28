// Конструктор теста: добавление/удаление вопросов и вариантов ответа.
// Перед отправкой поля переименовываются в q-0-text, q-0-opt-0, q-0-correct ...

const container = document.getElementById("questions");
const tpl = document.getElementById("question-tpl");
const MAX_OPTIONS = 6;
let uid = 0; // уникальный id для группы радиокнопок

function addOption(block, value = "", checked = false) {
    const options = block.querySelector(".options");
    if (options.children.length >= MAX_OPTIONS) return;
    const row = document.createElement("div");
    row.className = "input-group mb-2 option-row";
    row.innerHTML = `
        <div class="input-group-text">
            <input class="form-check-input mt-0 opt-correct" type="radio" name="correct-${block.dataset.uid}">
        </div>
        <input class="form-control opt-text" placeholder="Вариант ответа">
        <button type="button" class="btn btn-outline-secondary remove-option"><i class="bi bi-dash"></i></button>`;
    row.querySelector(".opt-text").value = value;
    row.querySelector(".opt-correct").checked = checked;
    row.querySelector(".remove-option").onclick = () => {
        if (options.children.length > 2) row.remove();
    };
    options.appendChild(row);
}

function addQuestion(data = null) {
    const block = tpl.content.firstElementChild.cloneNode(true);
    block.dataset.uid = uid++;
    block.querySelector(".q-text").value = data ? data.text : "";
    block.querySelector(".add-option").onclick = () => addOption(block);
    block.querySelector(".remove-question").onclick = () => {
        if (container.children.length > 1) { block.remove(); renumber(); }
    };
    const opts = data && data.options.length ? data.options : ["", "", "", ""];
    opts.forEach((text, i) => addOption(block, text, data && data.correct === i));
    container.appendChild(block);
    renumber();
}

function renumber() {
    container.querySelectorAll(".q-num").forEach((el, i) => el.textContent = i + 1);
}

// Перед отправкой формы задаём полям имена, понятные серверу
document.getElementById("test-form").addEventListener("submit", () => {
    container.querySelectorAll(".question-block").forEach((block, qi) => {
        block.querySelector(".q-text").name = `q-${qi}-text`;
        block.querySelectorAll(".option-row").forEach((row, oi) => {
            row.querySelector(".opt-text").name = `q-${qi}-opt-${oi}`;
            const radio = row.querySelector(".opt-correct");
            radio.name = `q-${qi}-correct`;
            radio.value = oi;
        });
    });
});

document.getElementById("add-question").onclick = () => addQuestion();

// Старт: черновик после ошибки (передаётся через json_script) или один пустой вопрос
const draftEl = document.getElementById("quiz-draft");
const draft = draftEl ? JSON.parse(draftEl.textContent) : [];
if (draft.length) {
    draft.forEach(q => addQuestion(q));
} else {
    addQuestion();
}
