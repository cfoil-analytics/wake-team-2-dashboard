"""The look shared by every screen: number boxes, headline size, brass trim."""

import streamlit as st

CSS = """
<style>
.block-container {padding-top: 3.5rem; max-width: 1200px;}
h2 {font-size: 1.8rem !important; line-height: 1.3 !important;
    border-bottom: 3px solid #C9A45C; padding-bottom: .8rem !important; margin-bottom: 1.2rem;}
h3 {font-size: 1.25rem !important;}
[data-testid="stMetric"] {background: #FFFFFF; border: 1px solid #E5DFD3;
    border-radius: 10px; padding: .9rem 1rem;}
[data-testid="stPlotlyChart"] {background: #FFFFFF; border: 1px solid #E5DFD3;
    border-radius: 10px; overflow: hidden;}
[data-testid="stMarkdownContainer"] thead:has(th:empty) {display: none;}
[data-testid="stMetricValue"], [data-testid="stMetricValue"] * {white-space: normal !important;
    overflow: visible !important; text-overflow: clip !important;
    font-size: 1.45rem !important; line-height: 1.3 !important;}
[data-testid="stMetricDelta"] * {white-space: normal !important; font-size: .85rem !important;}
[data-testid="stMetric"] {height: 8.8rem;}
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] * {
    color: #182635 !important; opacity: 1 !important; font-size: 1rem !important;}
[data-testid="stHorizontalBlock"]:has([data-testid="stMetric"]) {margin-top: 1.2rem;}
</style>
"""


def apply() -> None:
    st.html(CSS)
