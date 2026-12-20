import streamlit as st
from azure.identity import ClientSecretCredential
from azure.ai.projects import AIProjectClient

st.set_page_config(page_title="Retail Sales Agent", page_icon="📊")
st.title("Retail Sales Assistant")

@st.cache_resource
def get_openai_client():
    credential = ClientSecretCredential(
        tenant_id=st.secrets["AZURE_TENANT_ID"],
        client_id=st.secrets["AZURE_CLIENT_ID"],
        client_secret=st.secrets["AZURE_CLIENT_SECRET"],
    )
    project_client = AIProjectClient(
        endpoint=st.secrets["FOUNDRY_PROJECT_ENDPOINT"],
        credential=credential,
    )
    return project_client.get_openai_client(
        agent_name=st.secrets["FOUNDRY_AGENT_NAME"]
    )

openai_client = get_openai_client()

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Ask a question about the retail sales dataset..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Analyzing dataset..."):
            response = openai_client.responses.create(
                input=st.session_state.messages
            )
            reply = response.output_text
            st.markdown(reply)

    st.session_state.messages.append({"role": "assistant", "content": reply})
