"""Local administrative UI. Run with Python including Tk support."""
import json
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
from batch_audit import plan, apply, digest, stats, load, write

ROOT=Path(__file__).resolve().parents[1]

class Admin(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Vanguard Archive Admin Center")
        self.geometry("1100x720")
        self.catalog=load(ROOT/"community/catalog.json")
        self.pending=load(ROOT/"community/catalog-pending.json")
        self.batch=None
        self.report=None
        self.decisions={}
        self.history=[]
        self.tabs=ttk.Notebook(self)
        self.tabs.pack(fill="both",expand=True)
        self.pages={}
        for name in ("Dashboard","Importação e auditoria","Cartas e arquétipos","Histórico"):
            page=ttk.Frame(self.tabs,padding=12)
            self.tabs.add(page,text=name)
            self.pages[name]=page
        self.dashboard=tk.Text(self.pages["Dashboard"],height=20)
        self.dashboard.pack(fill="both",expand=True)
        p=self.pages["Importação e auditoria"]
        bar=ttk.Frame(p);bar.pack(fill="x")
        for label,fn in (("Abrir lote",self.open_batch),("Aprovar",lambda:self.decide("approve")),("Rejeitar",lambda:self.decide("reject")),("Exportar relatório",self.export_report),("Gerar catálogo revisado",self.generate)):
            ttk.Button(bar,text=label,command=fn).pack(side="left",padx=3)
        self.review=self.tree(p,("status","code","name","decision"))
        self.review.bind("<<TreeviewSelect>>",self.detail)
        self.details=tk.Text(p,height=10);self.details.pack(fill="x")
        p=self.pages["Cartas e arquétipos"]
        self.query=tk.StringVar()
        ttk.Entry(p,textvariable=self.query).pack(fill="x")
        self.query.trace_add("write",lambda *_:self.refresh_cards())
        ttk.Button(p,text="Preparar edição editorial",command=self.edit).pack(anchor="w")
        ttk.Button(p,text="Exportar catálogo atual",command=lambda:self.save(self.catalog)).pack(anchor="w")
        self.cards=self.tree(p,("code","name","nation","archetype","edition"))
        self.log=tk.Text(self.pages["Histórico"]);self.log.pack(fill="both",expand=True)
        ttk.Button(self.pages["Histórico"],text="Exportar histórico da sessão",command=lambda:self.save(self.history)).pack()
        self.refresh()
    def tree(self,p,cols):
        frame=ttk.Frame(p);frame.pack(fill="both",expand=True)
        t=ttk.Treeview(frame,columns=cols,show="headings",selectmode="browse")
        for c in cols:t.heading(c,text=c);t.column(c,width=150)
        s=ttk.Scrollbar(frame,command=t.yview);t.configure(yscrollcommand=s.set)
        s.pack(side="right",fill="y");t.pack(fill="both",expand=True)
        return t
    def event(self,action,**data):
        from datetime import datetime,timezone
        self.history.append(dict(time=datetime.now(timezone.utc).isoformat(),action=action,**data))
        self.log.delete("1.0","end");self.log.insert("end",json.dumps(self.history,ensure_ascii=False,indent=2))
    def refresh(self):
        self.dashboard.delete("1.0","end");self.dashboard.insert("end",json.dumps(stats(self.catalog["cards"]),ensure_ascii=False,indent=2))
        self.refresh_cards()
    def refresh_cards(self):
        self.cards.delete(*self.cards.get_children())
        q=self.query.get().casefold()
        for i,c in enumerate(self.catalog["cards"]):
            vals=[c.get(k,"") for k in ("code","name","nation","archetype","edition")]
            if q in " ".join(map(str,vals)).casefold():self.cards.insert("","end",iid=str(i),values=vals)
    def start(self,b):
        report=plan(self.catalog,self.pending,b)
        self.batch=b;self.report=report;self.decisions={}
        self.review.delete(*self.review.get_children())
        for e in report["entries"]:
            self.review.insert("","end",iid=e["id"],values=(e["status"],e["candidate"]["code"],e["candidate"]["name"],""))
        self.details.delete("1.0","end");self.details.insert("end",json.dumps({"statuses":report["statuses"],"rejected":report["rejected"],"duplicates":report["duplicates"]},ensure_ascii=False,indent=2))
        self.event("audit",reportHash=digest(report))
    def open_batch(self):
        p=filedialog.askopenfilename(filetypes=[("JSON","*.json")])
        if p:
            try:self.start(load(Path(p)))
            except Exception as e:messagebox.showerror("Erro",str(e))
    def selected(self):
        s=self.review.selection()
        return next((e for e in (self.report or {}).get("entries",[]) if s and e["id"]==s[0]),None)
    def detail(self,_=None):
        e=self.selected()
        if e:self.details.delete("1.0","end");self.details.insert("end",json.dumps(e,ensure_ascii=False,indent=2))
    def decide(self,action):
        e=self.selected()
        if not e:return
        if action=="approve" and e["status"] not in ("new","changed"):
            messagebox.showerror("Erro","Registro não elegível");return
        evidence=note=""
        if action=="approve":
            evidence=simpledialog.askstring("Fonte","URL oficial")
            note=simpledialog.askstring("Revisão","Justificativa")
            if not evidence or not note:return
        self.decisions[e["id"]]=dict(id=e["id"],action=action,evidence=evidence,note=note)
        self.review.set(e["id"],"decision",action)
        self.event("decision",id=e["id"],decision=action)
    def edit(self):
        s=self.cards.selection()
        if not s:return
        c=dict(self.catalog["cards"][int(s[0])])
        a=simpledialog.askstring("Arquétipo","Arquétipo editorial",initialvalue=c.get("archetype") or "")
        if a is None:return
        c["archetype"]=a
        try:self.start(dict(schemaVersion=1,authorizedExport=True,cards=[c]));self.tabs.select(self.pages["Importação e auditoria"])
        except Exception as e:messagebox.showerror("Erro",str(e))
    def save(self,data):
        p=filedialog.asksaveasfilename(defaultextension=".json")
        if not p:return False
        path=Path(p)
        if path.exists() or path.resolve() in {(ROOT/"community/catalog.json").resolve(),(ROOT/"community/catalog-pending.json").resolve()}:
            messagebox.showerror("Erro","Escolha um arquivo novo");return False
        try:write(path,data);return True
        except Exception as e:messagebox.showerror("Erro",str(e));return False
    def export_report(self):
        if self.report:self.save(self.report)
    def generate(self):
        if not self.report:return
        reviewer=simpledialog.askstring("Revisor","Identificação editorial")
        if not reviewer:return
        try:
            approval=dict(reportHash=digest(self.report),reviewer=reviewer,decisions=list(self.decisions.values()))
            result=apply(self.catalog,self.pending,self.batch,self.report,approval)
            if self.save(result):self.event("export",reportHash=digest(self.report),approval=approval,resultHash=digest(result))
        except Exception as e:messagebox.showerror("Erro",str(e))

if __name__=="__main__":Admin().mainloop()
