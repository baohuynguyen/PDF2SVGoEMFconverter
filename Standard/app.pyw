import sys
sys.dont_write_bytecode = True
import os
import queue
import threading
def startup_error(message):
    import ctypes
    ctypes.windll.user32.MessageBoxW(None, message, "PDF converter setup", 16)
    raise SystemExit(1)

if sys.version_info < (3,9):
    startup_error("Detected Python " + sys.version.split()[0] + ". Install Python 3.9 or newer with Tkinter.")
try:
    import tkinter as tk
    from tkinter import ttk, filedialog, messagebox
    from tkinter.scrolledtext import ScrolledText
except ImportError:
    startup_error("Tkinter is unavailable. Repair Python and enable the Tcl/Tk and IDLE component.")
from converter import ROOT, Path, batch, destination, diagnostics, python_info

try:
    root = tk.Tk()
except tk.TclError as exc:
    startup_error(f"Cannot start Tkinter. Repair the Python Tcl/Tk installation.\n{exc}")
root.title("PDF → SVG / EMF")
root.geometry("760x590")
root.minsize(640,460)
root.configure(bg="#f4f6fa")
root.option_add("*Font", "{Segoe UI} 10")
style = ttk.Style()
style.configure("TButton", padding=(10,5), font=("Segoe UI",10))
style.configure("TFrame", background="#f4f6fa")
style.configure("TLabel", background="#f4f6fa")
style.configure("TCheckbutton", background="#f4f6fa")
main = ttk.Frame(root, padding=20)
main.pack(fill="both", expand=True)
main.columnconfigure(0,weight=1)
main.rowconfigure(1,weight=1)
main.rowconfigure(5,weight=2)
paths = []
events = queue.Queue()
busy = False
fmt = tk.StringVar(value="SVG + EMF")
spec = tk.StringVar(value="1")
crop = tk.BooleanVar()
overwrite = tk.BooleanVar()
status = tk.StringVar(value="Select PDFs to begin")
header = ttk.Frame(main)
header.grid(row=0,column=0,sticky="ew",pady=(0,10))
ttk.Label(header,text="PDF → SVG / EMF",font=("Segoe UI",17,"bold"),foreground="#153857").pack(side="left")
items = tk.Listbox(main,selectmode="extended",borderwidth=0,height=5,activestyle="none",exportselection=False)
items.grid(row=1,column=0,sticky="nsew")
scroll = ttk.Scrollbar(main,orient="horizontal",command=items.xview)
items.configure(xscrollcommand=scroll.set)
scroll.grid(row=2,column=0,sticky="ew")

def add(files):
    for file in files:
        path = Path(file).resolve()
        if path not in paths:
            paths.append(path)
            items.insert("end",f"  {path.name}     •     {path.parent}")
    set_progress(0)
    status.set(f"{len(paths)} PDF(s) selected")

def remove():
    for i in reversed(items.curselection()):
        paths.pop(i)
        items.delete(i)
    add([])

def folder():
    name = filedialog.askdirectory(initialdir=ROOT)
    if name:
        add(sorted(Path(name).glob("*.pdf")))

controls = []
for label, func in [("Remove",remove),("Add folder",folder),
                    ("Add PDFs",lambda:add(filedialog.askopenfilenames(initialdir=ROOT,filetypes=[("PDF","*.pdf")])))]:
    btn = ttk.Button(header,text=label,command=func)
    btn.pack(side="right",padx=3)
    controls.append(btn)
options = ttk.Frame(main)
options.grid(row=3,column=0,sticky="ew",pady=(12,5))
combo = ttk.Combobox(options,values=("SVG + EMF","SVG","EMF"),width=12,state="readonly",textvariable=fmt)
combo.pack(side="left")
ttk.Label(options,text="Pages").pack(side="left",padx=(16,5))
entry = ttk.Entry(options,width=10,textvariable=spec)
entry.pack(side="left")
controls.append(entry)
for label,var in [("Crop margins",crop),("Overwrite",overwrite)]:
    check = ttk.Checkbutton(options,text=label,variable=var)
    check.pack(side="left",padx=(15,0))
    controls.append(check)
ttk.Label(main,text="Pages can be 1, 2-4, 1,3 or all. Files are saved in Output.",foreground="#49617a").grid(row=4,column=0,sticky="w",pady=(0,12))
log = ScrolledText(main,height=6,wrap="word",state="disabled",borderwidth=0,padx=8,pady=8)
log.grid(row=5,column=0,sticky="nsew")
footer=ttk.Frame(main)
progress = tk.IntVar(value=0)
percent = tk.StringVar(value="0%")
strip = ttk.Frame(main)
strip.grid(row=6,column=0,sticky="ew",pady=(12,0))
ttk.Label(strip,textvariable=percent,width=6,anchor="e").pack(side="right")
ttk.Progressbar(strip,variable=progress,maximum=100).pack(side="left",fill="x",expand=True)
def set_progress(value):
    progress.set(value)
    percent.set(f"{value}%")

footer.grid(row=7,column=0,sticky="ew",pady=(14,0))
ttk.Label(footer,textvariable=status).pack(side="left")

def lock(value):
    global busy
    busy = value
    for control in controls:
        control.configure(state="disabled" if value else "normal")
    combo.configure(state="disabled" if value else "readonly")

def poll():
    global saved, skipped
    while not events.empty():
        event = events.get()
        if isinstance(event,tuple):
            set_progress(event[0])
            continue
        if isinstance(event,int):
            set_progress(100)
            status.set(f"Finished with {event} failed PDF(s)" if event else
                       f"Completed • {saved} saved • {skipped} skipped")
            lock(False)
            return
        if event.startswith("Skipped existing"):
            skipped += 1
        elif event.startswith("Page ") and " → " in event:
            saved += 1
        log.configure(state="normal")
        log.insert("end",event+"\n")
        log.see("end")
        log.configure(state="disabled")
    root.after(100,poll)

def start():
    if not paths:
        return messagebox.showinfo("PDF","Select at least one PDF file.")
    if overwrite.get() and not messagebox.askyesno("Overwrite","Replace existing files with matching names in Output?"):
        return
    args = (paths.copy(), "both" if "+" in fmt.get() else fmt.get().lower(),spec.get(),crop.get(),overwrite.get(),events.put)
    global saved, skipped
    saved = skipped = 0
    set_progress(0)
    log.configure(state="normal")
    log.delete("1.0","end")
    log.configure(state="disabled")
    lock(True)
    status.set("Converting…")
    threading.Thread(target=lambda:events.put(batch(*args, progress=lambda value: events.put((value,))))).start()
    poll()

def show():
    folder = destination()
    folder.mkdir(exist_ok=True)
    os.startfile(folder)

go = ttk.Button(footer,text="Convert",command=start)
go.pack(side="right")
controls.append(go)
ttk.Button(footer,text="Open Output",command=show).pack(side="right",padx=8)
root.protocol("WM_DELETE_WINDOW",lambda: messagebox.showinfo("PDF","Please wait until conversion finishes.") if busy else root.destroy())
add(sys.argv[1:])
system = tk.StringVar(value=python_info() + "  |  Checking Inkscape…")
ttk.Label(main,textvariable=system,foreground="#49617a").grid(row=8,column=0,sticky="w",pady=(10,0))
go.configure(state="disabled")
setup = queue.Queue()

def inspect_setup():
    try:
        setup.put((*diagnostics(), True))
    except Exception as exc:
        setup.put((python_info() + "  |  Setup required", str(exc), False))

def finish_setup():
    try:
        summary, detail, ready = setup.get_nowait()
    except queue.Empty:
        root.after(80, finish_setup)
        return
    system.set(summary)
    log.configure(state="normal")
    log.insert("end", detail + "\n")
    log.configure(state="disabled")
    if ready:
        go.configure(state="normal")
        if "Warning:" in detail:
            system.set(summary + "  |  pdfinfo fallback")
    else:
        messagebox.showerror("Setup required", detail + "\n\nRestart the converter after fixing the issue.")

threading.Thread(target=inspect_setup,daemon=True).start()
finish_setup()
root.mainloop()
