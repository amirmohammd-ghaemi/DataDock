
document.addEventListener("DOMContentLoaded", function () {

    const sidebar = document.querySelector(".sidebar");
    const toggleButton = document.getElementById("sidebar-toggle");

    if (!sidebar || !toggleButton) return;

    toggleButton.addEventListener("click", function () {
        sidebar.classList.toggle("open");
    });

    document.addEventListener("click", function (event) {
        const clickedInsideSidebar = sidebar.contains(event.target);
        const clickedToggle = toggleButton.contains(event.target);

        if (
            window.innerWidth <= 850 &&
            !clickedInsideSidebar &&
            !clickedToggle
        ) {
            sidebar.classList.remove("open");
        }
    });

    window.addEventListener("resize", function () {
        if (window.innerWidth > 850) {
            sidebar.classList.remove("open");
        }
    });

});
