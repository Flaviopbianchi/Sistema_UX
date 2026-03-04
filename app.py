"""
Dashboard de UX — Microsoft Clarity
Execute com: streamlit run app.py
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

from clarity_client import ClarityClient, get_demo_data, fetch_dashboard_data

# ------------------------------------------------------------------
# Configuração da página
# ------------------------------------------------------------------
st.set_page_config(
    page_title="Clarity UX Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ------------------------------------------------------------------
# CSS customizado
# ------------------------------------------------------------------
st.markdown(
    """
    <style>
    .metric-card {
        background: #1e1e2e;
        border-radius: 12px;
        padding: 1rem 1.2rem;
        border-left: 4px solid #7c3aed;
    }
    .metric-card-warn {
        border-left-color: #f59e0b;
    }
    .metric-card-danger {
        border-left-color: #ef4444;
    }
    .section-title {
        font-size: 1.1rem;
        font-weight: 600;
        color: #a5b4fc;
        margin-bottom: 0.5rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------
# Sidebar — configuração
# ------------------------------------------------------------------
with st.sidebar:
    st.title("⚙️ Configuração")

    st.markdown("**Credenciais do Clarity**")
    project_id = st.text_input(
        "Project ID",
        value="",
        placeholder="ex: abc123xyz",
        help="Encontre em clarity.microsoft.com > Seu Projeto > Settings",
    )
    api_token = st.text_input(
        "Bearer Token",
        value="",
        type="password",
        placeholder="eyJ...",
        help="Token gerado via Azure AD. Veja README para instruções.",
    )

    st.divider()

    days = st.selectbox(
        "Período",
        options=[7, 14, 30, 60, 90],
        index=2,
        format_func=lambda d: f"Últimos {d} dias",
    )

    use_demo = not (project_id and api_token)

    if use_demo:
        st.info(
            "**Modo demonstração**\n\n"
            "Preencha o Project ID e o Token acima para conectar ao seu projeto real.",
            icon="ℹ️",
        )
    else:
        st.success("Credenciais configuradas!", icon="✅")

    refresh = st.button("🔄 Atualizar dados", use_container_width=True)

    st.divider()
    st.markdown(
        "📖 [Como obter o Token](https://learn.microsoft.com/en-us/clarity/clarity-api#authentication)"
    )

# ------------------------------------------------------------------
# Carregamento de dados
# ------------------------------------------------------------------
@st.cache_data(ttl=300, show_spinner="Carregando dados do Clarity...")
def load_data(proj_id: str, token: str, n_days: int, _demo: bool):
    if _demo:
        return get_demo_data(days=n_days), None

    try:
        client = ClarityClient(project_id=proj_id, api_token=token)
        data = fetch_dashboard_data(client, days=n_days)
        return data, None
    except Exception as e:
        return get_demo_data(days=n_days), str(e)


if refresh:
    st.cache_data.clear()

data, error = load_data(project_id, api_token, days, use_demo)

if error:
    st.error(f"Erro ao conectar na API do Clarity: `{error}`\n\nExibindo dados de demonstração.")

# ------------------------------------------------------------------
# Header
# ------------------------------------------------------------------
col_title, col_badge = st.columns([5, 1])
with col_title:
    st.title("📊 Clarity UX Dashboard")
    st.caption(f"{data['project_name']} · {data['period_label']}")
with col_badge:
    if use_demo:
        st.markdown(
            "<br><span style='background:#f59e0b;color:#000;padding:4px 10px;border-radius:20px;font-size:0.75rem;font-weight:600'>DEMO</span>",
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            "<br><span style='background:#10b981;color:#fff;padding:4px 10px;border-radius:20px;font-size:0.75rem;font-weight:600'>AO VIVO</span>",
            unsafe_allow_html=True,
        )

st.divider()

# ------------------------------------------------------------------
# KPIs principais
# ------------------------------------------------------------------
ov = data["overview"]

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("Sessões totais", f"{ov['total_sessions']:,}", help="Número de sessões no período")
col2.metric("Usuários únicos", f"{ov['total_users']:,}", help="Usuários únicos no período")
col3.metric("Pageviews", f"{ov['total_pageviews']:,}", help="Total de visualizações de página")
col4.metric("Taxa de rejeição", f"{ov['bounce_rate']:.1f}%", help="Bounce rate médio")
col5.metric(
    "Duração média",
    f"{int(ov['avg_session_duration'] // 60)}m {int(ov['avg_session_duration'] % 60)}s",
    help="Tempo médio por sessão",
)

st.divider()

# ------------------------------------------------------------------
# Linha 2: Tendência diária + Devices
# ------------------------------------------------------------------
col_trend, col_device = st.columns([3, 1])

with col_trend:
    st.markdown('<p class="section-title">Tendência de Sessões e Usuários</p>', unsafe_allow_html=True)

    df_daily = data["daily"]
    if not df_daily.empty and "date" in df_daily.columns:
        fig_trend = go.Figure()
        fig_trend.add_trace(
            go.Scatter(
                x=df_daily["date"],
                y=df_daily["sessions"],
                name="Sessões",
                line=dict(color="#7c3aed", width=2),
                fill="tozeroy",
                fillcolor="rgba(124,58,237,0.08)",
            )
        )
        if "users" in df_daily.columns:
            fig_trend.add_trace(
                go.Scatter(
                    x=df_daily["date"],
                    y=df_daily["users"],
                    name="Usuários",
                    line=dict(color="#10b981", width=2),
                )
            )
        fig_trend.update_layout(
            height=280,
            margin=dict(l=0, r=0, t=10, b=0),
            legend=dict(orientation="h", yanchor="bottom", y=1.02),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(gridcolor="#2d2d3f"),
            yaxis=dict(gridcolor="#2d2d3f"),
        )
        st.plotly_chart(fig_trend, use_container_width=True)
    else:
        st.info("Dados de tendência não disponíveis.")

with col_device:
    st.markdown('<p class="section-title">Dispositivos</p>', unsafe_allow_html=True)

    df_dev = data["devices"]
    if not df_dev.empty:
        label_col = "device" if "device" in df_dev.columns else df_dev.columns[0]
        val_col = "sessions" if "sessions" in df_dev.columns else df_dev.columns[1]

        fig_pie = px.pie(
            df_dev,
            names=label_col,
            values=val_col,
            color_discrete_sequence=["#7c3aed", "#10b981", "#f59e0b"],
            hole=0.5,
        )
        fig_pie.update_layout(
            height=280,
            margin=dict(l=0, r=0, t=10, b=0),
            showlegend=True,
            legend=dict(orientation="h", yanchor="bottom", y=-0.2),
            paper_bgcolor="rgba(0,0,0,0)",
        )
        fig_pie.update_traces(textposition="inside", textinfo="percent")
        st.plotly_chart(fig_pie, use_container_width=True)

# ------------------------------------------------------------------
# Linha 3: Insights de comportamento + Bounce rate diário
# ------------------------------------------------------------------
col_ux, col_bounce = st.columns([1, 2])

with col_ux:
    st.markdown('<p class="section-title">Indicadores de Comportamento</p>', unsafe_allow_html=True)

    def pct_of(value, total):
        return f"{(value / total * 100):.1f}%" if total else "—"

    total = ov["total_sessions"] or 1

    metrics_ux = [
        ("🖱️ Rage Clicks", ov["rage_clicks"], "metric-card metric-card-warn"),
        ("💀 Dead Clicks", ov["dead_clicks"], "metric-card metric-card-warn"),
        ("⚠️ Erros JS", ov["js_errors"], "metric-card metric-card-danger"),
        ("📜 Scroll Depth médio", f"{ov['avg_scroll_depth']:.1f}%", "metric-card"),
    ]

    for label, value, css in metrics_ux:
        display = (
            f"{value:,} ({pct_of(value, total)} das sessões)"
            if isinstance(value, (int, float)) and "%" not in str(value)
            else str(value)
        )
        st.markdown(
            f'<div class="{css}"><b>{label}</b><br><span style="font-size:1.1rem">{display}</span></div><br>',
            unsafe_allow_html=True,
        )

with col_bounce:
    st.markdown('<p class="section-title">Bounce Rate & Scroll Depth por Dia</p>', unsafe_allow_html=True)

    df_daily = data["daily"]
    if not df_daily.empty and "bounce_rate" in df_daily.columns:
        fig_bounce = go.Figure()
        fig_bounce.add_trace(
            go.Bar(
                x=df_daily["date"],
                y=df_daily["bounce_rate"],
                name="Bounce Rate (%)",
                marker_color="#ef4444",
                opacity=0.7,
                yaxis="y",
            )
        )
        if "scroll_depth" in df_daily.columns:
            fig_bounce.add_trace(
                go.Scatter(
                    x=df_daily["date"],
                    y=df_daily["scroll_depth"],
                    name="Scroll Depth (%)",
                    line=dict(color="#f59e0b", width=2),
                    yaxis="y2",
                )
            )
        fig_bounce.update_layout(
            height=280,
            margin=dict(l=0, r=0, t=10, b=0),
            legend=dict(orientation="h", yanchor="bottom", y=1.02),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(gridcolor="#2d2d3f"),
            yaxis=dict(title="Bounce Rate (%)", gridcolor="#2d2d3f"),
            yaxis2=dict(title="Scroll Depth (%)", overlaying="y", side="right"),
        )
        st.plotly_chart(fig_bounce, use_container_width=True)

st.divider()

# ------------------------------------------------------------------
# Linha 4: Top páginas + Navegadores
# ------------------------------------------------------------------
col_pages, col_browsers = st.columns([3, 2])

with col_pages:
    st.markdown('<p class="section-title">Top Páginas por Sessões</p>', unsafe_allow_html=True)

    df_pages = data["pages"]
    if not df_pages.empty:
        page_col = "page" if "page" in df_pages.columns else df_pages.columns[0]
        sess_col = "sessions" if "sessions" in df_pages.columns else df_pages.columns[1]

        df_top = df_pages.sort_values(sess_col, ascending=True).tail(10)

        fig_pages = px.bar(
            df_top,
            x=sess_col,
            y=page_col,
            orientation="h",
            color=sess_col,
            color_continuous_scale=["#4c1d95", "#7c3aed", "#a78bfa"],
            text=sess_col,
        )
        fig_pages.update_traces(texttemplate="%{text:,}", textposition="outside")
        fig_pages.update_layout(
            height=320,
            margin=dict(l=0, r=80, t=10, b=0),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(gridcolor="#2d2d3f"),
            yaxis=dict(gridcolor="#2d2d3f"),
            coloraxis_showscale=False,
        )
        st.plotly_chart(fig_pages, use_container_width=True)
    else:
        st.info("Dados de páginas não disponíveis.")

with col_browsers:
    st.markdown('<p class="section-title">Navegadores</p>', unsafe_allow_html=True)

    df_browsers = data["browsers"]
    if not df_browsers.empty:
        br_col = "browser" if "browser" in df_browsers.columns else df_browsers.columns[0]
        val_col = "sessions" if "sessions" in df_browsers.columns else df_browsers.columns[1]

        fig_br = px.bar(
            df_browsers.sort_values(val_col, ascending=False),
            x=br_col,
            y=val_col,
            color=br_col,
            color_discrete_sequence=["#7c3aed", "#10b981", "#f59e0b", "#ef4444", "#6b7280"],
            text=val_col,
        )
        fig_br.update_traces(texttemplate="%{text:,}", textposition="outside")
        fig_br.update_layout(
            height=320,
            margin=dict(l=0, r=0, t=10, b=30),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            showlegend=False,
            xaxis=dict(gridcolor="#2d2d3f"),
            yaxis=dict(gridcolor="#2d2d3f"),
        )
        st.plotly_chart(fig_br, use_container_width=True)
    else:
        st.info("Dados de navegadores não disponíveis.")

# ------------------------------------------------------------------
# Tabela detalhada de páginas
# ------------------------------------------------------------------
st.divider()
st.markdown('<p class="section-title">Detalhes por Página</p>', unsafe_allow_html=True)

df_pages = data["pages"]
if not df_pages.empty and len(df_pages.columns) >= 2:
    col_rename = {}
    if "page" in df_pages.columns:
        col_rename["page"] = "Página"
    if "sessions" in df_pages.columns:
        col_rename["sessions"] = "Sessões"
    if "bounce_rate" in df_pages.columns:
        col_rename["bounce_rate"] = "Bounce Rate (%)"
    if "avg_duration" in df_pages.columns:
        col_rename["avg_duration"] = "Duração Média (s)"

    df_display = df_pages.rename(columns=col_rename).sort_values(
        "Sessões" if "Sessões" in col_rename.values() else df_pages.columns[1],
        ascending=False,
    )
    st.dataframe(df_display, use_container_width=True, hide_index=True)

# ------------------------------------------------------------------
# Rodapé
# ------------------------------------------------------------------
st.divider()
st.caption(
    "Dados fornecidos pelo Microsoft Clarity · "
    "Dashboard construído com Streamlit & Plotly · "
    "Sistema UX"
)
