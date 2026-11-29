import os
import streamlit as st
import plotly.graph_objects as go
import random
import time

import data
import scoring

# The Gemini API key is read from .streamlit/secrets.toml or the
# GEMINI_API_KEY environment variable - see get_gemini_key() below.
# Never hardcode it in this file.

try:
    import google.genai as genai
    GENAI_AVAILABLE = True
except Exception:
    genai = None
    GENAI_AVAILABLE = False


def get_gemini_key():
    """Read the Gemini key from Streamlit secrets or the environment.

    st.secrets raises when no secrets file exists yet (fresh clone),
    so it must be guarded.
    """
    try:
        from_secrets = st.secrets.get("GEMINI_API_KEY", "")
    except Exception:
        from_secrets = ""
    return (from_secrets or os.environ.get("GEMINI_API_KEY", "")).strip()


st.set_page_config(
    page_title="MindMatch — Find your platform",
    page_icon="🧠",
    layout="centered",
    initial_sidebar_state="collapsed",
)


# --------------------------------------------------------------------------
# Design constants
# --------------------------------------------------------------------------
TRAITS = {
    "O": {"name": "Openness", "color": "#a78bfa", "icon": "🧭",
          "desc": "curiosity · imagination · love of the new"},
    "C": {"name": "Conscientiousness", "color": "#38bdf8", "icon": "🗂️",
          "desc": "structure · discipline · goal-focus"},
    "E": {"name": "Extraversion", "color": "#fb7185", "icon": "⚡",
          "desc": "energy · sociability · craving the buzz"},
    "A": {"name": "Agreeableness", "color": "#34d399", "icon": "🤝",
          "desc": "warmth · cooperation · harmony-seeking"},
    "N": {"name": "Neuroticism", "color": "#fbbf24", "icon": "🌊",
          "desc": "sensitivity · depth · emotional ebb & flow"},
}
TRAIT_ORDER = ["O", "C", "E", "A", "N"]

RESPONSE_WORDS = ["Strongly Disagree", "Disagree", "Neutral", "Agree", "Strongly Agree"]
RESPONSE_ICONS = ["😣", "🙁", "😐", "🙂", "🤩"]
RESPONSE_COLORS = ["#fb7185", "#fb923c", "#facc15", "#a3e635", "#34d399"]

PLATFORM_COLORS = {
    "TikTok": "#25f4ee",
    "LinkedIn": "#0a66c2",
    "YouTube": "#ff0033",
    "Instagram": "#e1306c",
    "X": "#9ca3af",
    "Reddit": "#ff4500",
    "Pinterest": "#e60023",
    "Facebook": "#1877f2",
}
PLATFORM_ICONS = {
    "TikTok": "🎵",
    "LinkedIn": "💼",
    "YouTube": "▶️",
    "Instagram": "📸",
    "X": "𝕏",
    "Reddit": "👽",
    "Pinterest": "📌",
    "Facebook": "👥",
}

GEMINI_MODELS = ["gemini-2.5-flash", "gemini-flash-latest", "gemini-1.5-flash"]


# --------------------------------------------------------------------------
# Session state
# --------------------------------------------------------------------------
for i in range(len(data.QUESTIONS)):
    st.session_state.setdefault(f"q{i}", 3)
    st.session_state.setdefault(f"interacted{i}", False)


# --------------------------------------------------------------------------
# State helpers
# --------------------------------------------------------------------------
def set_answer(index, value):
    st.session_state[f"q{index}"] = value
    st.session_state[f"interacted{index}"] = True


def mark_interacted(index):
    st.session_state[f"interacted{index}"] = True


def current_answers():
    return [st.session_state.get(f"q{i}", 3) for i in range(len(data.QUESTIONS))]


def answered_count():
    return sum(1 for i in range(len(data.QUESTIONS)) if st.session_state.get(f"interacted{i}", False))


def reset_all():
    for i in range(len(data.QUESTIONS)):
        st.session_state[f"q{i}"] = 3
        st.session_state[f"interacted{i}"] = False
    for key in ("profile", "ranking", "submitted"):
        st.session_state.pop(key, None)


# --------------------------------------------------------------------------
# Shell
# --------------------------------------------------------------------------
def load_css():
    try:
        with open("custom.css", encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    except FileNotFoundError:
        pass


def inject_ambience():
    st.markdown(
        '<div class="orb orb-1"></div><div class="orb orb-2"></div>'
        '<div class="orb orb-3"></div><div class="grain"></div>',
        unsafe_allow_html=True,
    )


# --------------------------------------------------------------------------
# Hero + progress
# --------------------------------------------------------------------------
def render_header():
    st.markdown(
        """
        <div class="hero">
            <div class="hero-badge">🧠 psychological matchmaking</div>
            <h1 class="hero-title">Find the platform<br>that <em>gets</em> you.</h1>
            <p class="hero-sub">
                Answer 15 quick questions about how you think, feel and scroll online —
                then watch your personality, and the social platform that fits it best, reveal themselves.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    chips = ""
    for key in TRAIT_ORDER:
        t = TRAITS[key]
        chips += (
            f'<span class="legend-chip" style="--tc:{t["color"]}">'
            f'<i class="dot"></i>{t["icon"]} {t["name"]}</span>'
        )
    st.markdown(f'<div class="legend fade-up" style="animation-delay:.15s">{chips}</div>', unsafe_allow_html=True)


def render_progress():
    answered = answered_count()
    total = len(data.QUESTIONS)
    pct = int(answered / total * 100)
    st.markdown(
        f"""
        <div class="progress-shell">
            <div class="progress-track"><div class="progress-fill" style="width:{pct}%"></div></div>
            <div class="progress-meta">
                <span>{answered} of {total} answered</span>
                <span>{pct}% complete</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# --------------------------------------------------------------------------
# Questions
# --------------------------------------------------------------------------
def render_question(index):
    q = data.QUESTIONS[index]
    key = f"q{index}"
    value = st.session_state[key]
    t = TRAITS[q["trait"]]
    word = RESPONSE_WORDS[value - 1]
    rcolor = RESPONSE_COLORS[value - 1]

    st.markdown(
        f"""
        <div class="q-card">
            <div class="q-head">
                <span class="q-num">{index + 1:02d}</span>
                <span class="q-text">{q["text"]}</span>
                <span class="trait-chip" style="--tc:{t["color"]}">{t["icon"]} {t["name"]}</span>
            </div>
            <div class="thermo">
                <div class="thermo-fill" style="width:{((value - 1) / 4) * 100:.0f}%; color:{rcolor}; background:{rcolor}"></div>
            </div>
            <div class="q-feedback">
                <span class="q-answer" style="color:{rcolor}">{RESPONSE_ICONS[value - 1]} {word}</span>
                <span class="q-value">{value}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.slider(
        label="Your response",
        min_value=1,
        max_value=5,
        step=1,
        key=key,
        label_visibility="collapsed",
        on_change=mark_interacted,
        args=(index,),
    )

    cols = st.columns(5)
    for i in range(5):
        with cols[i]:
            st.button(
                label=f"{RESPONSE_ICONS[i]} {i + 1}",
                key=f"pill{index}_{i}",
                on_click=set_answer,
                args=(index, i + 1),
                width="stretch",
                type="primary" if value == i + 1 else "secondary",
            )


def render_live_panel():
    st.markdown(
        """
        <div class="live-panel fade-up">
            <div class="lp-title">● Live mind map</div>
            <div class="lp-dot-row">
        """,
        unsafe_allow_html=True,
    )
    profile = scoring.user_score(current_answers())
    for key in TRAIT_ORDER:
        t = TRAITS[key]
        st.markdown(
            f"""
            <div class="row">
                <i style="--tc:{t["color"]}"></i>
                <span>{t["name"][:4]}.</span>
                <div class="bar"><b style="--tc:{t["color"]}; width:{profile[key]:.0f}%"></b></div>
                <span style="min-width:2ch;text-align:right;font-weight:700;color:var(--ink)">{profile[key]:.0f}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    st.markdown("</div></div>", unsafe_allow_html=True)


# --------------------------------------------------------------------------
# Charts
# --------------------------------------------------------------------------
def create_personality_chart(profile, height=360):
    traits = [TRAITS[k]["name"] for k in TRAIT_ORDER]
    values = [profile[k] for k in TRAIT_ORDER]

    fig = go.Figure(
        go.Scatterpolar(
            r=values,
            theta=traits,
            fill="toself",
            name="You",
            line=dict(color="#a78bfa", width=3),
            fillcolor="rgba(167, 139, 250, 0.25)",
            hoverinfo="r+theta",
        )
    )
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100],
                tickvals=[0, 25, 50, 75, 100],
                gridcolor="rgba(148,159,255,0.18)",
                linecolor="rgba(148,159,255,0.3)",
                tickfont=dict(color="#5c648c", size=10),
            ),
            angularaxis=dict(
                gridcolor="rgba(148,159,255,0.18)",
                linecolor="rgba(148,159,255,0.3)",
                tickfont=dict(color="#8f97bd", size=11),
            ),
            bgcolor="rgba(0,0,0,0)",
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#eef2ff",
        showlegend=False,
        margin=dict(l=40, r=40, t=30, b=30),
        height=height,
    )
    return fig


def create_platform_comparison(profile, ranking):
    top_platforms = [name for _, name in ranking[:3]]
    rows = [("You", profile)]
    rows += [(name, data.PLATFORMS[name]) for name in top_platforms]

    fig = go.Figure()
    for i, (name, p) in enumerate(rows):
        color = "#a78bfa" if i == 0 else PLATFORM_COLORS.get(name, "#6366f1")
        fig.add_trace(
            go.Scatterpolar(
                r=[p[k] for k in TRAIT_ORDER],
                theta=[TRAITS[k]["name"] for k in TRAIT_ORDER],
                fill="toself" if i == 0 else "none",
                name=name,
                line=dict(color=color, width=3 if i == 0 else 2),
                fillcolor="rgba(167, 139, 250, 0.12)" if i == 0 else "rgba(148,159,255,0.04)",
            )
        )

    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100],
                gridcolor="rgba(148,159,255,0.18)",
                linecolor="rgba(148,159,255,0.3)",
                tickfont=dict(color="#5c648c", size=10),
            ),
            angularaxis=dict(
                gridcolor="rgba(148,159,255,0.18)",
                linecolor="rgba(148,159,255,0.3)",
                tickfont=dict(color="#8f97bd", size=11),
            ),
            bgcolor="rgba(0,0,0,0)",
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#eef2ff",
        legend=dict(font=dict(color="#8f97bd"), orientation="h", yanchor="bottom", y=-0.15),
        margin=dict(l=40, r=40, t=30, b=30),
        height=440,
    )
    return fig


# --------------------------------------------------------------------------
# Results
# --------------------------------------------------------------------------
def render_confetti():
    pieces = ""
    palette = ["#a78bfa", "#38bdf8", "#fb7185", "#34d399", "#fbbf24", "#ec4899", "#6366f1"]
    for _ in range(70):
        left = random.random() * 100
        delay = random.random() * 2.2
        dur = 2.6 + random.random() * 2.6
        size = 6 + random.random() * 6
        color = random.choice(palette)
        rot = random.randint(-40, 40)
        pieces += (
            f'<i class="cpiece" style="left:{left:.1f}vw;width:{size:.0f}px;height:{size:.0f}px;'
            f'background:{color};transform:rotate({rot}deg);animation-delay:{delay:.2f}s;'
            f'animation-duration:{dur:.2f}s"></i>'
        )
    st.markdown(f'<div class="confetti">{pieces}</div>', unsafe_allow_html=True)


def render_result_hero(profile, ranking):
    top_name = ranking[0][1]
    similarity = scoring.similarity_percent(ranking[0][0], len(profile))
    arch = scoring.personality_archetype(profile)
    icon = PLATFORM_ICONS.get(top_name, "📱")

    html = f"""
    <style>
      html, body {{
        margin: 0; padding: 0;
        background: #0d1226;
        font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
        color: #eef2ff;
      }}
      .hero-result {{
        text-align: center;
        padding: 1.6rem 1rem 1.2rem;
        background:
          radial-gradient(600px 220px at 50% 0%, rgba(139, 92, 246, 0.25), transparent 65%),
          linear-gradient(180deg, #1b2447, #161e3a);
        border: 1px solid rgba(167, 139, 250, 0.35);
        border-radius: 22px;
        box-shadow: 0 24px 60px -28px rgba(124, 58, 237, 0.6);
        position: relative;
        overflow: hidden;
      }}
      .badge {{
        display: inline-flex; align-items: center; gap: 0.4rem;
        padding: 0.32rem 0.9rem; border-radius: 999px;
        background: rgba(251, 113, 133, 0.15);
        border: 1px solid rgba(251, 113, 133, 0.4);
        color: #fda4af;
        font-size: 0.74rem; font-weight: 700; letter-spacing: 0.12em;
        text-transform: uppercase; margin-bottom: 0.9rem;
      }}
      .platform {{
        font-size: 1.7rem; font-weight: 800; color: #eef2ff;
        letter-spacing: -0.01em;
      }}
      .pct {{
        font-family: Georgia, serif; font-weight: 700;
        font-size: 4.4rem; line-height: 1; margin: 0.6rem 0 0.2rem;
        background: linear-gradient(180deg, #c7d2fe, #a78bfa);
        -webkit-background-clip: text; background-clip: text;
        -webkit-text-fill-color: transparent;
      }}
      .pct .sign {{ font-size: 2rem; }}
      .label {{ color: #8f97bd; font-size: 0.82rem; letter-spacing: 0.1em; text-transform: uppercase; }}
      .arch {{ margin-top: 1.1rem; color: #eef2ff; font-size: 0.98rem; line-height: 1.6; }}
      .arch b {{ color: #a78bfa; }}
    </style>
    <div class="hero-result">
        <div class="badge">🥇 Your #1 match</div>
        <div class="platform">{icon} {top_name}</div>
        <div class="pct"><span id="pct">0</span><span class="sign">%</span></div>
        <div class="label">personality overlap</div>
        <div class="arch">You're the <b>{arch[0]}</b><br>{arch[1]}</div>
    </div>
    <script>
      (function () {{
        const el = document.getElementById('pct');
        const target = {similarity:.0f};
        const t0 = performance.now();
        function step(t) {{
          const p = Math.min(1, (t - t0) / 1500);
          const eased = 1 - Math.pow(1 - p, 3);
          el.textContent = Math.round(target * eased);
          if (p < 1) requestAnimationFrame(step);
        }}
        requestAnimationFrame(step);
      }})();
    </script>
    """
    st.iframe(html, height=340)


def render_trait_bars(profile):
    for idx, key in enumerate(TRAIT_ORDER):
        t = TRAITS[key]
        v = profile[key]
        st.markdown(
            f"""
            <div class="trait-bar">
                <div class="top">
                    <span class="name" style="--tc:{t["color"]}"><i></i>{t["icon"]} {t["name"]}</span>
                    <span class="val" style="--tc:{t["color"]}">{v:.0f}</span>
                </div>
                <div class="track">
                    <div class="fill" style="--tc:{t["color"]}; --w:{v:.1f}%; --d:{idx * 0.09}s"></div>
                </div>
                <div class="desc">{t["desc"]}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_platform_cards(ranking):
    medals = ["🥇", "🥈", "🥉"]
    for rank, (distance, name) in enumerate(ranking):
        sim = scoring.similarity_percent(distance)
        pc = PLATFORM_COLORS.get(name, "#a78bfa")
        icon = PLATFORM_ICONS.get(name, "📱")
        medal = medals[rank] if rank < 3 else f"#{rank + 1}"
        mcolor = "#34d399" if sim > 80 else "#fbbf24" if sim > 60 else "#fb7185"

        badges = ""
        for key in TRAIT_ORDER:
            t = TRAITS[key]
            badges += f'<span class="trait-badge" style="--tc:{t["color"]}">{key}: {data.PLATFORMS[name][key]}</span>'

        st.markdown(
            f"""
            <div class="platform-card fade-up" style="--pc:{pc}; animation-delay:{rank * 0.08}s">
                <div style="display:flex; align-items:flex-start; justify-content:space-between; gap:1rem;">
                    <div style="flex:1; min-width:0;">
                        <div class="pc-head">
                            <div class="pc-icon">{icon}</div>
                            <div>
                                <p class="pc-rank">{medal} match</p>
                                <h3 class="pc-name">{name}</h3>
                            </div>
                        </div>
                        <p class="pc-rationale">{data.PLATFORMS[name].get("rationale", "")}</p>
                        <div>{badges}</div>
                    </div>
                    <div class="pc-match" style="--mc:{mcolor}; --d:{rank * 0.08}s">
                        <div class="num">{sim:.0f}%</div>
                        <div class="lbl">match</div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# --------------------------------------------------------------------------
# AI insights
# --------------------------------------------------------------------------
def render_ai_insights(profile, ranking):
    st.markdown("---")
    with st.expander("✨ AI-Powered Personal Insights", expanded=False):
        st.markdown("Let a language model translate your scores into a story about why your top platform fits you.")
        needs_key = not get_gemini_key()
        if needs_key:
            st.text_input("Paste your Gemini API key", type="password", key="api_key_input")

        if st.button("🧠 Generate my insight", type="primary", width="stretch"):
            client = None
            key = get_gemini_key() or st.session_state.get("api_key_input", "").strip()

            if GENAI_AVAILABLE and key:
                try:
                    client = genai.Client(api_key=key)
                except Exception as e:
                    st.error(f"Could not connect to Gemini: {e}")

            if client is None:
                st.warning("Add a valid Gemini API key to enable AI insights.")
            else:
                with st.spinner("Writing your story…"):
                    top_name = ranking[0][1]
                    prompt = (
                        "You are a warm, playful UX research assistant.\n\n"
                        f"User Big Five scores (0–100):\n"
                        f"- Openness: {profile['O']:.1f}\n"
                        f"- Conscientiousness: {profile['C']:.1f}\n"
                        f"- Extraversion: {profile['E']:.1f}\n"
                        f"- Agreeableness: {profile['A']:.1f}\n"
                        f"- Neuroticism: {profile['N']:.1f}\n\n"
                        f"Recommended platform: {top_name}\n"
                        f"Platform reasoning: {data.PLATFORMS[top_name].get('rationale', '')}\n\n"
                        "Write 2-3 friendly sentences explaining why this platform fits this user "
                        "based on their traits. Make it engaging, insightful and slightly playful. "
                        "No markdown headers, just plain warm prose. IN PERSIAN LANGUAGE."
                    )
                    success = False
                    for model in GEMINI_MODELS:
                        try:
                            resp = client.models.generate_content(model=model, contents=prompt)
                            text = resp.text
                            success = True
                            break
                        except Exception:
                            continue
                    if success:
                        st.markdown(
                            f"""
                            <div class="insight-card pop-in">
                                <h4>💡 Why {top_name} might be perfect for you</h4>
                                <p>{text}</p>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
                    else:
                        st.error("The AI service didn't respond. Check your API key and try again.")


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------
def main():
    load_css()
    inject_ambience()
    render_header()

    render_progress()

    col1, col2 = st.columns([2, 1], gap="medium")

    with col2:
        render_live_panel()

    with col1:
        st.markdown('<div class="section-head fade-up"><h2>📝 Answer the questions</h2><div class="rule"></div></div>', unsafe_allow_html=True)
        st.markdown(
            f'<p class="section-sub">Rate each statement from 1 ({RESPONSE_WORDS[0]}) to 5 ({RESPONSE_WORDS[4]}) — tap a chip or slide.</p>',
            unsafe_allow_html=True,
        )

        with st.expander("Understanding the Big Five", expanded=False):
            for key in TRAIT_ORDER:
                t = TRAITS[key]
                st.markdown(f"**{t['icon']} {t['name']} ({key})** — {t['desc']}")

        for index in range(len(data.QUESTIONS)):
            render_question(index)
            if index < len(data.QUESTIONS) - 1:
                st.markdown("<br>", unsafe_allow_html=True)

        st.markdown("---")

        c1, c2, c3 = st.columns([1, 2, 1])
        with c2:
            if st.button("✨ Reveal my match", type="primary", width="stretch"):
                profile = scoring.user_score(current_answers())
                ranking = scoring.rank_platforms(profile)
                st.session_state["profile"] = profile
                st.session_state["ranking"] = ranking
                st.session_state["submitted"] = True
                time.sleep(0.5)

        c1, c2, c3 = st.columns([1, 2, 1])
        with c2:
            if st.button("↺ Reset answers", width="stretch"):
                reset_all()

    if st.session_state.get("submitted", False):
        profile = st.session_state["profile"]
        ranking = st.session_state["ranking"]

        render_confetti()

        st.markdown('<div class="section-head fade-up"><h2>🎯 Your results</h2><div class="rule"></div></div>', unsafe_allow_html=True)
        st.success("Analysis complete — here's how your mind maps to the media.")

        render_result_hero(profile, ranking)

        colA, colB = st.columns([1, 1], gap="medium")
        with colA:
            st.markdown("#### 🧬 Your personality")
            render_trait_bars(profile)
        with colB:
            st.markdown("#### 📈 Personality radar")
            st.plotly_chart(create_personality_chart(profile), width="stretch")

        st.markdown("---")
        st.markdown('<div class="section-head"><h2>🏆 Your platform matches</h2><div class="rule"></div></div>', unsafe_allow_html=True)
        st.markdown(
            '<p class="section-sub">Ranked by Euclidean distance between your Big Five profile and each platform’s profile.</p>',
            unsafe_allow_html=True,
        )
        render_platform_cards(ranking)

        st.markdown("---")
        st.markdown("#### 📊 You vs. your top matches")
        st.plotly_chart(create_platform_comparison(profile, ranking), width="stretch")

        render_ai_insights(profile, ranking)

        c1, c2, c3 = st.columns([1, 2, 1])
        with c2:
            if st.button("↺ Retake the test", width="stretch"):
                reset_all()

    st.markdown(
        '<div class="footer">MindMatch · a personality lens on social media · 🧠 built on the Big Five</div>',
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
