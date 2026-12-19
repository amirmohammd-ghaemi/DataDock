document.addEventListener("DOMContentLoaded",function(){
    const loginForm=document.querySelector(".auth-form")
    const loginButton=document.querySelector(".login-button")
    if (loginForm && loginButton){
        loginForm.addEventListener("submit",function(){
            if(!loginForm.checkValidity()){
                return
            }

            loginButton.disabled=true;
            loginButton.classList.add("loading")

            loginButton.innerHTML=`
                <span class="loading-spinner"></span>
                <span>Signing in...</span>
            `
        })
    }
    const navigationLinks=document.querySelectorAll(
        ".auth-footer a, .password-label a"
    );

    navigationLinks.forEach(function(link){
        link.addEventListener("click",function(event){
            const destination=link.getAttribute("href");
            if(!destination || destination.startsWith("#") || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey){
                return;
            }
            event.preventDefault();
            document.body.classList.add("page-exit")
            setTimeout(function(){
                window.location.href=destination
            },350)
        })

    })

    const flashMessages=document.querySelector(".flash-message");
    flashMessages.forEach(function(message){
        setTimeout(function(){
            message.classList.add("hide")
        },4000)

        setTimeout(function(){
            message.remove();
        },4500)
    })
})
