const API_URL ="https://mini-notes-backend-pb8t.onrender.com";
const registerForm = document.getElementById("register-form");

registerForm.addEventListener("submit",async function (event) {
    event.preventDefault();

    const name = document.getElementById("name").value.trim();
    const email = document.getElementById("email").value.trim();
    const password = document.getElementById("password").value;

    const message = document.getElementById("message");

    message.textContent = "Creating your account...";

    try {
        const response = await fetch(`${API_URL}/register`,{
            method: "POST",

            headers: {
                "Content-type": "application/json"
            },

            body: JSON.stringify({
                name: name,
                email: email,
                password: password
            })

        });

        const data =await response.json();

        if(response.ok) {

            throw new Error(data.detail || "Registration failed");
        }

        message.textContent = "Account created successfully!";

        registerForm.reset();

        setTimeout(() =>{
            window.location.href = "login.html";
        }, 1200);
    } catch (error) {
        message.textContent = error.message;
    }
});