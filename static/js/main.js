
document.addEventListener("DOMContentLoaded", function () {

    // Responsive navigation menu
    const menuToggle = document.getElementById("menuToggle");
    const navbarMenu = document.getElementById("navbarMenu");

    if (menuToggle && navbarMenu) {
        menuToggle.addEventListener("click", function () {
            const isOpen = navbarMenu.classList.toggle("show");
            menuToggle.setAttribute("aria-expanded", isOpen);
        });
    }

    // Automatically dismiss success messages
    document.querySelectorAll(".alert-success").forEach(function (alert) {
        setTimeout(function () {
            if (typeof bootstrap !== "undefined") {
                bootstrap.Alert.getOrCreateInstance(alert).close();
            }
        }, 4500);
    });

    // Confirm before deleting records
    document.querySelectorAll("[data-confirm]").forEach(function (element) {
        element.addEventListener("click", function (event) {
            const message = element.dataset.confirm || "Are you sure?";

            if (!window.confirm(message)) {
                event.preventDefault();
            }
        });
    });

    // Client-side image size and extension check
    document.querySelectorAll('input[type="file"][data-image-check]').forEach(function (input) {
        input.addEventListener("change", function () {
            const file = input.files[0];
            if (!file) return;

            const allowed = ["jpg", "jpeg", "png", "webp"];
            const extension = file.name.split(".").pop().toLowerCase();

            if (!allowed.includes(extension)) {
                alert("Please select a JPG, PNG or WEBP image.");
                input.value = "";
                return;
            }

            if (file.size > 2 * 1024 * 1024) {
                alert("Image size must not exceed 2 MB.");
                input.value = "";
            }
        });
    });

    // Basic client-side validation for forms
    document.querySelectorAll("form[data-validate]").forEach(function (form) {
        form.addEventListener("submit", function (event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
                form.classList.add("was-validated");
            }
        });
    });

});
