
document.addEventListener("DOMContentLoaded", function () {

    // Flash messages
    const flashMessages = document.querySelectorAll(
        ".success, .error, .warning"
    );

    flashMessages.forEach(function (message) {
        setTimeout(function () {
            message.classList.add("hide");
        }, 4000);

        setTimeout(function () {
            message.remove();
        }, 4500);
    });


    // Password strength checker
    function setupPasswordStrength(inputId) {

        const password = document.getElementById(inputId);
        const progress = document.getElementById("password-progress");
        const strengthText = document.getElementById("strength-text");

        if (!password || !progress || !strengthText) {
            return;
        }

        const length = document.getElementById("length");
        const number = document.getElementById("number");
        const uppercase = document.getElementById("uppercase");
        const special = document.getElementById("special");

        password.addEventListener("input", function () {

            const value = password.value;

            const hasLength = value.length >= 8;
            const hasNumber = /[0-9]/.test(value);
            const hasUppercase = /[A-Z]/.test(value);
            const hasSpecial = /[^A-Za-z0-9]/.test(value);

            length?.classList.toggle("valid", hasLength);
            number?.classList.toggle("valid", hasNumber);
            uppercase?.classList.toggle("valid", hasUppercase);
            special?.classList.toggle("valid", hasSpecial);

            const score = [
                hasLength,
                hasNumber,
                hasUppercase,
                hasSpecial
            ].filter(Boolean).length;

            const levels = [
                { width: "0%", color: "", text: "Enter password" },
                { width: "25%", color: "#dc5555", text: "Weak" },
                { width: "50%", color: "#e5a52e", text: "Fair" },
                { width: "75%", color: "#e5a52e", text: "Good" },
                { width: "100%", color: "#39a96b", text: "Strong" }
            ];

            progress.style.width = levels[score].width;
            progress.style.backgroundColor = levels[score].color;
            strengthText.textContent = levels[score].text;

        });
    }


    setupPasswordStrength("password");
    setupPasswordStrength("new-password");

});
