import { useEffect, useState } from "react";
import ReactMarkdown from "react-markdown";

function App() {

  // Load saved chat from browser local storage, or start with an empty chat if none exists
  const [messages, setMessages] = useState(() => {
  try {
    const savedMessages = JSON.parse(
      localStorage.getItem("medi-help-messages") || "[]"
    );
    return Array.isArray(savedMessages) ? savedMessages : [];
  } catch {
    return [];
  }
});

// Keep the chat saved in browser local storage so it persists across page reloads and remove it if the chat is cleared
useEffect(() => {
  if (messages.length === 0) {
    localStorage.removeItem("medi-help-messages");
    return;
  }

  localStorage.setItem("medi-help-messages", JSON.stringify(messages));
}, [messages]);

// Clear the chat and reset the input and error states
function clearChat() {
  setMessages([]);
  setInput("");
  setError("");
}
// Current text input, loading state, and error state
  const [input, setInput] = useState("");
  // Tracks whether a request to the backend is in progress to prevent multiple simultaneous requests
  const [isLoading, setIsLoading] = useState(false);
  // Holds any error messages
  const [error, setError] = useState("");

// Send user to backend  and add reply to the chat
  async function handleSubmit(event) {
  event.preventDefault();

  const userText = input.trim();
  if (!userText || isLoading) return;

  const history = messages.slice(-8);

  setMessages((currentMessages) => [
    ...currentMessages,
    { role: "user", content: userText },
  ]);
  setInput("");
  setError("");
  setIsLoading(true);

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        message: userText,
        history,
      }),
    });

    const contentType = response.headers.get("content-type") || "";
    const responseBody = contentType.includes("application/json")
      ? await response.json()
      : await response.text();

    if (!response.ok) {
      const detail = typeof responseBody === "object" && responseBody !== null
        ? responseBody.detail
        : responseBody;
      throw new Error(detail || `Medi-Help could not respond (HTTP ${response.status}).`);
    }

    const data = responseBody;

    if (typeof data.reply !== "string" || !data.reply.trim()) {
      throw new Error("Medi-Help returned an empty response. Please try again.");
    }

    setMessages((currentMessages) => [
      ...currentMessages,
      { role: "assistant", content: data.reply },
    ]);
  } catch (error) {
    setError(error.message || "Could not connect to Medi-Help. Please try again.");
  } finally {
    setIsLoading(false);
  }
}

  return (
    <main className="min-h-screen bg-gradient-to-br from-sky-50 via-white to-rose-50 p-4 text-slate-900 sm:p-8">
  <div className="mx-auto flex min-h-[calc(100vh-4rem)] max-w-4xl flex-col gap-5">
    <header className="rounded-3xl bg-white p-6 shadow-sm ring-1 ring-slate-200">
      <div className="flex items-center gap-4">
        <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-rose-100 text-3xl" aria-hidden="true">
          💗
        </div>
        <div>
          <h1 className="text-3xl font-bold text-slate-900">Medi-Help</h1>
          <p className="text-sm font-medium text-teal-700">AI symptom assistant</p>
        </div>
      </div>

      <p className="mt-4 leading-6 text-slate-700">
        I can help you think through possible explanations, basic self-care,
        and when to contact a medical professional. This AI may be inaccurate
        and does not provide a diagnosis or medical advice. If you have severe
        or rapidly worsening symptoms, seek medical help promptly.
      </p>
      {messages.length > 0 && (
      <button
        type="button"
        onClick={clearChat}
        disabled={isLoading}
        className="mt-3 rounded-lg border border-slate-300 px-3 py-2 text-sm font-medium hover:bg-slate-100 disabled:opacity-50"
      >
    Clear chat
  </button>
)}
    </header>

    <section className="flex flex-1 flex-col overflow-hidden rounded-3xl bg-white shadow-sm ring-1 ring-slate-200" aria-label="Medi-Help chat">
      <div className="min-h-0 flex-1 space-y-4 overflow-y-auto p-5" aria-live="polite">
        {messages.length === 0 && (
          <div className="max-w-[85%] rounded-2xl bg-teal-50 p-4 leading-6 text-slate-700">
            Welcome. Tell me the symptoms you are currently experiencing, and I will try to help you find trusted information.
          </div>
        )}

        {messages.map((chatMessage, index) => (
          <div
            key={`${chatMessage.role}-${index}`}
            className={`flex ${
              chatMessage.role === "user" ? "justify-end" : "justify-start"
            }`}
          >
            <div
              className={`max-w-[90%] rounded-2xl p-4 leading-6 ${
                chatMessage.role === "user"
                  ? "bg-sky-700 text-white"
                  : "bg-slate-100 text-slate-800"
              }`}
            >
              {chatMessage.role === "assistant" ? (
                <ReactMarkdown
                  components={{
                    a: ({ node, ...props }) => (
                      <a
                        {...props}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="font-medium text-teal-800 underline underline-offset-2"
                      />
                    ),
                  }}
                >
                  {chatMessage.content}
                </ReactMarkdown>
              ) : (
                chatMessage.content
              )}
            </div>
          </div>
        ))}

        {isLoading && (
          <div className="max-w-[85%] rounded-2xl bg-teal-50 p-4 text-slate-700">
            Message received. Checking now…
          </div>
        )}
      </div>

      <div className="border-t border-slate-200 p-4 sm:p-5">
        {error && (
          <p className="mb-3 rounded-xl bg-rose-50 p-3 text-sm text-rose-800" role="alert">
            {error}
          </p>
        )}

        <form onSubmit={handleSubmit} className="space-y-3">
          <label htmlFor="symptom-input" className="block font-semibold">
            What can I help you with today?
          </label>

          <textarea
            id="symptom-input"
            value={input}
            onChange={(event) => setInput(event.target.value)}
            placeholder="Describe your symptoms..."
            rows={3}
            maxLength={2000}
            disabled={isLoading}
            className="w-full resize-y rounded-xl border border-slate-300 p-3 outline-none focus:border-teal-600 focus:ring-2 focus:ring-teal-100 disabled:bg-slate-100"
          />

          <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
            <p className="text-sm text-slate-500">
              Please don’t include your name or other identifying details.
            </p>
            <button
              type="submit"
              disabled={isLoading || !input.trim()}
              className="rounded-xl bg-teal-700 px-5 py-3 font-semibold text-white hover:bg-teal-800 disabled:cursor-not-allowed disabled:opacity-50"
            >
              {isLoading ? "Checking…" : "Send"}
            </button>
          </div>
        </form>
      </div>
    </section>
  </div>
</main>
  )
}

export default App
