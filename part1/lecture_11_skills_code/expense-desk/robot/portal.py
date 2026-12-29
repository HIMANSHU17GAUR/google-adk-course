"""An old web page of a customer. It has no API and no export, only this page. Start: python -m robot.portal"""

import os

import uvicorn
from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse, RedirectResponse

app = FastAPI()
invoices = []
NEWS = os.environ.get("NEWS", "The portal is closed on 31 January.")
STYLE = """<style>body{font:17px Georgia;margin:0;background:#e9e4d6}h1{background:#6b2f2f;color:#fff;margin:0;padding:14px 28px;
font-size:24px}main{padding:22px 28px;max-width:860px}label{display:block;margin:13px 0 4px}input,select{font:17px Georgia;
padding:6px;width:330px}button{font:17px Georgia;padding:8px 22px;margin:22px 14px 0 0}td,th{padding:7px 18px 7px 0;
text-align:left}.news{background:#fff8d8;padding:9px 14px;border:1px solid #cbb}</style>"""


def page(body: str) -> HTMLResponse:
    return HTMLResponse(f"<title>City Museum</title>{STYLE}<h1>City Museum, portal for suppliers</h1><main>"
                        f"<p class=news>News: {NEWS}</p>{body}</main>")


@app.get("/")
def start():
    rows = "".join(f"<tr><td>{i['number']}<td>{i['date']}<td>{i['euros']}<td>{i['department']}<td>{i['status']}</tr>"
                   for i in invoices) or "<tr><td colspan=5>No invoices yet.</tr>"
    return page(f"<p><a href=/new>Enter a new invoice</a></p><table><tr><th>Number<th>Date<th>Euros<th>Department"
                f"<th>Status</tr>{rows}</table>")


@app.get("/new")
def new():
    return page("""<form method=post action=/save><label>Number of the invoice</label><input name=number>
<label>Date, day.month.year</label><input name=date><label>Euros</label><input name=euros>
<label>Department</label><select name=department><option>please choose<option>Archive<option>Exhibitions<option>Museum shop
</select><br><button name=status value=draft>Save as draft</button><button name=status value=sent>Send for payment</button>
</form>""")


@app.post("/save")
def save(number: str = Form(""), date: str = Form(""), euros: str = Form(""), department: str = Form(""),
         status: str = Form("")):
    invoices.append({"number": number, "date": date, "euros": euros, "department": department, "status": status})
    return RedirectResponse("/", status_code=303)


@app.get("/data")
def data():
    return invoices


if __name__ == "__main__":
    uvicorn.run(app, port=8907, log_level="warning")
