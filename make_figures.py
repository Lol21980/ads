from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA

root=Path(__file__).resolve().parents[1]
out=root/"docs/figures"; out.mkdir(parents=True,exist_ok=True)
df=pd.read_csv(root/"data/population.csv")
clusters=pd.read_csv(root/"results/clusters.csv")
test=pd.read_csv(root/"results/test.csv")
plt.rcParams.update({"font.size":11,"axes.grid":True,"grid.alpha":.22,"figure.dpi":150})
def save(name):
    plt.tight_layout()
    plt.savefig(out/(name+".png"),dpi=180,bbox_inches="tight",facecolor="white")
    plt.close()

fig,ax=plt.subplots(figsize=(7,3.7))
ax.hist(np.log10(clusters.log_population.map(np.exp)),bins=19,color="#4477aa",edgecolor="white")
ax.set(xlabel="log₁₀ численности, человек",ylabel="Число стран и территорий")
save("distribution")
fig,ax=plt.subplots(figsize=(7,3.7))
annual=df.groupby("year").value.median()
ax.plot(annual.index,annual/1e6,label="Годовая медиана",color="#225588")
ax.plot(annual.index,annual.rolling(5).mean()/1e6,label="Среднее за 5 лет",color="#bb6633")
ax.set(xlabel="Год",ylabel="Млн человек");ax.legend()
save("annual")
fig,ax=plt.subplots(figsize=(7,3.7))
for label,g in clusters.groupby("cluster"):
    ax.scatter(g.log_population/np.log(10),g.growth5,label=f"Кластер {label}",alpha=.72,s=24)
ax.set(xlabel="log₁₀ численности в 2019 г.",ylabel="Средний лог-темп, % в год");ax.legend()
save("clusters")
fig,ax=plt.subplots(figsize=(7,3.7))
sw=df[(df.country_code=="SWE") & (df.year>=2014)]
ax.plot(sw.year,sw.value/1e6,"o-",label="Наблюдения")
sw=test[test.country_code=="SWE"]
for col,label in [("last","Последнее значение"),("drift","Пятилетний темп"),("ridge","Ridge")]:
    origin=float(df[(df.country_code=="SWE") & (df.year==2019)].value.iloc[0])/1e6
    ax.plot([2019]+sw.year.tolist(),[origin]+(sw[col]/1e6).tolist(),label=label)
ax.axvline(2019,color="gray",linestyle=":")
ax.set(xlabel="Год",ylabel="Млн человек");ax.legend(fontsize=9)
save("sweden")
fig,ax=plt.subplots(figsize=(7,3.7))
metrics=json.loads((root/"results/metrics.json").read_text())
names=["Последнее","Темп","Ridge"]
ax.bar(names,[metrics["test"][k]["mae"]/1e6 for k in ["last","drift","ridge"]],color=["#999999","#4477aa","#dd8855"])
ax.set(ylabel="MAE, млн человек",title="Проверка 2020–2024")
save("errors")
fig,ax=plt.subplots(figsize=(7,3.7))
ax.scatter(clusters.log_population/np.log(10),clusters.growth5,s=22,alpha=.7,color="#4477aa")
ax.set(xlabel="log₁₀ численности",ylabel="Лог-темп за 5 лет, %")
save("correlation")
fig,ax=plt.subplots(figsize=(7,3.7))
annual=df.groupby("year").value.median()
trend=annual.rolling(5,center=True).mean().dropna()
ax.plot(trend.index,(annual.loc[trend.index]-trend)/1000,color="#4477aa")
ax.axhline(0,color="gray",linewidth=1)
ax.set(xlabel="Год",ylabel="Отклонение от сглаживания, тыс.")
save("residual")
fig,ax=plt.subplots(figsize=(7,3.7))
z=StandardScaler().fit_transform(clusters[["log_population","growth5"]])
pc=PCA().fit_transform(z)
for label in sorted(clusters.cluster.unique()):
    mask=clusters.cluster.to_numpy()==label
    ax.scatter(pc[mask,0],pc[mask,1],label=f"Кластер {label}",s=22,alpha=.75)
ax.set(xlabel="Первая главная компонента",ylabel="Вторая главная компонента");ax.legend()
save("pca")

def diagram(name, boxes, arrows, figsize):
    fig,ax=plt.subplots(figsize=figsize)
    ax.set_xlim(0,1);ax.set_ylim(0,1);ax.axis("off")
    for key,(x,y,w,h,title,body) in boxes.items():
        ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0.008",
                     linewidth=1.3,edgecolor="#315879",facecolor="#f0f5fa"))
        ax.text(x+w/2,y+h-.035,title,ha="center",va="top",weight="bold",fontsize=11)
        ax.text(x+.018,y+h-.085,body,ha="left",va="top",fontsize=9.5,linespacing=1.35)
    for a,b,lab in arrows:
        ax.add_patch(FancyArrowPatch(a,b,arrowstyle="-|>",mutation_scale=12,color="#315879",linewidth=1.3))
        if lab:
            ax.text((a[0]+b[0])/2,(a[1]+b[1])/2+.015,lab,ha="center",fontsize=9,
                    bbox={"facecolor":"white","edgecolor":"none","pad":1})
    save(name)

diagram("er",{
 "d":(.03,.61,.27,.25,"datasets","PK dataset_id\nname"),
 "c":(.03,.12,.27,.34,"countries","PK country_code\nname\nregion\nincome_group"),
 "i":(.69,.61,.28,.25,"indicators","PK indicator_code\nname"),
 "o":(.37,.14,.26,.38,"observations","PK/FK dataset_id\nPK/FK country_code\nPK/FK indicator_code\nPK year\nvalue"),
},[((.165,.61),(.40,.52),"1 : N"),((.30,.29),(.37,.29),"1 : N"),((.69,.67),(.60,.52),"1 : N")],(8,4.5))
diagram("architecture",{
 "data":(.03,.63,.26,.26,"Данные","CSV населения\nпроверка ключей"),
 "api":(.38,.60,.25,.30,"FastAPI","валидация\nрасчёт темпа\nJSON-ответ"),
 "ui":(.72,.60,.25,.30,"Tkinter","ввод параметров\nHTTP-запрос\nвывод ответа"),
 "analysis":(.03,.12,.26,.30,"Анализ","временная проверка\nклассификация\nкластеры"),
 "db":(.38,.12,.25,.30,"SQLite","справочники\nнаблюдения\nSQL-запросы"),
},[((.29,.75),(.38,.75),""),((.72,.75),(.63,.75),"HTTP"),((.16,.63),(.16,.42),""),((.29,.27),(.38,.27),"")],(8,4.5))
fig,ax=plt.subplots(figsize=(7,3.8))
ax.set_xlim(0,1);ax.set_ylim(0,1);ax.axis("off")
for x,title in [(.15,"Клиент"),(.5,"API"),(.85,"Данные")]:
    ax.text(x,.94,title,ha="center",weight="bold")
    ax.plot([x,x],[.86,.06],"--",color="gray",linewidth=1)
for y,x1,x2,label in [(.78,.15,.5,"1. POST /predict"),(.60,.5,.85,"2. Выбор истории"),
                       (.43,.85,.5,"3. Шесть значений"),(.20,.5,.15,"5. JSON")]:
    ax.add_patch(FancyArrowPatch((x1,y),(x2,y),arrowstyle="-|>",mutation_scale=12,color="#315879"))
    ax.text((x1+x2)/2,y+.025,label,ha="center",fontsize=9)
ax.text(.51,.32,"4. Расчёт темпа",ha="left",fontsize=9)
save("sequence")
