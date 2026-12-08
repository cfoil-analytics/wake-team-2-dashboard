"""The look shared by every screen: number boxes, headline size, brass trim."""

import streamlit as st

CSS = """
<style>
.block-container {padding-top: 5rem; max-width: 1200px;}
h2 {font-size: 1.8rem !important; line-height: 1.3 !important;
    border-bottom: 3px solid #C9A45C; padding-bottom: .8rem !important; margin-bottom: 1.2rem;}
h3 {font-size: 1.25rem !important;}
[data-testid="stMetric"] {background: #FFFFFF; border: 1px solid #E5DFD3;
    border-radius: 10px; padding: .9rem 1rem; min-height: 8.5rem;}
[data-testid="stPlotlyChart"] {background: #FFFFFF; border: 1px solid #E5DFD3;
    border-radius: 10px; overflow: hidden;}
[data-testid="stMarkdownContainer"] thead:has(th:empty) {display: none;}
[data-testid="stMetricValue"], [data-testid="stMetricValue"] * {white-space: normal !important;
    overflow: visible !important; text-overflow: clip !important;
    font-size: 1.45rem !important; line-height: 1.3 !important;}
[data-testid="stMetricDelta"] * {white-space: normal !important; font-size: .85rem !important;}
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] * {
    color: #182635 !important; opacity: 1 !important; font-size: 1rem !important;}
[class*="st-key-card_"] {position: relative; background: #FFFFFF; border: 1px solid #E5DFD3;
    border-radius: 12px; padding: 1rem; margin-top: 1.2rem; min-height: 25rem; cursor: pointer;}
[class*="st-key-card_"]:hover {border-color: #1B4F72; box-shadow: 0 4px 14px rgba(20,40,60,.14);}
[class*="st-key-card_"] * {position: static !important;}
[class*="st-key-card_"] [data-testid="stPageLink"] a::after {content: ""; position: absolute !important; inset: 0;}
[class*="st-key-card_"] [data-testid="stMetric"] {border: 0; padding: 0; min-height: 7.5rem;}
.st-key-card_momentum [data-testid="stMetric"] {min-height: 4.5rem;}
[class*="st-key-card_"] [data-testid="stMetricLabel"] * {white-space: normal !important;
    overflow: visible !important; text-overflow: clip !important;}
[class*="st-key-card_"] > div:has([data-testid="stPageLink"]) {margin-top: auto;}
.st-key-momentum_groups [data-testid="stColumn"] {background: #FFFFFF; border: 1px solid #E5DFD3;
    border-radius: 10px; padding: .9rem 1rem;}
.st-key-momentum_groups [data-testid="stMetric"] {border: 0; padding: 0; min-height: 0;}
.st-key-momentum_groups [data-testid="stMetricValue"],
.st-key-momentum_groups [data-testid="stMetricValue"] * {font-size: 3.5rem !important; line-height: 1.15 !important;}
.st-key-momentum_groups [data-testid="stCaptionContainer"],
.st-key-momentum_groups [data-testid="stCaptionContainer"] * {font-size: 1.2rem !important;}
[class*="st-key-rec_"] {background: #FFFFFF; min-height: 13rem;}
[class*="st-key-rec_"] li {font-size: 1.35rem !important; line-height: 2 !important;}
</style>
"""


def apply() -> None:
    st.html(CSS)
