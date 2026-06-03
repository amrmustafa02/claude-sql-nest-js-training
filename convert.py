import markdown, re, os

with open('database_design_summary.md') as f:
    md = f.read()

# Inline SVG: replace ![alt](file.svg) with the SVG file contents
def repl(m):
    fn = m.group(2)
    if fn.endswith('.svg') and os.path.exists(fn):
        with open(fn) as s:
            svg = s.read()
        return f'<div class="diagram">{svg}</div>'
    return m.group(0)

md = re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', repl, md)

body = markdown.markdown(md, extensions=['tables','fenced_code','toc','sane_lists'])

html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Database Design — Summary</title>
<style>
  :root {{ --blue:#1a73e8; --ink:#202124; --muted:#5f6368; --line:#e0e3e7; --bg:#fff; --code-bg:#f6f8fa; }}
  * {{ box-sizing:border-box; }}
  body {{ font-family:-apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif; color:var(--ink);
         line-height:1.65; max-width:880px; margin:0 auto; padding:48px 28px; background:var(--bg); }}
  h1 {{ font-size:2rem; border-bottom:3px solid var(--blue); padding-bottom:.4em; }}
  h2 {{ font-size:1.5rem; margin-top:2.2em; color:var(--blue); border-bottom:1px solid var(--line); padding-bottom:.3em; }}
  h3 {{ font-size:1.2rem; margin-top:1.6em; }}
  h4 {{ font-size:1.05rem; margin-top:1.3em; color:var(--muted); }}
  p, li {{ font-size:1rem; }}
  code {{ background:var(--code-bg); padding:.15em .4em; border-radius:4px; font-size:.9em;
          font-family:SFMono-Regular,Consolas,Menlo,monospace; }}
  pre {{ background:var(--code-bg); padding:16px; border-radius:8px; overflow-x:auto; border:1px solid var(--line); }}
  pre code {{ background:none; padding:0; font-size:.88em; line-height:1.5; }}
  table {{ border-collapse:collapse; width:100%; margin:1.2em 0; font-size:.94rem; }}
  th, td {{ border:1px solid var(--line); padding:8px 12px; text-align:left; }}
  th {{ background:#eef3fc; font-weight:600; }}
  tr:nth-child(even) td {{ background:#fafbfc; }}
  blockquote {{ border-left:4px solid var(--blue); margin:1.2em 0; padding:.4em 1.2em; background:#f8faff;
                color:#33373b; border-radius:0 6px 6px 0; }}
  .diagram {{ text-align:center; margin:1.5em 0; }}
  .diagram svg {{ max-width:100%; height:auto; border:1px solid var(--line); border-radius:8px; padding:8px; background:#fff; }}
  hr {{ border:none; border-top:1px solid var(--line); margin:2.5em 0; }}
  a {{ color:var(--blue); }}
</style>
</head>
<body>
{body}
</body>
</html>'''

with open('database_design_summary.html','w') as f:
    f.write(html)
print("done, size:", len(html))
