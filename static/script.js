const input = document.getElementById("pdf_file");
const zone = document.getElementById("dropZone");
const title = document.getElementById("fileTitle");
const hint = document.getElementById("fileHint");
const form = document.getElementById("uploadForm");
const button = document.getElementById("submitBtn");

function showFile(file) {
  if (!file) return;
  title.textContent = file.name;
  hint.textContent = (file.size / (1024 * 1024)).toFixed(2) + " MB";
}
input.addEventListener("change", () => showFile(input.files[0]));
["dragenter", "dragover"].forEach(eventName => zone.addEventListener(eventName, e => {
  e.preventDefault(); zone.classList.add("drag");
}));
["dragleave", "drop"].forEach(eventName => zone.addEventListener(eventName, e => {
  e.preventDefault(); zone.classList.remove("drag");
}));
zone.addEventListener("drop", e => {
  const files = e.dataTransfer.files;
  if (files.length) {
    input.files = files;
    showFile(files[0]);
  }
});
form.addEventListener("submit", () => {
  button.disabled = true;
  button.textContent = "Konvertatsiya qilinmoqda...";
});
