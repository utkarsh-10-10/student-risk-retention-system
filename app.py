import requests
import streamlit as st

st.set_page_config(
    page_title="Student Risk Dashboard", page_icon="🎓", layout="centered"
)

st.title("🎓 Student Risk & Retention Dashboard")
st.write(
    "Enter student behavioral metrics in the sidebar to evaluate dropout risk "
    "and generate a personalized intervention plan in real-time."
)

# Sidebar Student Inputs
st.sidebar.header("Student Inputs")
total_clicks = st.sidebar.slider("Total LMS Clicks", 0, 500, 200)
assignments_late = st.sidebar.slider("Late Assignments", 0, 10, 1)
avg_score = st.sidebar.slider("Average Score (%)", 0, 100, 75)

if st.sidebar.button("Analyze Student"):
    payload = {
        "total_clicks": float(total_clicks),
        "assignments_late": float(assignments_late),
        "avg_score": float(avg_score),
    }

    try:
        # Call the unified /feedback endpoint on the FastAPI backend
        response = requests.post(
            "http://127.0.0.1:8000/feedback", json=payload, timeout=5
        )
        response.raise_for_status()
        data = response.json()

        risk_score = data["risk_probability"] * 100
        impacts = data["impacts"]

        # 1. Risk Score & Status Alert
        st.divider()
        col1, col2 = st.columns([1, 2])
        with col1:
            st.metric(label="Dropout Risk Score", value=f"{risk_score:.1f}%")
        with col2:
            if risk_score >= 60:
                st.error("🚨 HIGH RISK: Immediate intervention recommended.")
            elif risk_score >= 30:
                st.warning("⚠️ MEDIUM RISK: Monitor student closely.")
            else:
                st.success("✅ LOW RISK: Student is currently on track.")

        st.info(f"**Primary Risk Driver:** {data['primary_driver']}")

        # 2. Attribution Bar Chart (Pure HTML/CSS - immune to Windows Smart App Control)
        st.subheader("Risk Drivers (Attribution Analysis)")
        st.caption(
            "Red (positive) bars push the student toward dropping out. "
            "Green (negative) bars push them toward passing."
        )

        label_map = {
            "total_clicks": "Total LMS Clicks",
            "assignments_late": "Late Assignments",
            "avg_score": "Average Score (%)",
        }

        max_abs = max([abs(v) for v in impacts.values()] + [1.0])
        chart_parts = ['<div style="padding: 12px 0;">']

        for key, val in impacts.items():
            label = label_map.get(key, key)
            pct = min(100, int((abs(val) / max_abs) * 100))
            is_risk = val > 0
            val_color = "#ef4444" if is_risk else "#22c55e"
            sign = "+" if val > 0 else ""

            if is_risk:
                left_bar = ""
                right_bar = (
                    f'<div style="width:{pct}%; height:18px; background:#ef4444; '
                    f'border-radius:0 4px 4px 0;"></div>'
                )
            elif val < 0:
                left_bar = (
                    f'<div style="width:{pct}%; height:18px; background:#22c55e; '
                    f'border-radius:4px 0 0 4px; margin-left:auto;"></div>'
                )
                right_bar = ""
            else:
                left_bar = ""
                right_bar = ""

            row_html = (
                '<div style="margin-bottom: 14px;">'
                '<div style="display:flex; justify-content:space-between; '
                'font-size:14px; margin-bottom:4px;">'
                f'<span><strong>{label}</strong></span>'
                f'<span style="color:{val_color}; font-weight:bold;">'
                f'{sign}{val:.3f}</span>'
                '</div>'
                '<div style="display:flex; align-items:center; background:#1e293b; '
                'border-radius:6px; padding:3px;">'
                '<div style="width:50%; display:flex; justify-content:flex-end; '
                f'padding-right:2px;">{left_bar}</div>'
                '<div style="width:2px; height:22px; background:#94a3b8;"></div>'
                '<div style="width:50%; display:flex; justify-content:flex-start; '
                f'padding-left:2px;">{right_bar}</div>'
                '</div>'
                '</div>'
            )
            chart_parts.append(row_html)

        chart_parts.append("</div>")
        st.markdown("".join(chart_parts), unsafe_allow_html=True)

        # 3. Personalized Actionable Feedback
        st.subheader("📋 Personalized Intervention & Feedback Plan")
        for idx, item in enumerate(data["action_items"], 1):
            st.markdown(f"**{idx}.** {item}")

        # 4. Positive Habits Observed
        if data.get("strengths"):
            st.subheader("🌟 Positive Habits Observed")
            for strength in data["strengths"]:
                st.markdown(f"- {strength}")

    except requests.exceptions.ConnectionError:
        st.error(
            "Cannot connect to backend. Make sure FastAPI is running with: "
            "`python -m uvicorn main:app --reload`"
        )
    except requests.exceptions.RequestException as e:
        st.error(f"Backend returned an error: {e}")