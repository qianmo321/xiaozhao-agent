import streamlit as st
import uuid
import time
# 从我们刚刚跑通的后端文件中导入核心接口
from agent_core import get_agent_response

# ==========================================
# 1. 页面整体配置与样式
# ==========================================
st.set_page_config(
    page_title="小招学长 | 大学生理财陪伴",
    page_icon="💰",
    layout="centered"
)

st.title("💰 小招学长 | 大学生理财陪伴搭子")
st.caption("“别问，问就是不买立省100%。” —— 你的反冲动消费保镖兼理财外挂。")
st.divider()  # 一条分割线

# ==========================================
# 2. 初始化会话状态 (Session State)
# ==========================================
# 为每个打开网页的用户生成一个独立的 ID，防止不同人的对话串线
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

# 初始化聊天记录（带上学长的开场白）
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant",
         "content": "哟，学弟/学妹，生活费到账了？还是又看上什么‘智商税’想让我帮你把把关？直接发给我看看！"}
    ]

# ==========================================
# 3. 渲染历史聊天记录
# ==========================================
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# ==========================================
# 4. 核心交互区：处理用户输入并调用后端大模型
# ==========================================
# 监听用户底部的输入框
if prompt := st.chat_input("输入你想买啥、兼职困惑或理财问题... (例如：耳机1500，我生活费1500，能分期吗？)"):

    # 第一步：把用户的话显示在界面上，并存入历史记录
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # 第二步：显示学长的回复加载动画，并调用 agent_core.py
    with st.chat_message("assistant"):
        message_placeholder = st.empty()  # 创建一个占位符，用于之后的流式/打字机效果展示

        # 加上可爱的加载提示词
        with st.spinner("学长正在疯狂敲键盘/翻看防骗指南..."):
            try:
                # 调用后端的 LangGraph Agent 接口
                response = get_agent_response(prompt, st.session_state.session_id)
            except Exception as e:
                response = f"⚠️ 学长的大脑暂时短路了（网络异常或接口报错），报错信息：{str(e)}"

        # 第三步：为了让交互更像真人，我们做一个简单的“打字机”展示效果
        full_response = ""
        # 模拟每次吐出几个字
        for chunk in response.split(" "):
            full_response += chunk + " "
            time.sleep(0.05)  # 极短的停顿
            message_placeholder.markdown(full_response + "▌")  # 闪烁的光标

        # 打印最终完整的回复，去掉光标
        message_placeholder.markdown(full_response)

    # 第四步：把学长的回复存入历史记录，形成上下文闭环
    st.session_state.messages.append({"role": "assistant", "content": response})