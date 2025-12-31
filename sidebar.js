let pdfFile = null;
let droppedUrl = null;

// Drag-and-Drop for PDF & URL
document.getElementById('pdf-drop').addEventListener('drop', (event) => {
    event.preventDefault();
    const data = event.dataTransfer.getData("text/plain");

    if (data.startsWith("http") || data.startsWith("www")) {
        // If dropped item is a URL
        droppedUrl = data;
        pdfFile = null;
        document.getElementById('parsedData').innerText = `URL Ready: ${droppedUrl}`;
    } else {
        // If dropped item is a PDF
        const file = event.dataTransfer.files[0];
        if (file && file.type === 'application/pdf') {
            pdfFile = file;
            droppedUrl = null;
            document.getElementById('parsedData').innerText = `PDF Ready: ${file.name}`;
        } else {
            alert("Invalid file type. Please drop a valid PDF or URL.");
        }
    }
});
document.getElementById('pdf-drop').addEventListener('dragover', (event) => event.preventDefault());


// Upload & Parse File (PDF or URL)
document.getElementById('uploadBtn').addEventListener('click', async () => {
    const formData = new FormData();
    let apiUrl = "";

    if (pdfFile) {
        // Upload PDF
        formData.append("file", pdfFile);
        apiUrl = "http://127.0.0.1:8000/parse-pdf";
    } else if (droppedUrl) {
        // Parse URL
        formData.append("url", droppedUrl);
        apiUrl = "http://127.0.0.1:8000/parse-url";
    } else {
        alert("Please drop a PDF or URL first.");
        return;
    }

    try {
        const response = await fetch(apiUrl, {
            method: "POST",
            body: formData
        });

        if (!response.ok) {
            throw new Error(`Server error: ${response.status} - ${response.statusText}`);
        }

        const result = await response.json();
        displayParsedData(result);

    } catch (error) {
        console.error("Error:", error);
        alert("Failed to parse. Check your FastAPI server.");
    }
});

// Function to display parsed data
function displayParsedData(result) {
    const skills = Array.isArray(result.skills) ? result.skills.join(", ") : "Not Found";

    document.getElementById('parsedData').innerHTML = `
        <h3>Parsed Resume Data:</h3>
        <p><b>Name:</b> ${result.name || "Not Found"}</p>
        <p><b>Profile:</b> ${result.profile || "Not Found"}</p>
        <p><b>Email:</b> ${result.email || "Not Found"}</p>
        <p><b>Phone:</b> ${result.phone || "Not Found"}</p>
        <p><b>Skills:</b> ${skills}</p>
        <p><b>Total Experience:</b> ${result.experience || "Not Found"} </p>
    `;
}


