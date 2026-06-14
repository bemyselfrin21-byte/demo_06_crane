import os
import streamlit as st
from anthropic import Anthropic
from system_prompt import SYSTEM_PROMPT

env_path = os.path.join(os.path.dirname(__file__), ".env")
if os.path.exists(env_path):
    with open(env_path, "r", encoding="utf-8-sig") as f:
        for line in f:
            line = line.strip()
            if "=" in line and not line.startswith("#"):
                key, val = line.split("=", 1)
                os.environ[key.strip()] = val.strip()

api_key = os.environ.get("ANTHROPIC_API_KEY", "")

st.set_page_config(page_title="山田クレーン株式会社", page_icon="🏗️", layout="centered")

st.title("🏗️ 山田クレーン株式会社")
st.caption("AIアシスタント｜作業依頼・見積もりのご案内")

with st.sidebar:
    st.markdown("### 📞 お問い合わせ")
    st.markdown("**電話：** 03-XXXX-XXXX")
    st.markdown("**メール：** info@yamada-crane.jp")
    st.markdown("**営業時間：** 平日 8:00〜17:00")
    st.markdown("🚨 **緊急対応：24時間受付**")
    st.divider()
    st.markdown("### 🏗️ 保有機材")
    st.markdown("""
- ラフタークレーン 25〜100t
- オールテレーンクレーン 200〜350t
- トラッククレーン 16〜25t
- 高所作業車 12〜22m
    """)
    st.markdown("### 🗺️ 対応エリア")
    st.markdown("東京・神奈川・埼玉・千葉・茨城")
    st.divider()
    if st.button("会話をリセット", type="secondary"):
        st.session_state.messages = []
        st.rerun()

if not api_key:
    st.error("APIキーが設定されていません。")
    st.stop()

if "messages" not in st.session_state:
    st.session_state.messages = []

if not st.session_state.messages:
    welcome = """こんにちは！山田クレーン株式会社のAIアシスタントです🏗️

クレーン作業・重機作業に関するご質問にお答えします。

**よくあるご相談：**
- 「鉄骨の吊り上げ作業をお願いしたい」
- 「大型機械の搬入・搬出をしたい」
- 「見積もりを依頼したい」
- 「当日・緊急対応は可能？」

**見積もりは無料です。**お気軽にどうぞ！"""
    st.chat_message("assistant").markdown(welcome)

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("ご質問をどうぞ..."):
    with st.chat_message("user"):
        st.markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    try:
        client = Anthropic(api_key=api_key)
        with st.chat_message("assistant"):
            with st.spinner("回答を準備中..."):
                response = client.messages.create(
                    model="claude-sonnet-4-6",
                    max_tokens=1024,
                    system=SYSTEM_PROMPT,
                    messages=st.session_state.messages
                )
                reply = response.content[0].text
                st.markdown(reply)
        st.session_state.messages.append({"role": "assistant", "content": reply})
    except Exception as e:
        st.error(f"エラー: {str(e)}")
