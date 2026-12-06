const password = document.getElementById("password");
const flashMessages=document.querySelectorAll(".success, .error, .warning")
password.addEventListener("input", function () {

    const value = password.value;

    const length = document.getElementById("length");
    const number = document.getElementById("number");
    const uppercase = document.getElementById("uppercase");
    const special = document.getElementById("special");

    length.classList.toggle("valid", value.length >= 8);

    number.classList.toggle("valid", /[0-9]/.test(value));

    uppercase.classList.toggle("valid", /[A-Z]/.test(value));

    special.classList.toggle("valid", /[^A-Za-z0-9]/.test(value));

});

flashMessages.forEach(function(message){
    setTimeout(function(){
        message.classList.add("hide")
    },4000);

    setTimeout(function(){
        message.remove();
    },4500)
})