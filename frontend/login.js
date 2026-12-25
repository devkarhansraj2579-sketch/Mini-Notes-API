
const API_URL = "https://mini-notes-backend-pb8t.onrender.com";

const loginForm = document.getElementById("login-form");

loginForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const email = document.getElementById("email").value.trim();
    const password = document.getElementById("password").value;
    const remember = document.getElementById("remember").checked;
    const message = document.getElementById("message");

    // Basic validation
    if (!email || !password) {
        message.textContent = "Please enter your email and password.";
        return;
    }

    message.textContent = "Logging in...";

    try {
        const response = await fetch(`${API_URL}/login`, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                email: email,
                password: password
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                typeof data.detail === "string"
                    ? data.detail
                    : "Login failed. Please check your details."
            );
        }

        // Check whether access token exists
        if (!data.access_token) {
            throw new Error("Login failed. Authentication token missing.");
        }

        // Clear previous login token
        localStorage.removeItem("mini_notes_token");
        sessionStorage.removeItem("mini_notes_token");

        // Save token according to Remember me
        if (remember) {

            localStorage.setItem(
                "mini_notes_token",
                data.access_token
            );

        } else {

            sessionStorage.setItem(
                "mini_notes_token",
                data.access_token
            );
        }

        message.textContent = "Login successful!";

        // Open notes dashboard
        window.location.href = "index.html";

    } catch (error) {

        message.textContent = error.message;

    }

});
