import { useEffect, useState } from "react";

function App() {
  const [backendStatus, setBackendStatus] = useState("Checking...");
  const [isListening, setIsListening] = useState(false);
  const [language, setLanguage] = useState("English");
  const [caption, setCaption] = useState(
    "Your captions will appear here."
  );

  useEffect(() => {
    fetch("http://127.0.0.1:8000/health")
      .then((response) => {
        if (!response.ok) {
          throw new Error("Backend unavailable");
        }
        return response.json();
      })
      .then((data) => {
        if (data.status === "ok") {
          setBackendStatus("Connected");
        } else {
          setBackendStatus("Unexpected backend response");
        }
      })
      .catch(() => {
        setBackendStatus("Disconnected");
      });
  }, []);

  const startCaptions = () => {
    setIsListening(true);
    setCaption(
      "Welcome to today's lecture. Today we are learning about Artificial Intelligence."
    );
  };

  const stopCaptions = () => {
    setIsListening(false);
    setCaption("Captions stopped.");
  };

  return (
    <main
      style={{
        maxWidth: "800px",
        margin: "50px auto",
        padding: "30px",
        fontFamily: "Arial, sans-serif",
        textAlign: "center",
      }}
    >
      <h1>🎓 Real-Time Lecture Accessibility Assistant</h1>

      <p>
        Backend Status: <strong>{backendStatus}</strong>
      </p>

      <hr />

      <h2>Live Lecture Captions</h2>

      <label htmlFor="language">Select Language: </label>

      <select
        id="language"
        value={language}
        onChange={(event) => setLanguage(event.target.value)}
      >
        <option value="English">English</option>
        <option value="Hindi">Hindi</option>
        <option value="Marathi">Marathi</option>
      </select>

      <div
        aria-live="polite"
        style={{
          marginTop: "30px",
          padding: "25px",
          backgroundColor: "#202938",
          color: "#ffffff",
          borderRadius: "12px",
          minHeight: "100px",
          fontSize: "20px",
          lineHeight: "1.6",
        }}
      >
        {caption}
      </div>

      <div style={{ marginTop: "25px" }}>
        <button
          onClick={startCaptions}
          disabled={isListening}
          style={{ padding: "12px 20px", marginRight: "10px" }}
        >
          🎤 Start Captions
        </button>

        <button
          onClick={stopCaptions}
          disabled={!isListening}
          style={{ padding: "12px 20px" }}
        >
          ⏹ Stop Captions
        </button>
      </div>

      <p>
        Status: <strong>{isListening ? "Demo running" : "Idle"}</strong>
      </p>

      <p style={{ fontSize: "14px" }}>
        Demo mode: No microphone or browser audio is being captured.
        Language selection will be connected to translation later.
      </p>
    </main>
  );
}

export default App;