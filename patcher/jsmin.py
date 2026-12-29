import re
import sys


def minify_js(src):
    out = []
    i = 0
    n = len(src)
    prev_sig = ""  # last significant token text
    last_char = ""
    while i < n:
        c = src[i]
        if c == "\n":
            out.append("\n")
            i += 1
            continue
        if c in " \t\r":
            # skip whitespace run; decide later whether to emit a single space
            j = i
            while j < n and src[j] in " \t\r":
                j += 1
            nxt = src[j] if j < n else ""
            if nxt == "\n" or nxt == "":
                i = j
                continue
            # emit space only if needed between word chars or to avoid ++ / --
            if last_char and (re.match(r"[A-Za-z0-9_$]", last_char) and re.match(r"[A-Za-z0-9_$]", nxt)):
                out.append(" ")
            elif last_char in "+-" and nxt == last_char:
                out.append(" ")
            elif last_char == "/" and nxt in "/*":
                out.append(" ")
            i = j
            continue
        if c == "/" and i + 1 < n and src[i + 1] == "/":
            j = src.find("\n", i)
            if j < 0:
                j = n
            i = j
            continue
        if c == "/" and i + 1 < n and src[i + 1] == "*":
            j = src.find("*/", i + 2)
            j = n if j < 0 else j + 2
            tok = src[i:j]
            if tok.startswith("/*__"):
                out.append(tok)
                last_char = tok[-1]
            i = j
            continue
        if c in "\"'`":
            q = c
            j = i + 1
            while j < n:
                if src[j] == "\\":
                    j += 2
                    continue
                if src[j] == q:
                    j += 1
                    break
                j += 1
            tok = src[i:j]
            out.append(tok)
            last_char = tok[-1]
            prev_sig = tok
            i = j
            continue
        if c == "/" and re.search(r"(^|[\(\[{,;:=!&|?+\-*%<>]|\breturn|\btypeof|\bcase|\bin|\bof|\bnew|\bdelete|\bvoid|\binstanceof)\s*$", "".join(out[-20:])):
            # regex literal
            j = i + 1
            in_class = False
            while j < n:
                ch = src[j]
                if ch == "\\":
                    j += 2
                    continue
                if ch == "[":
                    in_class = True
                elif ch == "]":
                    in_class = False
                elif ch == "/" and not in_class:
                    j += 1
                    break
                elif ch == "\n":
                    break
                j += 1
            while j < n and src[j].isalpha():
                j += 1
            tok = src[i:j]
            out.append(tok)
            last_char = tok[-1]
            prev_sig = tok
            i = j
            continue
        # word
        m = re.match(r"[A-Za-z0-9_$]+", src[i:])
        if m:
            tok = m.group(0)
            out.append(tok)
            last_char = tok[-1]
            prev_sig = tok
            i += len(tok)
            continue
        # other char (punctuator)
        out.append(c)
        last_char = c
        prev_sig = c
        i += 1
    res = "".join(out)
    res = re.sub(r"\n+", "\n", res)
    return res


if __name__ == "__main__":
    src = open(sys.argv[1], encoding="utf-8").read()
    m = minify_js(src)
    open(sys.argv[2], "w", encoding="utf-8").write(m)
    print("in", len(src), "out", len(m))
