import http.server
import json
import socketserver
import threading

PORT = 8001


class LeaderboardServer(http.server.SimpleHTTPRequestHandler):
    scores = []

    def do_GET(self):
        if self.path == "/leaderboard":
            self.send_response(200)
            self.send_header("Content-type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            sorted_scores = sorted(self.scores, key=lambda x: x["score"], reverse=True)
            self.wfile.write(json.dumps(sorted_scores[:10]).encode("utf-8"))
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        if self.path == "/submit-score":
            content_length = int(self.headers["Content-Length"])
            post_data = self.rfile.read(content_length)
            try:
                score_data = json.loads(post_data)
                if "player" in score_data and "score" in score_data:
                    self.scores.append(score_data)
                    self.send_response(200)
                    self.send_header("Content-type", "application/json")
                    self.send_header("Access-Control-Allow-Origin", "*")
                    self.end_headers()
                    self.wfile.write(json.dumps({"status": "success"}).encode("utf-8"))
                else:
                    self.send_response(400)
                    self.send_header("Content-type", "application/json")
                    self.send_header("Access-Control-Allow-Origin", "*")
                    self.end_headers()
                    self.wfile.write(
                        json.dumps({"error": "Invalid score data"}).encode("utf-8")
                    )
            except json.JSONDecodeError:
                self.send_response(400)
                self.send_header("Content-type", "application/json")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(json.dumps({"error": "Invalid JSON"}).encode("utf-8"))
        else:
            self.send_response(404)
            self.end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header(
            "Access-Control-Allow-Headers", "X-Requested-With, Content-type"
        )
        self.end_headers()


def run_server():
    with socketserver.TCPServer(("", PORT), LeaderboardServer) as httpd:
        print("serving at port", PORT)
        httpd.serve_forever()


if __name__ == "__main__":
    server_thread = threading.Thread(target=run_server)
    server_thread.daemon = True
    server_thread.start()
    print(f"Leaderboard server started at http://localhost:{PORT}")
    # Keep the main thread alive to allow the daemonized server thread to run
    try:
        while True:
            pass
    except KeyboardInterrupt:
        print("Stopping server...")
