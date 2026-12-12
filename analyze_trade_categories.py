"""Analysis of Bangladesh trade products, FY2024-25 and FY2025-26.
Thay Thay Wong, Daffodil International University.
Application of Python in Business (0613-201).
Source: BBS Foreign Trade Statistics, June 2026, Tables 5–11.
The source release is provisional; values are nominal million BDT.
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

DATA_FILE = Path(__file__).with_name("bangladesh_trade_category_monthly_FY2024-25_FY2025-26.csv")
MONTHS = ["July", "August", "September", "October", "November", "December",
          "January", "February", "March", "April", "May", "June"]
SHORT = {"Readymade garments (knitted)": "Knitted garments",
         "Readymade garments (not knitted)": "Woven garments",
         "Raw hides, skins and leather": "Hides & leather",
         "Shrimps and prawn": "Shrimps & prawn",
         "Machinery and parts": "Machinery & parts",
         "Plastics and articles": "Plastics", "Iron and steel": "Iron & steel"}


def main():
    data = pd.read_csv(DATA_FILE)
    keys = ["fiscal_year", "trade_flow", "product_category", "month_number"]
    if len(data) != 288 or data.duplicated(keys).any():
        raise ValueError("Expected 288 unique product-year-month observations.")
    if data.isna().any().any() or (data.value_million_bdt < 0).any():
        raise ValueError("Missing fields or negative trade values.")
    if not data.groupby(["fiscal_year", "product_category"]).size().eq(12).all():
        raise ValueError("Each product-year must contain all twelve fiscal months.")
    if not data.apply(lambda r: MONTHS[int(r.month_number)-1] == r.month, axis=1).all():
        raise ValueError("Fiscal month names and numbers do not agree.")
    ROOT = Path(__file__).with_name("analysis_results")
    (ROOT / "figures").mkdir(parents=True, exist_ok=True)
    annual=data.pivot_table(index=['trade_flow','product_category'],columns='fiscal_year',values='value_million_bdt',aggfunc='sum').reset_index()
    annual['change_pct']=np.where(annual['FY2024-25'] != 0, (annual['FY2025-26']/annual['FY2024-25']-1)*100, np.nan)
    annual['difference']=annual['FY2025-26']-annual['FY2024-25']
    annual['label']=annual.product_category.map(SHORT).fillna(annual.product_category)
    annual.to_csv(ROOT/'annual_results_verified.csv',index=False)
    totals=data.groupby(['trade_flow','fiscal_year']).value_million_bdt.sum()
    monthly=data.groupby(['trade_flow','fiscal_year','month_number']).value_million_bdt.sum()
    print(annual.to_string(index=False))
    print('Monthly peaks:',[(f,y,MONTHS[int(s.idxmax())-1],int(s.max())) for (f,y),s in monthly.groupby(level=[0,1]) for s in [s.droplevel([0,1])]])
    
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'axes.titlesize':9,'axes.labelsize':8,'xtick.labelsize':7,'ytick.labelsize':7,'axes.spines.top':False,'axes.spines.right':False,'savefig.dpi':320})
    colors={'Export':'#168776','Import':'#B87520'}
    def save(fig,name):
        fig.savefig(ROOT/'figures'/name,bbox_inches='tight',facecolor='white')
        plt.close(fig)
    
    fig,axs=plt.subplots(2,1,figsize=(3.5,4.0),layout='constrained')
    for ax,flow in zip(axs,['Export','Import']):
        a=annual[annual.trade_flow==flow].sort_values('FY2025-26')
        y=np.arange(len(a)); ax.barh(y-.17,a['FY2024-25']/1000,.32,label='FY2024-25',color='#AEBAC4')
        ax.barh(y+.17,a['FY2025-26']/1000,.32,label='FY2025-26',color=colors[flow])
        ax.set_yticks(y,a.label); ax.set_xlabel('Annual value (billion BDT)'); ax.set_title(f'Selected {flow.lower()} products',loc='left'); ax.grid(axis='x',alpha=.15);ax.set_axisbelow(True)
    axs[0].legend(fontsize=6,loc='lower right')
    save(fig,'01_annual.png')
    
    a=annual.sort_values('change_pct')
    fig,ax=plt.subplots(figsize=(3.5,3.25),layout='constrained')
    ax.barh(a.label,a.change_pct,color=[colors[f] for f in a.trade_flow]);ax.axvline(0,color='#555555',lw=.6)
    for i,v in enumerate(a.change_pct): ax.text(v+(.4 if v>=0 else -.4),i,f'{v:+.2f}%',va='center',ha='left' if v>=0 else 'right',fontsize=6.5)
    ax.set_xlim(-27,24);ax.set_xlabel('Change in annual value (%)');ax.set_title('FY2025-26 versus FY2024-25',loc='left');ax.grid(axis='x',alpha=.15);ax.set_axisbelow(True)
    save(fig,'02_change.png')
    
    fig,axs=plt.subplots(2,1,figsize=(3.5,3.3),layout='constrained')
    for ax,flow in zip(axs,['Export','Import']):
        for year,ls in [('FY2024-25','--'),('FY2025-26','-')]:
            v=monthly.loc[(flow,year)].sort_index()/1000
            ax.plot(np.arange(12),v,ls,marker='o',ms=2,lw=1.1,label=year,color=colors[flow] if ls=='-' else '#737E89')
        ax.set_xticks(np.arange(12),[m[:3] for m in MONTHS],rotation=45);ax.set_ylabel('Billion BDT');ax.set_title(f'Selected {flow.lower()}s',loc='left');ax.grid(alpha=.2)
    axs[0].legend(fontsize=6,ncol=2);axs[1].set_xlabel('Fiscal month (July–June)')
    save(fig,'03_monthly.png')
    
    matrix=data[data.fiscal_year=='FY2025-26'].pivot(index='product_category',columns='month_number',values='value_million_bdt')
    share=matrix.div(matrix.sum(axis=1),axis=0)*100
    fig,ax=plt.subplots(figsize=(3.5,3.1),layout='constrained')
    im=ax.imshow(share,cmap='YlGnBu',aspect='auto',vmin=0,vmax=30)
    ax.set_yticks(range(12),[SHORT.get(p,p) for p in share.index]);ax.set_xticks(range(12),[m[:3] for m in MONTHS],rotation=90)
    ax.set_xlabel('Fiscal month, FY2025-26');ax.set_title('Within-product monthly distribution',loc='left')
    fig.colorbar(im,ax=ax,shrink=.65,pad=.02,label='Share of annual product value (%)')
    save(fig,'04_heatmap.png')
    
    flow_comparison = totals.unstack("fiscal_year")
    flow_comparison["change_pct"] = (flow_comparison["FY2025-26"] / flow_comparison["FY2024-25"] - 1) * 100
    flow_comparison.to_csv(ROOT / "selected_flow_totals.csv")
    monthly.to_csv(ROOT / "selected_monthly_totals.csv")
    annual["selected_flow_share_pct"] = annual["FY2025-26"] / annual.groupby("trade_flow")["FY2025-26"].transform("sum") * 100
    annual.to_csv(ROOT / "annual_results_verified.csv", index=False)
    share.to_csv(ROOT / "monthly_product_shares_percent.csv")
    print("\nSelected-flow totals (million BDT):")
    print(flow_comparison.round(2).to_string())


if __name__ == "__main__":
    main()
