"""The look shared by every screen: cards, headline size, brass trim."""

import streamlit as st

CSS = """
<style>
.block-container {padding-top: 3.5rem; max-width: 1200px;}
h2 {font-size: 1.8rem !important; line-height: 1.3 !important;
    border-bottom: 3px solid #C9A45C; padding-bottom: .8rem !important; margin-bottom: 1.2rem;}
h3 {font-size: 1.25rem !important;}
[data-testid="stMetric"] {background: #FFFFFF; border: 1px solid #E5DFD3;
    border-radius: 10px; padding: .9rem 1rem;}
.st-key-lean, .st-key-pull, .st-key-types {background: #FFFFFF; border: 1px solid #E5DFD3;
    border-top: 5px solid #1B4F72; border-radius: 10px; padding: 1rem 1.2rem; height: 100%;
    box-shadow: 0 2px 10px rgba(20,40,60,.07);}
.st-key-pull {border-top-color: #B23B3B;}
.st-key-types {border-top-color: #C9A45C;}
[data-testid="stPlotlyChart"] {background: #FFFFFF; border: 1px solid #E5DFD3;
    border-radius: 10px; overflow: hidden;}
[data-testid="stMarkdownContainer"] thead:has(th:empty) {display: none;}
[data-testid="stMetricValue"], [data-testid="stMetricValue"] * {white-space: normal !important;
    overflow: visible !important; text-overflow: clip !important;
    font-size: 1.45rem !important; line-height: 1.3 !important;}
[data-testid="stMetricDelta"] * {white-space: normal !important; font-size: .85rem !important;}
[data-testid="stMetric"] {height: 9.5rem;}
.pick {padding: .55rem 0; border-top: 1px solid #EFEBE3; line-height: 1.45;}
.pick b {font-size: 1rem;}
.pick span {color: #66717D; font-size: .9rem;}
.pick div {font-size: 1rem;}
</style>
"""


def apply() -> None:
    st.html(CSS)
