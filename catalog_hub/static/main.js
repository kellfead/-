// Переключение темы (Светлая / Мягкая тёмная)
document.addEventListener("DOMContentLoaded", () => {
    const themeBtn = document.getElementById("themeToggle");
    const currentTheme = localStorage.getItem("hub_theme") || "light";

    if (currentTheme === "dark") {
        document.documentElement.setAttribute("data-theme", "dark");
        if (themeBtn) themeBtn.textContent = "☀️";
    }

    if (themeBtn) {
        themeBtn.addEventListener("click", () => {
            const isDark = document.documentElement.getAttribute("data-theme") === "dark";
            const nextTheme = isDark ? "light" : "dark";
            document.documentElement.setAttribute("data-theme", nextTheme);
            localStorage.setItem("hub_theme", nextTheme);
            themeBtn.textContent = isDark ? "🌙" : "☀️";
        });
    }

    // Закрытие алертов flash
    document.querySelectorAll(".alert-close").forEach(btn => {
        btn.addEventListener("click", () => {
            const alert = btn.closest(".alert");
            if (alert) {
                alert.style.opacity = "0";
                setTimeout(() => alert.remove(), 250);
            }
        });
    });
});

// Модальное окно для создания задачи Канбан
function openTaskModal() {
    const modal = document.getElementById("taskModal");
    if (modal) modal.style.display = "flex";
}

function closeTaskModal() {
    const modal = document.getElementById("taskModal");
    if (modal) modal.style.display = "none";
}
