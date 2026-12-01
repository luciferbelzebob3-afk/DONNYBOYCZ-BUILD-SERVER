"""Tree-sitter syntax audit; no semantic or preprocessing claims."""
from pathlib import Path
from collections import Counter
def walk(node):
    stack=[node]
    while stack:
        n=stack.pop()
        yield n
        stack.extend(reversed(n.children))
def analyze(root,rows):
    from tree_sitter import Language,Parser
    import tree_sitter_c,tree_sitter_cpp
    from coverage import UI_ARGS
    parsers={False:Parser(Language(tree_sitter_c.language())),True:Parser(Language(tree_sitter_cpp.language()))}
    grouped={}
    for row in rows:grouped.setdefault(row["path"],[]).append(row)
    report={"files":[],"semantic_verified":False}
    for path in sorted(root.rglob("*")):
        if path.is_symlink() or not path.is_file() or path.suffix not in {".c",".h",".cpp",".hpp",".cc"}:continue
        name=path.relative_to(root).as_posix()
        if ".git" in path.relative_to(root).parts:continue
        data=path.read_bytes();text=data.decode("utf-8")
        tree=parsers[path.suffix in {".cpp",".hpp",".cc"}].parse(data)
        nodes={(n.start_byte,n.end_byte):n for n in walk(tree.root_node) if n.type=="string_literal"}
        matched=set()
        for row in grouped.get(name,[]):
            key=(len(text[:row["start"]].encode()),len(text[:row["end"]].encode()))
            node=nodes.get(key)
            if node is None:
                if row["decision"]=="ui":row.update(decision="pending",reason="syntax_literal_not_matched")
                continue
            matched.add(key)
            parent=node.parent
            if parent and parent.type=="argument_list" and parent.parent.type=="call_expression":
                call=parent.parent
                fn=call.child_by_field_name("function")
                arg=next((i for i,n in enumerate(parent.named_children) if n==node),-1)
                name_fn=fn.text.decode() if fn and fn.type=="identifier" else ""
                if not tree.root_node.has_error and (UI_ARGS.get(name_fn,-99)==arg or (name_fn=="dialog_message_set_buttons" and arg in (1,2,3))):
                    row.update(decision="ui",reason="ast_direct_ui_argument",call=name_fn,argument=arg)
                elif row.get("reason")=="direct_ui_argument":
                    row.update(decision="pending",reason="ast_unconfirmed_argument")
            elif row.get("reason")=="direct_ui_argument":
                row.update(decision="pending",reason="ast_complex_expression")
            if parent and parent.type=="concatenated_string":
                row.update(decision="pending",reason="adjacent_literals_need_group_review")
            if tree.root_node.has_error and row["decision"]=="ui":
                row.update(decision="pending",reason="syntax_parse_error")
        report["files"].append({"path":name,"parse_error":tree.root_node.has_error,"ast_literals":len(nodes),"matched":len(matched),"unmatched":len(nodes)-len(matched)})
    report["parse_errors"]=sum(f["parse_error"] for f in report["files"])
    report["unmatched_literals"]=sum(f["unmatched"] for f in report["files"])
    return report
