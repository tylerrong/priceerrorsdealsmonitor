"""
Simple Flask dashboard for the Kerkava deal monitor.
"""
from flask import Flask, jsonify, render_template_string
from flask_cors import CORS
from db.repository import get_recent_deals, get_stats
from config import FLASK_PORT

app = Flask(__name__)
CORS(app)

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Kerkava Deal Monitor</title>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body { font-family: system-ui, sans-serif; background: #0f172a; color: #e2e8f0; margin: 0; padding: 20px; }
        h1 { color: #f59e0b; }
        .stats { display: flex; gap: 20px; margin-bottom: 24px; flex-wrap: wrap; }
        .stat { background: #1e293b; padding: 16px 24px; border-radius: 10px; text-align: center; }
        .stat .num { font-size: 2em; font-weight: bold; color: #f59e0b; }
        .stat .label { font-size: 0.85em; color: #94a3b8; }
        .deals { display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 16px; }
        .deal { background: #1e293b; border-radius: 10px; padding: 16px; border-left: 4px solid #f59e0b; }
        .deal .discount { font-size: 1.4em; font-weight: bold; color: #ef4444; }
        .deal .title { font-weight: 600; margin: 6px 0; }
        .deal .shop { color: #94a3b8; font-size: 0.85em; }
        .deal .price { color: #4ade80; font-weight: 600; margin: 4px 0; }
        .deal a { color: #60a5fa; text-decoration: none; font-size: 0.85em; }
        .deal a:hover { text-decoration: underline; }
    </style>
</head>
<body>
    <h1>🔥 Kerkava Deal Monitor</h1>
    <div class="stats" id="stats"></div>
    <div class="deals" id="deals"></div>
    <script>
        async function load() {
            const [stats, deals] = await Promise.all([
                fetch('/api/stats').then(r => r.json()),
                fetch('/api/deals').then(r => r.json())
            ]);
            document.getElementById('stats').innerHTML = `
                <div class="stat"><div class="num">${stats.total_deals}</div><div class="label">Total Deals</div></div>
                <div class="stat"><div class="num">${stats.available_deals}</div><div class="label">Available</div></div>
                <div class="stat"><div class="num">${stats.last_crawl ? new Date(stats.last_crawl).toLocaleTimeString() : 'Never'}</div><div class="label">Last Crawl</div></div>
            `;
            document.getElementById('deals').innerHTML = deals.map(d => `
                <div class="deal">
                    <div class="discount">-${Math.round(d.discount_pct)}%</div>
                    <div class="title">${d.title}</div>
                    <div class="shop">${d.shop_name || ''} ${d.category ? '• ' + d.category : ''}</div>
                    <div class="price">$${d.current_price?.toFixed(2)} <span style="color:#94a3b8;text-decoration:line-through;font-weight:normal">$${d.regular_price?.toFixed(2)}</span></div>
                    <a href="${d.url}" target="_blank">View Deal →</a>
                </div>
            `).join('');
        }
        load();
    </script>
</body>
</html>
"""


@app.route("/")
def index():
    return render_template_string(HTML)


@app.route("/api/deals")
def api_deals():
    return jsonify(get_recent_deals(limit=100))


@app.route("/api/stats")
def api_stats():
    return jsonify(get_stats())


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=FLASK_PORT, debug=False)
