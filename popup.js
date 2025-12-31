document.getElementById("openSidebar").addEventListener("click", async () => {
    if (chrome.sidePanel) {
        await chrome.sidePanel.open({ path: "sidebar.html" });
    } else {
        alert("Side Panel API is not supported.");
    }
});
