
document.addEventListener("DOMContentLoaded", () => {

    const title = document.getElementById("verification-title");
    const message = document.getElementById("verification-message");
    const icon = document.querySelector(".verification-icon");
    const checkmark = document.querySelector(".checkmark");

    const status = document.body.dataset.status;

    if (status === "error") {

        title.textContent = "Verification Failed";

        message.textContent =
            "Your verification link is invalid or has expired. Please request a new verification email.";

        checkmark.textContent = "✕";

        icon.style.background = "rgba(239, 68, 68, 0.15)";
        icon.style.borderColor = "#ef4444";

        checkmark.style.color = "#ef4444";

    } else {

        title.textContent = "Email Verified Successfully!";

        message.textContent =
            "Your email address has been verified. You can now access your DataDock account.";

        checkmark.textContent = "✓";

    }

});
