import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go

# 1. ページ設定
st.set_page_config(page_title="産業連関シミュレーター", layout="wide")
st.title("📊 産業連関分析・可視化シミュレーター")
st.write("各産業への需要を変化させて、経済全体への波及効果をシミュレーションします。")

# 2. サンプルデータの定義 (3部門モデル)
# 投入係数行列 A (列が購入者、行が販売者)
sectors = ['農業', '工業', 'サービス業']
A = np.array([
    [0.1, 0.2, 0.1], # 農業への投入
    [0.2, 0.3, 0.1], # 工業への投入
    [0.1, 0.1, 0.2]  # サービスへの投入
])

# 初期生産額 (X) と 初期需要 (f)
initial_f = np.array([100, 200, 150])
E = np.identity(len(sectors))
# 逆行列 (I-A)^-1
L = np.linalg.inv(E - A)
initial_X = L @ initial_f

# 3. サイドバー: 需要の操作
st.sidebar.header("需要の調整 (Δf)")
delta_f = []
for i, sector in enumerate(sectors):
    val = st.sidebar.slider(f"{sector} の需要変化", -100, 100, 0, step=10)
    delta_f.append(val)

# 4. 計算実行
new_f = initial_f + np.array(delta_f)
new_X = L @ new_f
diff_X = new_X - initial_X

# 5. 可視化 (Plotly)
col1, col2 = st.columns(2)

with col1:
    st.subheader("生産額の変化")
    fig = go.Figure()
    # 元の生産額
    fig.add_trace(go.Bar(name='元の生産額', x=initial_X, y=sectors, orientation='h'))
    # 変化後の生産額
    fig.add_trace(go.Bar(name='変化後の生産額', x=new_X, y=sectors, orientation='h'))
    fig.update_layout(barmode='group', xaxis_title="生産額 (単位: 億円)", yaxis=dict(autorange="reversed"))
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("経済波及効果の要約")
    total_impact = sum(diff_X)
    st.metric("総生産誘発額", f"{sum(new_X):.1f} 億円", f"{total_impact:.1f} 億円")
    
    # 部門別の増分データフレーム
    impact_df = pd.DataFrame({
        '部門': sectors,
        '増分': diff_X
    })
    st.table(impact_df)

# 6. 解説
st.info("""
**分析のポイント:**
- スライダーを動かすと、直接的な需要だけでなく、中間投入を通じた他部門への波及計算がリアルタイムで行われます。
- 現在の計算式: $\Delta x = (I - A)^{{-1}} \Delta f$
""")