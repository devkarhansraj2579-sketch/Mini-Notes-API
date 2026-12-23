const API_URL = "http://127.0.0.1:8000";


//GET login token
function getToken(){
    return (
        localStorage.getItem("mini_notes_token") || sessionStorage.getItem("mini_notes_token")
    );
}

//Check whether  user is logged in
function checkAuthentication() {
    const token = getToken();

    if(!token) {
        window.location.href = "login.html";
        return false;
    }

    return true;
}


//Common authenticated API request
async  function apiRequest(url, options = {}) {
    const token = getToken();

    if(!token) {
        window.location.href = "login.html";
        throw new Error("Please login first");
    }

    const response = await  fetch(url, {
        ...options,

        headers: {
            ...options.headers,
            "Authorization":`Bearer ${token}`
        }
    });

    if(response.status ===401) {
        localStorage.removeItem("mini_notes_token");
        sessionStorage.removeItem("mini_notes_token");

        window.location.href = "login.html";

        throw new Error("Session expired. Please login again.");
    }

    return response;
}
//ADD a new note
async function addNote() {

    const title = document.getElementById("title").value;
    const content = document.getElementById("content").value;
    const message = document.getElementById("message");

    if (!title.trim() || !content.trim()) {
        message.textContent = "Please fill in both fields";
        return;

    }

    try{
        const response =  await apiRequest(`${API_URL}/notes`,{
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                title: title,
                content: content
            })
        });

        if(!response.ok) {
            const errorDate = await response.json();

            console.log("FastAPI Error:", errorDate);

            throw new Error(JSON.stringify(errorDate.detail));
        }

        document.getElementById("title").value = "";
        document.getElementById("content").value = "";

        message.textContent =  "Note saved successfully!";

         await loadNotes();

    } catch (error){
        message.textContent = error.message;
    }
}

//Display all notes

async function loadNotes() {
    const response = await apiRequest(`${API_URL}/notes`);

    if(!response.ok) {
        throw new Error("Could not load notes");
    }

    const notes = await response.json();

    const noteList = document.getElementById("notes-list");

    noteList.replaceChildren();

    notes.forEach(note =>{
        const card = document.createElement("div");
        card.className = "note-card";

        const heading = document.createElement("h3");
        heading.textContent = note.title;

        const paragraph = document.createElement("p");
        paragraph.textContent = note.content;

        const deleteButton = document.createElement("button");
        deleteButton.textContent = "Delete";
        deleteButton.className = "delete-btn";

        deleteButton.addEventListener("click", () =>{
            deleteNote(note.id);
        });

        card.append(heading,paragraph,deleteButton);

        noteList.appendChild(card);
    });
}

//Delete a note
async function deleteNote(id) {
    try {
        const response = await apiRequest(`${API_URL}/notes/${id}`, {
            method: "DELETE"
        });

        if(!response.ok) {
            throw new Error("Could not delete note");
        }

        await loadNotes();

    } catch(error) {
        document.getElementById("message").textContent = error.message;
    }
}

//Load notes when website opens

document.addEventListener("DOMContentLoaded", () => {

    if (checkAuthentication()) {
        loadNotes();
    }
});

//Logout user
function logout() {

    //Remove authentication tokens
    localStorage.removeItem("mini_notes_token");
    sessionStorage.removeItem("mini_notes_token");

    //Redirect to login page
    window.location.href = "http://localhost:63342/MNA/frontend/login.html";
}

