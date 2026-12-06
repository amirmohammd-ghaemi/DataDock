
const fileInput = document.getElementById("selection");
const filename = document.getElementById("file-name");

const flashMessages = document.querySelectorAll(
    ".success, .error, .warning"
);

fileInput.addEventListener("change", function () {
    if (this.files.length > 0) {
        const file = this.files[0];
        filename.textContent = file.name;
    } else {
        filename.textContent = "No file selected";
    }
});

flashMessages.forEach(function (message) {
    setTimeout(function () {
        message.classList.add("hide");
    }, 4000);

    setTimeout(function () {
        message.remove();
    }, 4500);
});
