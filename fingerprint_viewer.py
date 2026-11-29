"""Standalone Tkinter browser for the shared fingerprint database."""
import json
import tkinter as tk
from tkinter import ttk, messagebox
from fingerprint_db import fingerprint_db
from fingerprint import Fingerprint

BG = '#151426'
PANEL = '#25263B'
FG = '#E6E6F5'
YELLOW = '#FCD92E'


def make_tree(parent, columns):
    frame = ttk.Frame(parent)
    tree = ttk.Treeview(frame, columns=[c[0] for c in columns], show='headings', selectmode='browse')
    for key, title, width in columns:
        tree.heading(key, text=title)
        tree.column(key, width=width, minwidth=45, stretch=True)
    scroll = ttk.Scrollbar(frame, orient='vertical', command=tree.yview)
    tree.configure(yscrollcommand=scroll.set)
    tree.pack(side='left', fill='both', expand=True)
    scroll.pack(side='right', fill='y')
    return frame, tree


def set_text(widget, value):
    widget.configure(state='normal')
    widget.delete('1.0', 'end')
    widget.insert('1.0', value)
    widget.configure(state='disabled')


def json_text(parent, height=10):
    frame = ttk.Frame(parent)
    widget = tk.Text(frame, height=height, bg=PANEL, fg=FG, insertbackground=FG,
                     font=('Consolas', 10), wrap='none', undo=True, relief='flat')
    sy = ttk.Scrollbar(frame, command=widget.yview)
    sx = ttk.Scrollbar(frame, orient='horizontal', command=widget.xview)
    widget.configure(yscrollcommand=sy.set, xscrollcommand=sx.set)
    widget.grid(row=0, column=0, sticky='nsew')
    sy.grid(row=0, column=1, sticky='ns')
    sx.grid(row=1, column=0, sticky='ew')
    frame.rowconfigure(0, weight=1)
    frame.columnconfigure(0, weight=1)
    return frame, widget


def parse_fingerprint(raw):
    data = json.loads(raw)
    if not isinstance(data, dict) or not isinstance(data.get('proficiency'), list):
        raise ValueError('Expected a JSON object containing a proficiency list.')
    for entry in data['proficiency']:
        if not isinstance(entry, dict) or not {'hero_id', 'level'} <= entry.keys():
            raise ValueError('Each hero needs hero_id and level.')
    fp = Fingerprint()
    fp.create_fingerprint(data)
    fp.quality = fp.get_quality_score()
    if not fp.proficiency:
        raise ValueError('The proficiency list is empty.')
    return fp


def export_profile(profile):
    return {'id': profile['id'], 'name': profile['name'], 'proficiency': [
        {'hero_id': int(h), **d} for h, d in sorted(profile['proficiency'].items(), key=lambda x: (-x[1]['level'], -x[1]['points'], int(x[0])))]}


class FingerprintViewer:
    def __init__(self, root):
        self.root = root
        self.db = fingerprint_db
        self.profiles = {}
        root.title('Fingerprint Database Viewer')
        root.geometry('1100x720')
        root.minsize(800, 520)
        root.configure(bg=BG)
        style = ttk.Style(root)
        style.theme_use('clam')
        style.configure('.', background=BG, foreground=FG, fieldbackground=PANEL, font=('Segoe UI', 10))
        style.configure('TButton', background=PANEL, padding=7)
        style.map('TButton', background=[('active', '#393B56')])
        style.configure('Treeview', background=PANEL, fieldbackground=PANEL, foreground=FG, rowheight=26)
        style.configure('Treeview.Heading', background=BG, foreground=FG)
        style.map('Treeview', background=[('selected', '#425785')], foreground=[('selected', '#FFFFFF')])
        style.configure('Accent.TLabel', foreground=YELLOW, font=('Segoe UI', 13, 'bold'))
        style.configure('TEntry', insertcolor=FG)
        top = ttk.Frame(root, padding=12)
        top.pack(fill='x')
        ttk.Label(top, text='Fingerprint Database', style='Accent.TLabel').pack(side='left')
        ttk.Button(top, text='Find Matches (JSON)', command=self.match_dialog).pack(side='right', padx=4)
        ttk.Button(top, text='Refresh', command=self.refresh).pack(side='right', padx=4)
        ttk.Label(root, text=str(self.db.db_path), padding=(12, 0, 12, 8)).pack(fill='x')
        pane = ttk.Panedwindow(root, orient='horizontal')
        pane.pack(fill='both', expand=True, padx=12, pady=(0, 8))
        left = ttk.Frame(pane, padding=5)
        right = ttk.Frame(pane, padding=5)
        pane.add(left, weight=2)
        pane.add(right, weight=3)
        self.search = tk.StringVar()
        ttk.Label(left, text='Search player name or ID').pack(anchor='w')
        ttk.Entry(left, textvariable=self.search).pack(fill='x', pady=(3, 8))
        frame, self.players = make_tree(left, [
            ('id', 'ID', 55),
            ('name', 'Player', 185),
            ('heroes', 'Heroes', 65),
            ('quality', 'Quality', 85)
        ])
        frame.pack(fill='both', expand=True)
        self.players.bind('<<TreeviewSelect>>', self.show_player)
        self.search.trace_add('write', lambda *_: self.populate())
        self.title = ttk.Label(right, text='Select a player', style='Accent.TLabel')
        self.title.pack(anchor='w', pady=(0, 8))
        tabs = ttk.Notebook(right)
        tabs.pack(fill='both', expand=True)
        frame, self.heroes = make_tree(tabs, [('hero','Hero ID',100), ('level','Level',90), ('points','Points',110)])
        tabs.add(frame, text='Proficiency')
        frame, self.raw = json_text(tabs)
        tabs.add(frame, text='Raw JSON')
        self.raw.configure(state='disabled')
        ttk.Button(right, text='Copy player JSON', command=self.copy_json).pack(anchor='e', pady=5)
        self.status = ttk.Label(root, padding=(12, 5))
        self.status.pack(fill='x')
        self.refresh()

    def refresh(self):
        try:
            self.profiles = self.db.load_all_fingerprints()

            for p in self.profiles.values():
                fp = Fingerprint()
                fp.proficiency = p['proficiency']
                fp.quality = fp.get_quality_score()
                p['quality'] = fp.quality

            self.populate()

        except Exception as exc:
            messagebox.showerror(
                'Database error', str(exc), parent=self.root
            )

    def populate(self):
        selected = self.players.selection()
        query = self.search.get().strip().casefold()
        self.players.delete(*self.players.get_children())
        for p in sorted(self.profiles.values(), key=lambda x: (x['name'].casefold(), x['id'])):
            if query and query not in p['name'].casefold() and query not in str(p['id']):
                continue
            self.players.insert(
            '', 'end',
            iid=str(p['id']),
            values=(
                p['id'],
                p['name'],
                len(p['proficiency']),
                p['quality']
            )
        )
        if selected and self.players.exists(selected[0]):
            self.players.selection_set(selected[0])
        self.show_player()
        self.status.configure(text=f'{len(self.profiles)} stored players | {len(self.players.get_children())} displayed')

    def show_player(self, _event=None):
        self.heroes.delete(*self.heroes.get_children())
        selected = self.players.selection()
        if not selected:
            self.title.configure(text='Select a player')
            set_text(self.raw, '')
            return
        p = self.profiles[int(selected[0])]
        self.title.configure(
            text=f"{p['name']}  |  ID {p['id']}  |  Quality: {p['quality']:,}"
        )
        data = export_profile(p)
        for h in data['proficiency']:
            self.heroes.insert('', 'end', values=(h['hero_id'], h['level'], h['points']))
        set_text(self.raw, json.dumps(data, indent=4, ensure_ascii=False))

    def copy_json(self):
        value = self.raw.get('1.0', 'end-1c')
        if value:
            self.root.clipboard_clear()
            self.root.clipboard_append(value)

    def match_dialog(self):
        win = tk.Toplevel(self.root, bg=BG)
        win.title('Find matching fingerprints')
        win.geometry('1000x760')
        win.minsize(700, 550)
        body = ttk.Frame(win, padding=12)
        body.pack(fill='both', expand=True)
        ttk.Label(body, text='Paste player JSON', style='Accent.TLabel').pack(anchor='w')
        frame, entry = json_text(body, 12)
        frame.pack(fill='both', expand=True, pady=6)
        bar = ttk.Frame(body)
        bar.pack(fill='x', pady=5)
        threshold = tk.StringVar(value='85')
        ttk.Label(bar, text='Minimum score (%)').pack(side='left')
        ttk.Entry(bar, textvariable=threshold, width=7).pack(side='left', padx=6)
        summary = ttk.Label(body, text='No search performed')
        summary.pack(anchor='w', pady=4)
        frame, results = make_tree(body, [('id','ID',55), ('name','Player',200), ('score','Score (%)',100), ('growth','Heroes grown',100), ('new','New heroes',100)])
        frame.pack(fill='both', expand=True)
        ttk.Label(body, text='Selected match details').pack(anchor='w', pady=(8, 3))
        frame, detail = json_text(body, 8)
        frame.pack(fill='both', expand=True)
        detail.configure(state='disabled')
        matches = {}

        def inspect(_event=None):
            selected = results.selection()
            if not selected:
                set_text(detail, '')
                return
            m = matches[selected[0]]
            set_text(detail, json.dumps(m, indent=4, ensure_ascii=False))

        def run():
            results.delete(*results.get_children())
            matches.clear()
            set_text(detail, '')
            try:
                limit = float(threshold.get())
                if not 0 <= limit <= 100:
                    raise ValueError('Threshold must be between 0 and 100.')
                fp = parse_fingerprint(entry.get('1.0', 'end-1c'))
                found = self.db.find_matches(fp, limit)
                for m in found:
                    key = str(m['id'])
                    matches[key] = m
                    results.insert('', 'end', iid=key, values=(m['id'], m['name'], f"{m['score']:.2f}", sum(v > 0 for v in m['growth'].values()), len(m['new_heroes'])))
                summary.configure(text=f'{len(found)} compatible candidates | {len(fp.proficiency)} input heroes | threshold {limit:g}%')
                if found:
                    results.selection_set(str(found[0]['id']))
                    inspect()
            except Exception as exc:
                summary.configure(text='Search failed')
                messagebox.showerror('Invalid input or database error', str(exc), parent=win)

        def open_player():
            selected = results.selection()
            if selected:
                self.search.set('')
                self.refresh()
                if self.players.exists(selected[0]):
                    self.players.selection_set(selected[0])
                    self.players.see(selected[0])
                    self.show_player()
                    self.root.lift()

        ttk.Button(bar, text='Search Database', command=run).pack(side='left', padx=5)
        ttk.Button(bar, text='Clear', command=lambda: entry.delete('1.0', 'end')).pack(side='left')
        ttk.Button(bar, text='View Stored Player', command=open_player).pack(side='right')
        results.bind('<<TreeviewSelect>>', inspect)
        entry.focus_set()


if __name__ == '__main__':
    root = tk.Tk()
    FingerprintViewer(root)
    root.mainloop()
