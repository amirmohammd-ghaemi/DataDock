document.addEventListener("DOMContentLoaded",function(){
    const uploadInput=document.getElementById("profile-upload");
    const previewImage=document.getElementById("profile-preview");
    const placeholder=document.getElementById("avatar-placeholder")
    const removeButton=document.getElementById("remove-photo");
    uploadInput.addEventListener("change",function(){
        const file=uploadInput.files[0]
        if(!file) return;
        if(!file.type.startsWith("images/")){
            alert("Please select a valid image.")
            uploadInput.value="";
            return;
        }
        const imageURL=URL.createObjectURL(file)
        previewImage.src=imageURL
        previewImage.style.display="block"
        previewImage.style.display="none"

        removeButton.disabled=false

        uploadInput.form.submit()
    })
    removeButton.addEventListener("click",function(){
        previewImage.src=""
        previewImage.style.display="none"
        placeholder.style.display="block"
        uploadInput.value=""
        removeButton.disabled=true
    })
})