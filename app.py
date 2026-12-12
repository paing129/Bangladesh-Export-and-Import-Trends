"""Bangladesh Trade Atlas — a visual, descriptive coursework dashboard."""
from html import escape
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from trade_data import MONTHS, YEARS, COLORS, load_data, select_data, change, category_comparison

st.set_page_config(page_title="Bangladesh Trade Atlas", page_icon="◈", layout="wide")
st.html("""<style>
.stApp {background:radial-gradient(ellipse at 80% 0%, #14273a 0%, #0b1020 48%);}
.block-container {padding-top:2rem; padding-bottom:2rem; max-width:1660px;}
[data-testid="stSidebar"] {background:#10182a; border-right:1px solid #26344b;}
[data-testid="stSidebar"] .block-container {padding-top:1.5rem;}
[data-testid="stVerticalBlockBorderWrapper"] > div {border-radius:16px;}
[data-testid="stMetric"] {background:#151e31; border:1px solid #28354a; border-radius:15px; padding:17px;}
[data-testid="stMetricValue"] {font-size:1.9rem; letter-spacing:-.04em;}
h1 {font-size:2.1rem !important; letter-spacing:-.045em;}
h3 {font-size:1.1rem !important;}
.eyebrow {font-size:11px;letter-spacing:2px;color:#39d9be;font-weight:700;margin-bottom:6px;}
.brand {font-size:24px;font-weight:800;letter-spacing:-1px;line-height:1.1;}
.muted {color:#9baec7;font-size:12px;line-height:1.6;}
.chip {display:inline-block;background:#1c2b41;border:1px solid #334660;border-radius:20px;padding:5px 12px;margin:0 6px 12px 0;font-size:12px;color:#c9d7e9;}
.insight {font-size:26px;font-weight:700;letter-spacing:-.5px;margin:5px 0;color:#eaf0fa;}
[data-testid="stSidebar"] [role="radiogroup"] label {padding:7px 10px;border-radius:8px;}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {background:#213b46;}
@media(max-width:760px) {.block-container {padding:1rem;} h1 {font-size:1.7rem !important;}}
</style>""")

@st.cache_data
def dataset():
    return load_data()

data = dataset()
categories = sorted(data.product_category.unique())
PAGES = ["Overview", "Export sectors", "Import sectors", "Monthly patterns", "Compare products", "Data & methods"]

def reset_filters():
    st.session_state.update(year=YEARS[-1], months=("July", "June"), products=categories,
                            units="Billion BDT", compare=True)

with st.sidebar:
    st.html('<div class="eyebrow">BANGLADESH / TRADE INTELLIGENCE</div><div class="brand">Trade Atlas<span style="color:#39d9be">.</span></div>')
    st.caption("12 products · 2 fiscal years")
    page = st.radio("Explore", PAGES, key="page", label_visibility="collapsed")
    st.divider()
    st.markdown("**Refine your view**")
    year = st.selectbox("Fiscal year", YEARS, index=1, key="year")
    month_names = st.select_slider("Fiscal month window", MONTHS, value=("July", "June"), key="months")
    with st.expander("Product categories"):
        products = st.multiselect("Choose products", categories, default=categories, key="products")
    unit = st.selectbox("Display unit", ["Billion BDT", "Million BDT"], key="units")
    compare = st.toggle("Compare with previous FY", value=True, key="compare")
    st.button("Reset filters", on_click=reset_filters, width="stretch")
    st.divider()
    st.caption("COURSE PROJECT · 0613-201")
    st.markdown("**Thay Thay Wong**")
    st.caption("Daffodil International University")

months = (MONTHS.index(month_names[0]) + 1, MONTHS.index(month_names[1]) + 1)
divisor = 1000 if unit == "Billion BDT" else 1
suffix = "bn" if divisor == 1000 else "m"
current = select_data(data, year, months, products)
prior_year = YEARS[YEARS.index(year)-1] if YEARS.index(year) > 0 else None
prior = select_data(data, prior_year, months, products) if compare and prior_year else data.iloc[:0]
scope = "Full fiscal year" if months == (1,12) else f"{month_names[0]}–{month_names[1]}"
st.html('<div class="eyebrow">SELECTED PRODUCT CATEGORIES / BANGLADESH</div>')
st.title("Trade at a glance" if page == "Overview" else page)
st.html(''.join(f'<span class="chip">{escape(s)}</span>' for s in [year, scope, unit, f"{len(products)} categories"]))
st.caption("Selected categories only · nominal values · not national trade totals")
if compare and not prior_year:
    st.caption("Previous-year comparison unavailable: the dataset begins in FY2024-25.")
if current.empty:
    st.info("Choose at least one product category in the sidebar.")
    st.stop()

def styled(fig, height=330):
    fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)",
                      plot_bgcolor="rgba(0,0,0,0)", height=height,
                      margin=dict(l=8,r=12,t=20,b=12), font=dict(color="#adbed4",size=12),
                      legend=dict(orientation="h",y=1.13,x=0,title=None),
                      hoverlabel=dict(bgcolor="#24344c",font_color="#ffffff"))
    fig.update_xaxes(gridcolor="#263247",zeroline=False)
    fig.update_yaxes(gridcolor="#263247",zeroline=False)
    return fig

def chart(fig, key, height=330, selection=False):
    return st.plotly_chart(styled(fig,height), width="stretch", theme=None, key=key,
                          on_select="rerun" if selection else "ignore", selection_mode="points",
                          config={"displaylogo":False,"modeBarButtonsToRemove":["lasso2d","select2d"]})

def panel(title, note=None):
    st.markdown(f"### {title}")
    if note:
        st.caption(note)

def trend(frame, previous, key, height=330):
    fig = go.Figure()
    for flow, color in COLORS.items():
        for f, dash, name in [(frame,"solid",f"{flow} · {year}"),(previous,"dot",f"{flow} · {prior_year}")]:
            monthly = f[f.trade_flow == flow].groupby("month_number").value_million_bdt.sum()
            if monthly.empty:
                continue
            fig.add_trace(go.Scatter(x=[MONTHS[i-1][:3] for i in monthly.index],y=monthly/divisor,
                                    name=name,line=dict(color=color,width=3 if dash=="solid" else 1.5,dash=dash),
                                    mode="lines+markers",marker_size=5,
                                    hovertemplate=f"%{{x}} · %{{y:,.2f}} {suffix}<extra>{name}</extra>"))
    fig.update_layout(yaxis_title=unit,hovermode="x unified")
    chart(fig,key,height)

def kpis(frame, previous):
    cols = st.columns(4)
    for col, flow in zip(cols[:2], COLORS):
        values = frame[frame.trade_flow == flow]
        older = previous[previous.trade_flow == flow]
        total = values.value_million_bdt.sum()
        delta = change(total, older.value_million_bdt.sum()) if not older.empty and not values.empty else None
        col.metric(f"Selected {flow.lower()}s", f"{total/divisor:,.2f} {suffix}" if not values.empty else "—",
                   f"{delta:+.2f}% vs previous FY" if delta is not None else None, delta_color="off")
    cols[2].metric("Product categories", str(frame.product_category.nunique()))
    cols[3].metric("Months in view", str(frame.month_number.nunique()))

def insights(frame, previous):
    with st.container(border=True):
        panel("In focus", "Updates with your current selection")
        for flow, color in COLORS.items():
            f = frame[frame.trade_flow == flow]
            if f.empty:
                continue
            totals = f.groupby("label").value_million_bdt.sum().sort_values(ascending=False)
            share = totals.iloc[0]/totals.sum()*100 if totals.sum() else 0
            st.html(f'<div class="eyebrow" style="color:{color}">{flow.upper()} LEADER</div><div class="insight">{share:.1f}%</div>')
            st.caption(f"{totals.index[0]} · share of selected {flow.lower()} value")
            st.progress(min(1.0,max(0.0,share/100)))
            monthly=f.groupby("month_number").value_million_bdt.sum()
            peak=int(monthly.idxmax())
            st.markdown(f"**{MONTHS[peak-1]}** · peak {flow.lower()} month")
            st.caption(f"{monthly.max()/divisor:,.2f} {suffix}")
        comp = category_comparison(frame,previous) if not previous.empty else pd.DataFrame()
        if not comp.empty and comp.change_pct.notna().any():
            leader = comp.loc[comp.change_pct.idxmax()]
            st.divider()
            st.metric("Largest YoY change", f"{leader.change_pct:+.1f}%", delta_color="off")
            st.caption(f"{leader.label} · matched months")

def ranking(frame, key, selection=False):
    grouped=frame.groupby(["trade_flow","product_category","label"],as_index=False).value_million_bdt.sum()
    grouped["display_value"]=grouped.value_million_bdt/divisor
    fig=px.bar(grouped.sort_values("display_value"),x="display_value",y="label",orientation="h",color="trade_flow",
               color_discrete_map=COLORS,custom_data=["product_category"],labels={"display_value":unit,"label":"","trade_flow":""})
    fig.update_layout(showlegend=False,clickmode="event+select")
    fig.update_traces(hovertemplate=f"%{{y}} · %{{x:,.2f}} {suffix}<extra></extra>")
    return chart(fig,key,max(260,len(grouped)*32+40),selection)

if page == "Overview":
    kpis(current,prior)
    main, side = st.columns([2.6,1],gap="medium")
    with main:
        with st.container(border=True):
            panel("The monthly pulse", "Solid: selected FY · dotted: previous FY, when available")
            trend(current,prior,"overview_trend",360)
        with st.container(border=True):
            panel("What drives the value?", "Selected products, ranked by value")
            ranking(current,"overview_rank")
    with side:
        insights(current,prior)

elif page in ["Export sectors","Import sectors"]:
    flow = "Export" if page == "Export sectors" else "Import"
    frame=current[current.trade_flow==flow]
    previous=prior[prior.trade_flow==flow]
    if frame.empty:
        st.info(f"Your product filter contains no {flow.lower()} categories. Add one in the sidebar.")
        st.stop()
    main,side=st.columns([2.6,1],gap="medium")
    with main:
        with st.container(border=True):
            panel(f"{flow} composition", "Select a bar to inspect its monthly movement below")
            token=f"{page}_{year}_{months}_{','.join(products)}_{st.session_state.get('selection_epoch',0)}"
            event=ranking(frame,token,True)
            points=event.selection.points
            chosen=points[-1]["customdata"][0] if points else None
            if chosen:
                st.markdown(f"**Selected:** {chosen}")
                if st.button("Clear chart selection"):
                    st.session_state.selection_epoch=st.session_state.get("selection_epoch",0)+1
                    st.rerun()
        with st.container(border=True):
            panel(chosen or f"All selected {flow.lower()} products", "Monthly value · same month window in each FY")
            detail=frame[frame.product_category==chosen] if chosen else frame
            older=previous[previous.product_category==chosen] if chosen else previous
            trend(detail,older,"sector_trend")
    with side:
        insights(detail,older)

elif page == "Monthly patterns":
    main,side=st.columns([2.6,1],gap="medium")
    with main:
        with st.container(border=True):
            panel("The seasonal fingerprint", "Each row shows a product’s share of its own selected-period value")
            matrix=current.pivot(index="label",columns="month_number",values="value_million_bdt").sort_index(axis=1)
            share=matrix.div(matrix.sum(axis=1).replace(0,float('nan')),axis=0)*100
            fig=go.Figure(go.Heatmap(z=share.to_numpy(),x=[MONTHS[i-1][:3] for i in matrix.columns],y=matrix.index,
                customdata=matrix.to_numpy()/divisor,colorscale=[[0,"#13263b"],[.5,"#247b83"],[1,"#72f0c8"]],
                colorbar=dict(title="Share %",thickness=12),hovertemplate=f"%{{y}} · %{{x}}<br>%{{z:.1f}}% of period<br>%{{customdata:,.2f}} {suffix}<extra></extra>"))
            chart(fig,"heatmap",max(360,len(matrix)*35+70))
        with st.container(border=True):
            panel("Monthly movement")
            trend(current,prior,"patterns_trend")
    with side:
        insights(current,prior)

elif page == "Compare products":
    selected=st.multiselect("Choose up to four products",sorted(current.product_category.unique()),
                           default=sorted(current.product_category.unique())[:2],max_selections=4)
    mode=st.segmented_control("Comparison",["Value","Indexed trend","YoY change"],default="Indexed trend",required=True)
    frame=current[current.product_category.isin(selected)].copy()
    older=prior[prior.product_category.isin(selected)]
    if frame.empty:
        st.info("Select a product to compare.")
    else:
        main,side=st.columns([2.6,1],gap="medium")
        with main:
            with st.container(border=True):
                if mode=="YoY change":
                    if older.empty:
                        st.info("Enable previous-FY comparison and select FY2025-26 to show YoY change.")
                    else:
                        comp=category_comparison(frame,older)
                        comp["direction"]=comp.change_pct.apply(lambda v:"Increase" if v>=0 else "Decrease")
                        fig=px.bar(comp,x="change_pct",y="label",orientation="h",color="direction",
                            color_discrete_map={"Increase":"#39D9BE","Decrease":"#F17884"},labels={"change_pct":"Change (%)","label":""})
                        panel("Change against the previous FY", "Matched categories and months; zero baselines have no percentage")
                        chart(fig,"compare_yoy",400)
                else:
                    frame=frame.sort_values("month_number")
                    if mode=="Indexed trend":
                        baseline=frame.groupby("product_category").value_million_bdt.transform("first")
                        frame["display"]=frame.value_million_bdt/baseline.where(baseline!=0)*100
                        ylabel=f"Index ({month_names[0]} = 100)"
                        panel("Compare the shape, independent of size", f"First selected month = 100 · {year}")
                        if (baseline==0).any():
                            st.caption("Products with zero starting values cannot be indexed.")
                    else:
                        frame["display"]=frame.value_million_bdt/divisor
                        ylabel=unit
                        panel("Compare product values",year)
                    fig=px.line(frame,x="month",y="display",color="label",markers=True,
                         category_orders={"month":MONTHS},color_discrete_sequence=["#39D9BE","#F4B860","#A89BFF","#7BB8FF"],
                         labels={"display":ylabel,"month":"","label":""})
                    chart(fig,"compare_lines",420)
        with side:
            insights(frame,older)

else:
    panel("Behind the charts", "288 source observations · 12 products · July–June fiscal years")
    source=data.source_url.iloc[0]
    cols=st.columns(3)
    cols[0].metric("Rows in this view",str(len(current)))
    cols[1].metric("Source tables","5–11")
    cols[2].metric("Source unit","Million BDT")
    st.dataframe(current.drop(columns="label"),hide_index=True,width="stretch")
    st.download_button("Download selected data · CSV",current.drop(columns="label").to_csv(index=False).encode(),
                       "bangladesh_trade_selected.csv","text/csv")
    with st.expander("Source & calculations",expanded=True):
        st.markdown(f"[BBS Foreign Trade Statistics · June 2026]({source})")
        st.caption("Source attribution is preserved from the supplied dataset. Reconcile transcription and revision status with the report before academic submission.")
        st.markdown("**Period value** = sum of selected months · **YoY %** = (current ÷ previous − 1) × 100 · **Billion BDT** = million BDT ÷ 1,000.")
        st.caption("Only matching products and months are compared. A partial window is a period total, not an annual total. No national trade balance, causal claims, or forecasts are inferred.")
    with st.expander("Academic project"):
        st.markdown("**Thay Thay Wong** · BBA in Accounting · 5th semester  \nDaffodil International University  \nApplication of Python in Business · **0613-201**  \nCourse teacher: **S.K.M Shadekul Islam**")

st.caption("BANGLADESH TRADE ATLAS  /  Application of Python in Business  /  Selected-category analysis")
