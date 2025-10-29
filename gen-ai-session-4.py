import streamlit as st
from groq import Groq
from dotenv import load_dotenv
import os
from tokenizer_tik import TokenBucket, tokens_for_request

# Load environment variables
load_dotenv()
API_KEY = os.getenv("groq_api")

# Initialize Groq client
# client = Groq(api_key=API_KEY)

# # Streamlit UI setup
# st.set_page_config(page_title="Groq Chat App", page_icon="💬", layout="centered")
# st.title("💬 Groq LLM Chat App")

# # Initialize chat history in session state
# if "messages" not in st.session_state:
#     st.session_state.messages = []

# # Display previous messages
# for msg in st.session_state.messages:
#     with st.chat_message(msg["role"]):
#         st.markdown(msg["content"])

# # User input
# if prompt := st.chat_input("Type your message here..."):
#     # Save user message
#     st.session_state.messages.append({"role": "user", "content": prompt})

#     # Display user message
#     with st.chat_message("user"):
#         st.markdown(prompt)

#     # Stream Groq model response
#     with st.chat_message("assistant"):
#         response_placeholder = st.empty()
#         full_response = ""

#         chat_completion = client.chat.completions.create(
#             messages=st.session_state.messages,
#             model="openai/gpt-oss-120b",  # You can change the model
#             temperature=1,
#             max_tokens=2500,
#             top_p=1,
#             stream=True,
#         )

#         for chunk in chat_completion:
#             content = chunk.choices[0].delta.content or ""
#             full_response += content
#             response_placeholder.markdown(full_response)

#         # Save assistant message
#         st.session_state.messages.append({"role": "assistant", "content": full_response})




import streamlit as st
from groq import Groq
from dotenv import load_dotenv
import os
import time

TPM_LIMIT = 8_000

# -------------------------------------------------
#  Load env & initialise Groq client
# -------------------------------------------------
load_dotenv()
API_KEY = os.getenv("groq_api")
client = Groq(api_key=API_KEY)

# -------------------------------------------------
#  Token bucket (shared across all Streamlit runs)
# -------------------------------------------------
bucket = TokenBucket()          # uses the global TPM_LIMIT = 8_000

# -------------------------------------------------
#  Streamlit UI
# -------------------------------------------------
st.set_page_config(page_title="Groq Chat", page_icon="💬", layout="centered")
st.title("💬 Groq LLM Chat (OSS‑120B)")

# ---- Session state for chat history ----------------
if "messages" not in st.session_state:
    st.session_state.messages = []        # list of {"role": "...", "content": "..."}

# ---- Render existing conversation -------------------
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# -------------------------------------------------
#  Helper: trim history so the next request fits under TPM
# -------------------------------------------------
def prepare_messages(user_prompt: str, max_output: int = 800) -> list[dict]:
    """
    Returns a list of messages that is guaranteed to be under the TPM limit.
    It keeps the system prompt (if you add one later) and as many recent
    user/assistant turns as possible.
    """
    # 1️⃣ Add the new user message at the end (but don’t modify the stored list yet)
    candidate = st.session_state.messages + [{"role": "user", "content": user_prompt}]

    # 2️⃣ Estimate token usage; if it exceeds the bucket, drop older turns
    while True:
        needed = tokens_for_request(candidate, max_output)
        if needed <= TPM_LIMIT:
            break
        # Drop the *oldest* user‑assistant pair (keep at least 1 turn)
        # Find the first index after the system message (if any)
        if len(candidate) <= 2:  # cannot drop any more
            break
        # Remove the second and third items (first user‑assistant turn)
        del candidate[1:3]

    return candidate

# -------------------------------------------------
#  Main interaction block
# -------------------------------------------------
if prompt := st.chat_input("Type your message here..."):
    # ---- Show user message immediately ----
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # ---- Prepare a safe request payload ----
    MAX_OUTPUT = 2000                # how many tokens you *reserve* for the answer
    messages_to_send = prepare_messages(prompt, max_output=MAX_OUTPUT)

    # ---- Compute how many tokens this call will consume ----
    needed_tokens = tokens_for_request(messages_to_send, MAX_OUTPUT)

    # ---- Wait until bucket has room (this may be a short sleep) ----
    bucket.wait_for_capacity(needed_tokens)

    # ---- Stream response from Groq (with retry on 413) ----
    response_placeholder = st.empty()
    full_response = ""

    attempt = 0
    while True:
        attempt += 1
        try:
            chat_completion = client.chat.completions.create(
                # model="openai/gpt-oss-120b",
                model="meta-llama/llama-4-scout-17b-16e-instruct",
                messages=messages_to_send,
                temperature=1,
                max_tokens=MAX_OUTPUT,          # correct param name
                top_p=1,
                stream=True,
            )

            for chunk in chat_completion:
                # Groq streams `delta.content` for each chunk
                content = chunk.choices[0].delta.content or ""
                full_response += content
                response_placeholder.markdown(full_response)

            # Success – record consumption and break out of retry loop
            bucket.consume(needed_tokens)
            break

        except Groq.APIStatusError as exc:
            # 413 means we still exceeded the TPM bucket (maybe token estimate off)
            if exc.status_code == 413 and attempt <= 3:
                st.warning(
                    f"⚠️ Request too large (attempt {attempt}). "
                    f"Waiting 5 s and retrying with a smaller output..."
                )
                # Reduce the reserved output a bit and retry
                MAX_OUTPUT = max(100, int(MAX_OUTPUT * 0.7))
                needed_tokens = tokens_for_request(messages_to_send, MAX_OUTPUT)
                bucket.wait_for_capacity(needed_tokens)
                time.sleep(5)
                continue
            else:
                st.error(f"❌ Groq error: {exc}")
                bucket.consume(needed_tokens)   # avoid dead‑locking the bucket
                break

    # ---- Save assistant answer to session state ----
    st.session_state.messages.append({"role": "assistant", "content": full_response})