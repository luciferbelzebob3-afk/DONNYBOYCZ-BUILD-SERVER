"""Conservative single-file immutable literal flow; ambiguous uses remain pending."""
import re
MASK=re.compile(r'//[^\n]*|/\*[\s\S]*?\*/|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'')
DECL=re.compile(r'\b(?:static\s+)?const\s+char\s*\*\s*const\s+([A-Za-z_]\w*)\s*=\s*$')
def mask(text):
    return MASK.sub(lambda m:"".join("\n" if c=="\n" else " " for c in m.group()),text)
def resolve(root,rows,ui_args):
    groups={}
    for row in rows:groups.setdefault(row["path"],[]).append(row)
    for path,group in groups.items():
        if not path.endswith((".c",".cpp",".cc")):continue
        text=(root/path).read_bytes().decode("utf-8")
        clean=mask(text)
        for row in group:
            if row["decision"]!="pending":continue
            pos=row["start"];prefix=clean[max(0,pos-300):pos]
            m=DECL.search(prefix)
            if not m or not re.match(r'\s*;',text[row["end"]:]):continue
            name=m[1];decl=max(0,pos-300)+m.start(1)
            # All references must be simple direct UI arguments. Reject aliases,
            # writes, shadowing, comparisons, return values and complex expressions.
            refs=[x for x in re.finditer(r'\b'+re.escape(name)+r'\b',clean) if x.start()!=decl]
            if not refs:continue
            proven=[]
            for ref in refs:
                left=clean[max(0,ref.start()-500):ref.start()]
                call=re.search(r'\b([A-Za-z_]\w*)\s*\(([^();{}]*)$',left)
                if not call or not re.match(r'\s*[,)]',clean[ref.end():]):break
                fn=call[1];args=call[2]
                if args.rsplit(",",1)[-1].strip():break
                index=args.count(",")
                if ui_args.get(fn)!=index and not(fn=="dialog_message_set_buttons" and index in (1,2,3)):break
                proven.append(fn)
            if len(proven)==len(refs):
                # External linkage could hide other uses in other translation units.
                if not m.group().startswith("static"):continue
                row.update(decision="ui",reason="immutable_local_file_ui_only",ui_sinks=proven,max_chars=len(row["source"]))
