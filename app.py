import streamlit as st
import requests

st.set_page_config(page_title="ChatAI", page_icon="✨")
st.title("ChatAI")

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

user_input = st.chat_input("Type your message...")

if user_input:
    # USER MESSAGE
    st.session_state.messages.append(
        {"role": "user", "content": user_input}
    )

    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        placeholder = st.empty()
        full_response = ""

        try:
            # Send request with proper headers and timeout
            response = requests.post(
                "http://localhost:8000/chat-stream",
                json={"message": user_input},
                headers={"Accept": "text/event-stream"},
                stream=True,
                timeout=30  # Add timeout to prevent hanging
            )

            # Check response status
            if response.status_code != 200:
                placeholder.markdown(f"Error: {response.status_code}")
                st.session_state.messages.append(
                    {"role": "assistant", "content": f"Error: {response.status_code}"}
                )
                st.stop()

            # Read the stream line by line (more reliable)
            for line in response.iter_lines():
                if line:
                    try:
                        # Try to decode the line
                        text = line.decode('utf-8')
                        # Remove SSE formatting if present
                        if text.startswith('data: '):
                            text = text[6:]
                        full_response += text
                        placeholder.markdown(full_response)
                    except UnicodeDecodeError:
                        # If not UTF-8, try a different approach
                        try:
                            text = str(line)
                            full_response += text
                            placeholder.markdown(full_response)
                        except:
                            continue

        except requests.exceptions.RequestException as e:
            placeholder.markdown(f"Connection error: {str(e)}")
            st.session_state.messages.append(
                {"role": "assistant", "content": f"Connection error: {str(e)}"}
            )
            st.stop()
        except Exception as e:
            placeholder.markdown(f"Error: {str(e)}")
            st.session_state.messages.append(
                {"role": "assistant", "content": f"Error: {str(e)}"}
            )
            st.stop()

        # Only add to messages if we got a successful response
        if full_response:
            st.session_state.messages.append(
                {"role": "assistant", "content": full_response}
            )