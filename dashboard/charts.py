"""Every headline, number tile, and chart on the dashboard, in one house style.

design.md states the style rules in words; this module is where they live in
code. Views call these helpers instead of drawing charts directly, so a view
built by any teammate, in any session, looks like the rest of the dashboard.
To change the look, change the rule in design.md and the matching line here
(and the theme in .streamlit/config.toml), never one view at a time.
In Make it yours the look is the team's to change: change it here and in
design.md in the same commit.

Number kinds: "money" ($1,234, or $5.65 under $10), "count" (1,234),
"percent" (12.3%, from a fraction such as 0.123).
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# The accent marks what the headline is about; everything else is neutral.
# Red is kept for a loss or a miss. The accent matches primaryColor in
# .streamlit/config.toml.
ACCENT = "#1B4F72"
NEUTRAL = "#CBD0D6"
NEGATIVE = "#B23B3B"
TEXT = "#182635"
LIGHT = "#E2E5E9"  # a group that is shown but is not the story (for example "Mixed")
MUTED = "#7F93A8"  # below zero where red would wrongly say "decline"
DARK_NEUTRAL = "#9AA3AD"  # the second line when two lines share a chart

# d3 formats for chart labels, Python formats for headline numbers. Money
# under $10 keeps its cents: a $5.65 average order must not read as $6.
# "change" is a signed percent (+12.3%); "points" is a difference between two
# percentages (+29.4 pts); "billions" and "millions" write large money as
# $16.1B and $2.4M (value in dollars).
_D3 = {
    "money": "$,.0f", "count": ",.0f", "percent": ".1%", "cents": "$,.2f",
    "change": "+.1%", "points": "+.1f",
}
_PY = {
    "money": "${:,.0f}", "count": "{:,.0f}", "percent": "{:.1%}", "cents": "${:,.2f}",
    "change": "{:+.1%}", "points": "{:+.1f} pts",
}


def _kind(kind: str, largest: float) -> str:
    return "cents" if kind == "money" and abs(largest) < 10 else kind


def fmt(value, kind: str) -> str:
    """One number written the house way, for headlines and captions."""
    number = float(value)
    if kind == "billions":
        return f"${number / 1e9:,.1f}B"
    if kind == "millions":
        return f"${number / 1e6:,.1f}M"
    return _PY[_kind(kind, number)].format(number)


def takeaway(sentence: str) -> None:
    """The one sentence a screen opens with: its main answer, with the number."""
    st.markdown(f"## {_plain(sentence)}")


def _plain(words: str) -> str:
    """Two dollar signs in one line would be read as a formula."""
    return words.replace("$", "\\$")


def stakes(words: str) -> None:
    """Why this page matters to the buying decision, in plain English."""
    st.markdown(f":material/flag: **Why it matters:** {_plain(words)}")


def headline(takeaway: str, note: str = "", read: str = "", footnote: str = "") -> None:
    """A section's headline: the takeaway as a sentence, then what it measures.

    takeaway: the answer, with its number ("The South earns 35% of sales").
    note: the metric, its period, and its filters, from the spec.
    """
    st.subheader(_plain(takeaway))
    if read:
        st.markdown(f"**How to read this:** {_plain(read)}")
    if note:
        with st.expander("How we measured it"):
            st.caption(_plain(note))
            if footnote:
                st.caption(footnote)


def kpi_row(tiles: list[dict]) -> None:
    """A row of headline numbers, each against a comparison.

    Each tile is {"label", "value", "kind"} plus, optionally, "delta" (the
    change against the comparison, same kind, written to the same precision
    as the value) and "versus" (what it is compared with, such as "vs last
    year"). Also optional: "delta_kind" (write the delta in another kind,
    for example a "change" percent under a money value), "delta_color"
    ("off" when a rise is neither good nor bad), and "note" (one small line
    under the tile). A tile of kind "text" shows its value as given.
    """
    for column, tile in zip(st.columns(len(tiles)), tiles):
        delta = None
        if tile.get("delta") is not None:
            number = float(tile["delta"])
            delta_kind = tile.get("delta_kind")
            if delta_kind in ("change", "points"):
                delta = fmt(number, delta_kind)  # already signed
            else:
                sign = "+" if number >= 0 else "-"
                precision = delta_kind or _kind(tile["kind"], float(tile["value"]))
                if delta_kind:
                    delta = sign + fmt(abs(number), delta_kind)
                else:
                    delta = sign + _PY[precision].format(abs(number))
            if tile.get("versus"):
                delta += f" {tile['versus']}"
        value = str(tile["value"]) if tile["kind"] == "text" else fmt(tile["value"], tile["kind"])
        column.metric(tile["label"], value, delta, delta_color=tile.get("delta_color", "normal"))
        if tile.get("note"):
            column.caption(_plain(tile["note"]))


def ranked_bar(
    df: pd.DataFrame,
    label: str,
    value: str,
    kind: str = "money",
    highlight: str | None = None,
    top: int = 10,
    negative_color: str | None = None,
    text: str | None = None,
    hover: str | None = None,
    pin_last: str | None = None,
    aligned: bool = False,
) -> go.Figure:
    """Items ranked by size: horizontal bars, largest at the top.

    The highlighted item (the largest, unless named) gets the accent color;
    the rest stay neutral. Each bar carries its value, so the chart needs no
    axis numbers or gridlines.

    Optional: negative_color paints bars below zero; text names a column of
    ready-made bar labels (such as "$16.1B (57%)"); hover names a column of
    ready-made hover text; pin_last names one item to draw in light gray at
    the bottom, outside the ranking (such as "Mixed"). aligned gives the chart
    a fixed label column and one text size, so stacked charts share an axis.
    """
    body, pinned = df, None
    if pin_last is not None:
        body = df[df[label] != pin_last]
        pinned = df[df[label] == pin_last]
    data = body.nlargest(top, value)
    focus = highlight if highlight is not None else data.iloc[0][label]
    colors = []
    for item, number in zip(data[label], data[value]):
        if item == focus:
            colors.append(ACCENT)
        elif negative_color and number < 0:
            colors.append(negative_color)
        else:
            colors.append(NEUTRAL)
    if pinned is not None and len(pinned):
        data = pd.concat([data, pinned])
        colors += [ACCENT if highlight == pin_last else LIGHT] * len(pinned)
    d3 = _D3[_kind(kind, data[value].abs().max())]
    fig = px.bar(data, x=value, y=label, orientation="h")
    fig.update_traces(
        marker_color=colors,
        texttemplate="%{text}" if text else f"%{{x:{d3}}}",
        text=data[text] if text else None,
        textposition="outside",
        cliponaxis=False,
        hovertemplate=f"%{{y}}: %{{customdata[0]}}<extra></extra>" if hover else f"%{{y}}: %{{x:{d3}}}<extra></extra>",
        customdata=data[[hover]] if hover else None,
    )
    if pin_last is not None:
        fig.update_yaxes(categoryorder="array", categoryarray=list(data[label])[::-1], title=None)
    else:
        fig.update_yaxes(categoryorder="total ascending", title=None)
    fig.update_yaxes(automargin=True)
    fig.update_xaxes(visible=False, rangemode="tozero")
    _pad_for_labels(fig, data[value])
    _house(fig, height=max(240, 34 * len(data) + 60))
    if aligned:
        fig.update_yaxes(automargin=False)
        fig.update_xaxes(range=[0, float(data[value].max()) * 1.02])
        fig.update_layout(margin={"l": 220, "r": 130, "t": 12, "b": 12})
        fig.update_traces(textfont={"size": 15, "color": TEXT})
    return fig


def trend_line(df: pd.DataFrame, date: str, value: str, kind: str = "money") -> go.Figure:
    """Change over time: one line in the accent color, the latest value labeled."""
    data = df.sort_values(date)
    d3 = _D3[_kind(kind, data[value].abs().max())]
    fig = px.line(data, x=date, y=value)
    fig.update_traces(
        line={"color": ACCENT, "width": 3},
        hovertemplate=f"%{{x}}: %{{y:{d3}}}<extra></extra>",
    )
    last = data.iloc[-1]
    fig.add_annotation(
        x=last[date], y=last[value], text=fmt(last[value], kind),
        showarrow=False, xanchor="left", xshift=8, font={"color": ACCENT, "size": 18},
    )
    fig.update_xaxes(title=None, showgrid=False)
    fig.update_yaxes(title=None, tickformat=d3, gridcolor="#ECEEF1")
    return _house(fig, height=320)


def line_chart(
    df: pd.DataFrame,
    x: str,
    series: list[tuple[str, str]],
    kind: str = "count",
    zero: bool = False,
    label_points: bool = False,
    y_range: tuple[float, float] | None = None,
    height: int = 320,
    labels: list[list[str]] | None = None,
    compact: bool = False,
) -> go.Figure:
    """Change over time, one or two lines. series is [(column, name), ...].

    compact is for small side-by-side charts: each line ends in its value
    alone (the names go in a caption) and the right margin is narrow.

    labels (with label_points) is ready-made point text for each series, such
    as ["$55.6B", "$56.6B (+2.0%)", ...], when the value alone is not enough.

    The first line is the accent; the second is a darker neutral. By default
    each line is labeled at its end with its name and value. With
    label_points every point carries its value instead (for a few points),
    and the y-axis is hidden. zero starts the y-axis at 0; y_range fixes it,
    so small charts can share one scale.
    """
    d3 = _D3[kind] if kind in _D3 else ",.0f"
    fig = go.Figure()
    for index, (column, name) in enumerate(series):
        color = ACCENT if index == 0 else DARK_NEUTRAL
        values = df[column]
        end_text = fmt(values.iloc[-1], kind) if compact else f"{name}<br>{fmt(values.iloc[-1], kind)}"
        end_label = [""] * (len(values) - 1) + [end_text]
        fig.add_trace(go.Scatter(
            x=df[x], y=values, mode="lines" if label_points else "lines+text", name=name,
            line={"color": color, "width": 3},
            text=None if label_points else end_label, textposition="middle right",
            textfont={"color": TEXT, "size": 17}, cliponaxis=False,
            hovertemplate=f"{name}: %{{y:{d3}}}<extra></extra>",
        ))
        if label_points:
            # Labels sit above each point on a white backing, so the line never strikes through them.
            texts = labels[index] if labels else [fmt(v, kind) for v in values]
            # Placed by position, not by name: a year such as "2023" would be read as the number 2023.
            for position, (y_value, text) in enumerate(zip(values, texts)):
                fig.add_annotation(
                    x=position, y=y_value, text=text, showarrow=False, yshift=16,
                    font={"color": TEXT, "size": 17}, bgcolor="rgba(250,248,244,0.85)",
                )
    # Quarters and years are labels, not numbers: never draw "2,023.5".
    fig.update_xaxes(
        title=None, showgrid=False, type="category", tickangle=0, tickfont={"size": 14},
        tickvals=list(df[x]), ticktext=[str(v).replace(" 20", "<br>'") for v in df[x]],
    )
    fig.update_yaxes(
        title=None, tickformat=d3, gridcolor="#ECEEF1",
        rangemode="tozero" if zero else "normal",
        range=list(y_range) if y_range else None,
        visible=not label_points,
    )
    _house(fig, height=height)
    left, right = (30, 30) if label_points else ((0, 60) if compact else (70, 125))
    fig.update_layout(margin={"l": left, "r": right, "t": 10, "b": 8})
    if label_points:
        fig.update_xaxes(range=[-0.3, len(df) - 0.7])
    elif len(series) == 2 and not compact:
        # Two end labels: the higher line's sits above its end, the lower one's below,
        # so they cannot overlap when the lines finish close together.
        first_is_higher = df[series[0][0]].iloc[-1] >= df[series[1][0]].iloc[-1]
        fig.data[0].textposition = "top right" if first_is_higher else "bottom right"
        fig.data[1].textposition = "bottom right" if first_is_higher else "top right"
        fig.update_layout(margin_t=48)
    if label_points and len(series) > 1:
        fig.update_layout(showlegend=True, legend={"orientation": "h", "y": 1.12, "x": 0})
    return fig


def year_columns(df: pd.DataFrame, x: str, value: str, name: str, labels: list[str]) -> go.Figure:
    """A few periods side by side, starting at zero; the latest in the accent."""
    fig = go.Figure(go.Bar(
        x=df[x], y=df[value], name=name, width=0.55,
        marker_color=[NEUTRAL] * (len(df) - 1) + [ACCENT], hoverinfo="skip",
    ))
    for position, (y_value, text) in enumerate(zip(df[value], labels)):
        fig.add_annotation(x=position, y=y_value, text=text, showarrow=False, yshift=14,
                           font={"color": TEXT, "size": 18})
    fig.update_xaxes(title=None, type="category", showgrid=False)
    fig.update_yaxes(visible=False, rangemode="tozero", range=[0, float(df[value].max()) * 1.15])
    return _house(fig, height=320)


def diverging_bar(df: pd.DataFrame, label: str, value: str, kind: str = "change", top: int = 10) -> go.Figure:
    """The biggest risers above, the biggest fallers below, on one zero line.

    Risers go right in the accent color, fallers go left in red. With fewer
    than 2 * top rows, every row is shown once, ranked.
    """
    ranked = df.sort_values(value, ascending=False)
    data = ranked if len(ranked) < 2 * top else pd.concat([ranked.head(top), ranked.tail(top)])
    colors = [
        (ACCENT if i == 0 else "#B7C7D6") if number >= 0 else
        (NEGATIVE if i == len(data) - 1 else "#E3BFBF")
        for i, number in enumerate(data[value])
    ]
    d3 = _D3[kind]
    fig = px.bar(data, x=value, y=label, orientation="h")
    fig.update_traces(
        marker_color=colors, texttemplate=f"%{{x:{d3}}}", textposition="outside",
        cliponaxis=False, hovertemplate=f"%{{y}}: %{{x:{d3}}}<extra></extra>",
    )
    fig.update_yaxes(
        categoryorder="array", categoryarray=list(data[label])[::-1], title=None,
        automargin=True, showgrid=False,
    )
    fig.update_xaxes(visible=False, showgrid=False)
    _pad_for_labels(fig, data[value])
    fig.add_vline(x=0, line_color=TEXT, line_width=1)
    return _house(fig, height=max(240, 30 * len(data) + 60))


def quadrant_scatter(
    df: pd.DataFrame, x: str, y: str, group: str, name: str, n_labels: int = 4,
    also: str | None = None,
) -> go.Figure:
    """Two measures against each other, with a zero line on each axis.

    Groups are "Gaining" (accent), "Losing" (red), and "Mixed" (light gray).
    Only the n_labels points farthest from the center are labeled; the rest
    show their name on hover.
    """
    colors = {"Gaining": ACCENT, "Losing": NEGATIVE, "Mixed": LIGHT}
    fig = go.Figure()
    for group_name, color in colors.items():
        part = df[df[group] == group_name]
        fig.add_trace(go.Scatter(
            x=part[x], y=part[y], mode="markers", name=group_name, text=part[name],
            marker={"color": color, "size": 9},
            hovertemplate="%{text}<br>Deals %{x:+.1%}<br>Median price %{y:+.1%}<extra></extra>",
        ))
    distance = (df[x] / df[x].std()) ** 2 + (df[y] / df[y].std()) ** 2
    clear = df.assign(_d=distance)[df[group] != "Mixed"]
    for _, row in clear.nlargest(n_labels, "_d").iterrows():
        right = row[x] >= 0
        fig.add_annotation(
            x=row[x], y=row[y], text=row[name], showarrow=False,
            xanchor="left" if right else "right", xshift=8 if right else -8,
            font={"size": 16, "color": TEXT},
        )
    named = set(clear.nlargest(n_labels, "_d")[name])
    for _, row in df[(df[name] == also) & ~df[name].isin(named)].iterrows():
        fig.add_annotation(
            x=row[x], y=row[y], text=f"{row[name]} ({row[group]})", showarrow=True, arrowcolor=TEXT,
            ax=-60, ay=30, font={"size": 16, "color": TEXT},
        )
    for text, x_at, y_at, color in (
        ("<b>LEAN IN</b><br>more sales, higher prices", 0.99, 0.99, ACCENT),
        ("<b>PULL BACK</b><br>fewer sales, lower prices", 0.01, 0.01, NEGATIVE),
    ):
        fig.add_annotation(
            xref="paper", yref="paper", x=x_at, y=y_at, text=text, showarrow=False,
            xanchor="right" if x_at > 0.5 else "left", yanchor="top" if y_at > 0.5 else "bottom",
            font={"size": 18, "color": color},
        )
    fig.add_vline(x=0, line_color=TEXT, line_width=1)
    fig.add_hline(y=0, line_color=TEXT, line_width=1)
    fig.update_xaxes(title="Change in number of sales", tickformat=".0%", showgrid=False, zeroline=False)
    fig.update_yaxes(title="Change in typical price", tickformat=".0%", showgrid=False, zeroline=False)
    _house(fig, height=440)
    fig.update_layout(
        margin={"l": 0, "r": 20, "t": 10, "b": 0},
        showlegend=True, legend={"orientation": "h", "y": 1.08, "x": 0},
    )
    return fig


def dumbbell(df: pd.DataFrame, label: str, start: str, end: str, start_name: str, end_name: str) -> go.Figure:
    """Before and after for each item: two dots joined by a line.

    start and end are fractions (a premium of 1.6283 is +162.8%). The line is
    accent when the value grew and red when it shrank, the zero line marks
    the all-market median, and the change in points is written at the end of
    each row. The biggest rise is at the top.
    """
    data = df.assign(_change=(df[end] - df[start]) * 100).sort_values("_change")
    fig = go.Figure()
    colors = [NEUTRAL] * len(data)
    colors[0], colors[-1] = NEGATIVE, ACCENT  # biggest fall, biggest rise
    for color, (_, row) in zip(colors, data.iterrows()):
        fig.add_shape(
            type="line", x0=row[start], x1=row[end], y0=row[label], y1=row[label], layer="below",
            line={"color": color, "width": 5},
        )
    fig.add_trace(go.Scatter(
        x=data[start], y=data[label], mode="markers", name=start_name,
        marker={"color": DARK_NEUTRAL, "size": 16},
        hovertemplate=f"%{{y}}, {start_name}: %{{x:+.1%}}<extra></extra>",
    ))
    fig.add_trace(go.Scatter(
        x=data[end], y=data[label], mode="markers", name=end_name,
        marker={"color": ACCENT, "size": 16},
        hovertemplate=f"%{{y}}, {end_name}: %{{x:+.1%}}<extra></extra>",
    ))
    low = float(data[[start, end]].min().min())
    high = float(data[[start, end]].max().max())
    gap = (high - low) * 0.06
    # The change sits in one column past the right-most dot, so no dot hides it.
    fig.add_trace(go.Scatter(
        x=[high + gap] * len(data), y=data[label], mode="text", showlegend=False,
        text=[fmt(change, "points") for change in data["_change"]],
        textposition="middle right", cliponaxis=False, hoverinfo="skip",
        textfont={"size": 17, "color": TEXT},
    ))
    fig.add_vline(x=0, line_color=TEXT, line_width=1)
    fig.update_yaxes(
        categoryorder="array", categoryarray=list(data[label]), title=None,
        automargin=False, showgrid=False,
    )
    fig.update_xaxes(
        title=None, tickformat=".0%", gridcolor="#ECEEF1", zeroline=False,
        range=[low - gap, high + gap * 4], automargin=False,
    )
    _house(fig, height=max(280, 34 * len(data) + 80))
    fig.update_layout(
        # Room on every side so row names and axis percentages clear the card's edge.
        margin={"l": 210, "r": 110, "t": 20, "b": 48, "pad": 6},
        showlegend=True, legend={"orientation": "h", "y": 1.08, "x": 0},
    )
    return fig


def show(fig: go.Figure) -> None:
    """Put a chart on the page, full width, no toolbar, short enough to see whole."""
    fig.update_layout(height=min(fig.layout.height or 400, 430))
    fig.update_xaxes(automargin=True, tickfont_color=TEXT, title_font_color=TEXT)
    fig.update_yaxes(tickfont_color=TEXT, title_font_color=TEXT)
    if any(getattr(t, "orientation", None) == "h" for t in fig.data) or fig.layout.yaxis.categoryorder == "array":
        rows = max(len(t.y) for t in fig.data if t.y is not None)
        fig.update_yaxes(dtick=1, tickfont={"size": 14 if rows > 14 else 15})
        if rows > 14:
            fig.update_traces(textfont_size=13, selector={"type": "bar"})
            fig.update_layout(bargap=0.15)
    _center_bars(fig)
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})


COMMITTEE_SENTENCE = (
    "We counted each deal once at its sale price, using sales of $50,000 or "
    "more and leaving out stand-alone parking spaces and storage units."
)


def committee_sentence() -> None:
    """The one sentence every screen ends with: what was counted and left out."""
    st.caption(COMMITTEE_SENTENCE)


def nothing_to_show(what: str = "these filters") -> None:
    """The note shown when a filter leaves no rows."""
    st.info(f"No data for {what}. Widen the filters to see results.")


def _center_bars(fig: go.Figure) -> None:
    """Even out a horizontal bar chart: a margin around the names, no dead space at the right.

    Charts with a fixed label column (ranked_bar aligned=True) are left as they are.
    """
    bars = [t for t in fig.data if t.type == "bar" and t.orientation == "h"]
    if not bars or fig.layout.margin.l == 220:
        return
    longest = max(len(str(name)) for t in bars for name in t.y)
    low = min(0.0, min(float(v) for t in bars for v in t.x))
    high = max(0.0, max(float(v) for t in bars for v in t.x))
    pad = (high - low) * 0.13  # room for the value written past the end of a bar
    fig.update_xaxes(range=[low - pad if low < 0 else 0, high + pad])
    fig.update_yaxes(automargin=False)
    fig.update_layout(margin={"l": int(7.6 * longest) + 28, "r": 24, "t": 12, "b": 12})


def _pad_for_labels(fig: go.Figure, values: pd.Series) -> None:
    """Leave room beside bars that go below zero for their value labels.

    Without it a label on a negative bar runs into the category names.
    """
    low, high = float(values.min()), float(values.max())
    if low < 0:
        span = high - low
        fig.update_xaxes(range=[low - 0.22 * span, max(high, 0) + 0.2 * span])


def _house(fig: go.Figure, height: int) -> go.Figure:
    fig.update_layout(
        height=height,
        margin={"l": 0, "r": 60, "t": 10, "b": 0},
        plot_bgcolor="white",
        paper_bgcolor="white",
        font={"color": TEXT, "size": 18},
        showlegend=False,
    )
    return fig
