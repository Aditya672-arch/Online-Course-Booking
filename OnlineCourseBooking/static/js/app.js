// Ask the student to confirm before creating an admission application.
document.addEventListener("DOMContentLoaded", function () {
    const forms = document.querySelectorAll("form[data-confirm]");

    forms.forEach(function (form) {
        form.addEventListener("submit", function (event) {
            // Prevent an accidental duplicate click while the request is submitted.
            if (form.dataset.submitting === "true") {
                event.preventDefault();
                return;
            }

            const confirmed = window.confirm(form.dataset.confirm);
            if (!confirmed) {
                event.preventDefault();
                return;
            }

            form.dataset.submitting = "true";
            const button = form.querySelector('button[type="submit"]');
            if (button) {
                button.disabled = true;
                button.textContent = "Submitting...";
            }
        });
    });

    // Restore controls when a browser returns to the page from its history cache.
    window.addEventListener("pageshow", function () {
        forms.forEach(function (form) {
            delete form.dataset.submitting;
            const button = form.querySelector('button[type="submit"]');
            if (button) {
                button.disabled = false;
                if (button.textContent === "Submitting...") {
                    button.textContent = "Apply";
                }
            }
        });
    });
});
