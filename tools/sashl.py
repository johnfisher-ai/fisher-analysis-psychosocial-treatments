"""Build-time SAS syntax highlighter, so the code page needs no CDN script."""
import re, html

KW = ("proc|run|quit|data|set|merge|by|where|if|then|else|do|end|keep|drop|rename|label|format|"
      "input|output|length|retain|array|select|when|otherwise|title|footnote|ods|libname|filename|"
      "options|model|paired|var|class|tables|selection|alpha|create|table|as|from|inner|join|on|"
      "order|group|having|getnames|datafile|dbms|replace|out|obs|noprint|plot|collin|vif|nmiss|"
      "mean|median|mode|std|and|or|not|in|missing|_null_|infile|put|sum|n|let|value|sgplot|vbar|"
      "xaxis|yaxis|freq|contents|means|univariate")

def highlight(src):
    kw = re.compile(r"\b(?:" + KW + r")\b", re.I)
    out, i, n, pending = [], 0, len(src), False
    esc = html.escape
    while i < n:
        if src.startswith("/*", i):
            j = src.find("*/", i + 2); j = n if j < 0 else j + 2
            out.append(f'<span class="sas-c">{esc(src[i:j])}</span>'); i = j; continue
        c = src[i]
        if c in "'\"":
            j = i + 1
            while j < n and src[j] != c: j += 1
            j = min(j + 1, n)
            out.append(f'<span class="sas-s">{esc(src[i:j])}</span>'); i = j; continue
        if c.isdigit() and (i == 0 or not (src[i-1].isalnum() or src[i-1] == "_")):
            j = i
            while j < n and (src[j].isdigit() or src[j] == "."): j += 1
            out.append(f'<span class="sas-n">{esc(src[i:j])}</span>'); i = j; continue
        if c.isalpha() or c == "_":
            j = i
            while j < n and (src[j].isalnum() or src[j] == "_"): j += 1
            w = src[i:j]
            if kw.fullmatch(w):
                out.append(f'<span class="sas-k">{esc(w)}</span>')
                pending = w.lower() in ("proc", "data")
            elif pending:
                out.append(f'<span class="sas-p">{esc(w)}</span>'); pending = False
            else:
                out.append(esc(w)); pending = False
            i = j; continue
        if c == ";": pending = False
        out.append(esc(c)); i += 1
    return "".join(out)
