"""Stateless shuttle capacity service."""
import sys
from flask import Flask, request

app = Flask(__name__)


@app.get("/")
def plan():
    try:
        riders = int(request.args.get("riders", "83"))
        seats = int(request.args.get("seats", "30"))
        if riders < 0 or seats <= 0:
            raise ValueError
    except ValueError:
        return {"error": "Use integer riders >= 0 and seats > 0"}, 400
    buses = (riders + seats - 1) // seats
    return {"buses": buses, "empty_seats": buses * seats - riders}


if __name__ == "__main__":
    if "--test" in sys.argv:
        client = app.test_client()
        assert client.get("/").json == {"buses": 3, "empty_seats": 7}
        assert client.get("/?riders=60").json["buses"] == 2
        assert client.get("/?riders=0").json["buses"] == 0
        assert client.get("/?seats=0").status_code == 400
        print("4 shuttle checks passed")
    else:
        app.run(host="0.0.0.0" if "--container" in sys.argv else "127.0.0.1", port=5000)
