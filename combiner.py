from pathlib import Path
import re

html = Path("index.html").read_text(encoding="utf-8")
css = Path("style.css").read_text(encoding="utf-8")
js = Path("script.js").read_text(encoding="utf-8").replace("</script>", "<\\/script>")

# lambda verhindert, dass Backslashes in CSS/JS von re.sub interpretiert werden
html = re.sub(
    r'<link[^>]+href=["\']style\.css["\'][^>]*>',
    lambda _: f"<style>\n{css}\n</style>",
    html,
    flags=re.IGNORECASE,
)

html = re.sub(
    r'<script[^>]+src=["\']script\.js["\'][^>]*>\s*</script>',
    lambda _: f"<script>\n{js}\n</script>",
    html,
    flags=re.IGNORECASE,
)

Path("PokerTracker.html").write_text(html, encoding="utf-8")
print("Fertig: PokerTracker.html")
