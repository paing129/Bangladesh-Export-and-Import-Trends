"""Check matched-period arithmetic and every dashboard route."""
from pathlib import Path
from streamlit.testing.v1 import AppTest
from trade_data import load_data, select_data, category_comparison, change

ROOT=Path(__file__).parent
data=load_data()
assert len(data)==288
categories=list(data.product_category.unique())
current=select_data(data,"FY2025-26",(1,12),categories)
prior=select_data(data,"FY2024-25",(1,12),categories)
assert current[current.trade_flow=="Export"].value_million_bdt.sum()==4839592
assert current[current.trade_flow=="Import"].value_million_bdt.sum()==2996310
assert change(10,0) is None
partial=select_data(data,"FY2025-26",(1,3),categories)
assert len(partial)==36
comp=category_comparison(partial,select_data(data,"FY2024-25",(1,3),categories))
assert len(comp)==12 and comp.change_pct.notna().all()

app=AppTest.from_file(str(ROOT/"app.py")).run(timeout=40)
assert not app.exception, app.exception
assert app.metric[0].value=="4,839.59 bn"
assert app.metric[1].value=="2,996.31 bn"
for page in ["Export sectors","Import sectors","Monthly patterns","Compare products","Data & methods"]:
    app.radio(key="page").set_value(page).run(timeout=40)
    assert not app.exception, (page,app.exception)
app.radio(key="page").set_value("Overview").run()
app.select_slider(key="months").set_value(("July","September")).run()
assert app.metric[3].value=="3"
assert app.metric[0].value==f"{partial[partial.trade_flow=='Export'].value_million_bdt.sum()/1000:,.2f} bn"
app.selectbox(key="year").set_value("FY2024-25").run()
assert not app.exception
assert app.metric[0].delta==""
app.multiselect(key="products").set_value([]).run()
assert not app.exception and len(app.info)==1
app.button[0].click().run()
assert not app.exception and app.metric[2].value=="12"
app.radio(key="page").set_value("Compare products").run()
for mode in ["Value","YoY change","Indexed trend"]:
    app.segmented_control[0].set_value(mode).run()
    assert not app.exception, (mode,app.exception)
app.multiselect(key="products").set_value(["Rice"]).run()
app.radio(key="page").set_value("Export sectors").run()
assert not app.exception and app.info
print("PASS: six routes, three comparison modes, known totals, partial periods, missing prior FY, empty filters and reset.")
