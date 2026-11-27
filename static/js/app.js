const fileInput = document.getElementById("fileInput");
const fileCount = document.getElementById("fileCount");
const copyBtn = document.getElementById("copyBtn");
const address = document.getElementById("address");

fileInput.addEventListener("change", () => {
    const count = fileInput.files.length;
    fileCount.textContent = count ? `${count} file(s) selected` : "No files selected";
});

copyBtn.addEventListener("click", async () => {
    try {
        await navigator.clipboard.writeText(address.textContent);
        copyBtn.textContent = "Copied!";
        setTimeout(() => copyBtn.textContent = "Copy Address", 1500);
    } catch {
        alert("Please copy the address manually.");
    }
});

if ("serviceWorker" in navigator) {
    window.addEventListener("load", () => {
        navigator.serviceWorker.register("/static/service-worker.js")
            .catch(console.error);
    });
}
