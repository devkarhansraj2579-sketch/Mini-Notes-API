const API_URL = "http://127.0.0.1:8000";

const loginForm = document.getElementById("login-form");

loginForm.addEventListener("submit", async function(event) {
   event.preventDefault();

   const email = document.getElementById("email").value.trim();
   const password = document.getElementById("password").value;
   const remember = document.getElementById("remember").checked;
   const message = document.getElementById("message");

   message.textContent = "logging in...";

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
           throw new Error(data.detail || "Login failed");
       }

       //clear any previous login token
       localStorage.removeItem("mini_notes_token");
       sessionStorage.removeItem("mini_notes_token");

       //Save token according to Remember me
       if (remember) {
           localStorage.setItem(
               "mini_notes_token",
               data.access_token
           );
       }  else {
           sessionStorage.setItem(
               "mini_notes_token",
               data.access_token
           );
       }

       message.textContent = "Login successfully!";

       //open notes dashboard
       window.location.href = "index.html";
   } catch (error) {
       message.textContent = error.message;
   }
});