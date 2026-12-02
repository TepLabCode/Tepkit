(() => {
    const toggle = document.getElementById("show-zh-notes");
    if (!toggle) return;

    const key = "tepkit.showChineseNotes";
    function showNotes(show) {
        document.documentElement.classList.toggle("show-zh-notes", show);
        toggle.checked = show;
    }

    function restorePreference() {
        try {
            showNotes(localStorage.getItem(key) === "true");
        } catch {
            showNotes(toggle.checked);
        }
    }

    restorePreference();
    toggle.closest("label").hidden = false;
    toggle.addEventListener("change", () => {
        showNotes(toggle.checked);
        try {
            localStorage.setItem(key, String(toggle.checked));
        } catch {
            // The switch still works when browser storage is unavailable.
        }
    });
    window.addEventListener("pageshow", restorePreference);
    window.addEventListener("storage", restorePreference);
})();
