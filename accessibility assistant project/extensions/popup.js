const startButton = document.getElementById("start");
const stopButton = document.getElementById("stop");
const captions = document.getElementById("captions");

let isListening = false;

function updateButtons() {
  startButton.disabled = isListening;
  stopButton.disabled = !isListening;
}

startButton.addEventListener("click", () => {
  isListening = true;

  captions.textContent =
    "Welcome to today's lecture. Today we are learning about Artificial Intelligence.";

  updateButtons();
});

stopButton.addEventListener("click", () => {
  isListening = false;

  captions.textContent = "Captions stopped.";

  updateButtons();
});

updateButtons();