const tbody = document.getElementById("students-tbody");
const rawJsonEl = document.getElementById("raw-json").querySelector("code");
const resultTitleEl = document.getElementById("result-title");
const resultCountEl = document.getElementById("result-count");
const httpStatusEl = document.getElementById("http-status");
const statusBarEl = document.getElementById("status-bar");

const btnAll = document.getElementById("btn-all");
const btnAdults = document.getElementById("btn-adults");
const searchForm = document.getElementById("search-form");
const idInput = document.getElementById("student-id-input");

function setStatus(message, type = "ok") {
    statusBarEl.textContent = message;
    statusBarEl.className = `status-bar ${type}`;
}

function clearStatus() {
    statusBarEl.textContent = "";
    statusBarEl.className = "status-bar hidden";
}

function renderRows(students) {
    if (!Array.isArray(students) || students.length === 0) {
        tbody.innerHTML = '<tr><td colspan="5" class="empty-cell">Нет данных для отображения</td></tr>';
        resultCountEl.textContent = "0";
        return;
    }

    resultCountEl.textContent = String(students.length);
    tbody.innerHTML = students
        .map(
            (s) => `
            <tr>
                <td>${s.id}</td>
                <td>${s.full_name}</td>
                <td>${s.age}</td>
                <td>${s.group}</td>
                <td>${s.average_grade}</td>
            </tr>
        `
        )
        .join("");
}

async function fetchEndpoint(url, title) {
    clearStatus();
    resultTitleEl.textContent = title;

    try {
        const response = await fetch(url);
        const data = await response.json();

        httpStatusEl.textContent = `HTTP ${response.status}`;
        rawJsonEl.textContent = JSON.stringify(data, null, 2);

        if (!response.ok) {
            renderRows([]);
            setStatus(data.error || `Ошибка запроса (HTTP ${response.status})`, "error");
            return;
        }

        const list = Array.isArray(data) ? data : [data];
        renderRows(list);
        setStatus(`Загружено записей: ${list.length} (${url})`, "ok");
    } catch (err) {
        httpStatusEl.textContent = "HTTP ERR";
        renderRows([]);
        setStatus(`Ошибка сети при обращении к ${url}: ${err.message}`, "error");
    }
}

btnAll.addEventListener("click", () => {
    fetchEndpoint("/api/students", "Все студенты");
});

btnAdults.addEventListener("click", () => {
    fetchEndpoint("/api/students/adults", "Студенты старше 18 лет");
});

searchForm.addEventListener("submit", (event) => {
    event.preventDefault();
    const idValue = idInput.value.trim();
    if (!idValue) return;
    fetchEndpoint(`/api/students/${encodeURIComponent(idValue)}`, `Поиск студента по ID = ${idValue}`);
});

// Начальная загрузка всех студентов
fetchEndpoint("/api/students", "Все студенты");
