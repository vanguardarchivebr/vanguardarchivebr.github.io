import sqlite3
import json
from datetime import datetime, timezone
from validate_cards import audit

class Store:
    def __init__(self,path,catalog,pending):
        self.db=sqlite3.connect(path)
        self.db.execute("CREATE TABLE IF NOT EXISTS state (id INTEGER PRIMARY KEY CHECK(id=1), catalog TEXT NOT NULL)")
        self.db.execute("CREATE TABLE IF NOT EXISTS history (id INTEGER PRIMARY KEY, event TEXT NOT NULL)")
        self.pending=pending
        audit(catalog["cards"],pending["cards"])
        with self.db:
            self.db.execute("INSERT OR IGNORE INTO state VALUES(1,?)",(json.dumps(catalog),))
        audit(self.catalog()["cards"],pending["cards"])
    def catalog(self):
        return json.loads(self.db.execute("SELECT catalog FROM state WHERE id=1").fetchone()[0])
    def history(self):
        return [json.loads(x[0]) for x in self.db.execute("SELECT event FROM history ORDER BY id")]
    def event(self,action,**data):
        with self.db:self._event(action,**data)
    def _event(self,action,**data):
        self.db.execute("INSERT INTO history(event) VALUES(?)",(json.dumps(dict(time=datetime.now(timezone.utc).isoformat(),action=action,**data)),))
    def replace(self,catalog,action,**data):
        audit(catalog["cards"],self.pending["cards"])
        with self.db:
            self.db.execute("UPDATE state SET catalog=? WHERE id=1",(json.dumps(catalog),))
            self._event(action,**data)
    def backup(self):
        return {"schemaVersion":1,"catalog":self.catalog(),"history":self.history()}
    def restore(self,backup):
        if backup.get("schemaVersion")!=1 or not isinstance(backup.get("history"),list):raise ValueError("Backup inválido")
        catalog=backup["catalog"]
        audit(catalog["cards"],self.pending["cards"])
        with self.db:
            self.db.execute("UPDATE state SET catalog=? WHERE id=1",(json.dumps(catalog),))
            self._event("restore",backupHistory=backup["history"])
    def close(self):self.db.close()
