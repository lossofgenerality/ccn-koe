"""Needs the model (ccn-koe fetch); skipped without it."""
import io
import json
import threading
import urllib.request
from http.server import ThreadingHTTPServer

import pytest
import soundfile as sf

from ccn_koe.engine import FILES, model_dir

pytestmark = pytest.mark.skipif(
    not all((model_dir() / n).exists() for n in FILES), reason="model not fetched")


@pytest.fixture(scope="module")
def engine():
    from ccn_koe.engine import Engine
    return Engine()


def test_hoshino_speaks(engine):
    from ccn_koe.voices import load_all
    audio, sr = engine.speak("Good evening.", load_all()["hoshino"])
    assert sr == 24000 and len(audio) > sr * 0.3


def test_http_api(engine):
    from ccn_koe.server import make_handler
    from ccn_koe.voices import load_all
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(engine, load_all(), "t0ken"))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{httpd.server_address[1]}"
    try:
        req = urllib.request.Request(base + "/speak", method="POST",
                                     data=json.dumps({"voice": "hoshino", "text": "Hello."}).encode())
        with pytest.raises(urllib.error.HTTPError) as e:
            urllib.request.urlopen(req)
        assert e.value.code == 401
        req.add_header("Authorization", "Bearer t0ken")
        wav = urllib.request.urlopen(req).read()
        audio, sr = sf.read(io.BytesIO(wav))
        assert sr == 24000 and len(audio) > 1000
    finally:
        httpd.shutdown()
