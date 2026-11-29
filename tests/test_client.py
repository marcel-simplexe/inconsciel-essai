"""Le vrai client de l'API, sans réseau : ce qui part, ce qui revient."""
import json
import pytest
try:
    import httpx2 as httpx          # le client HTTP du SDK d'Anthropic (version 2.x)
except ImportError:                 # pragma: no cover
    httpx = pytest.importorskip("httpx")
import pytest
from src import lieu
from src.modeles import ClientAnthropic, ModeleIntrouvable, ErreurAppel

ENVOYES = []


def _sse(evts):
    return "".join("event: %s\ndata: %s\n\n" % (e["type"], json.dumps(e)) for e in evts).encode()


def reponse(req):
    corps = json.loads(req.content)
    ENVOYES.append(corps)
    if corps["model"] == "claude-retire":
        return httpx.Response(404, json={"type": "error", "error": {"type": "not_found_error", "message": "model"}})
    if corps["model"] == "claude-panne":
        return httpx.Response(529, json={"type": "error", "error": {"type": "overloaded_error", "message": "x"}})
    assert corps.get("stream") is True
    m = corps["model"] + "-20261001"
    evts = [
        {"type": "message_start", "message": {"id": "msg_1", "type": "message", "role": "assistant", "model": m,
         "content": [], "stop_reason": None, "stop_sequence": None,
         "usage": {"input_tokens": 12, "output_tokens": 1, "cache_read_input_tokens": 9000,
                   "cache_creation_input_tokens": 200}}},
        {"type": "content_block_start", "index": 0, "content_block": {"type": "thinking", "thinking": "", "signature": ""}},
        {"type": "content_block_delta", "index": 0, "delta": {"type": "thinking_delta", "thinking": "résumé de la rumination"}},
        {"type": "content_block_delta", "index": 0, "delta": {"type": "signature_delta", "signature": "sig"}},
        {"type": "content_block_stop", "index": 0},
        {"type": "content_block_start", "index": 1, "content_block": {"type": "text", "text": ""}},
    ] + [{"type": "content_block_delta", "index": 1, "delta": {"type": "text_delta", "text": t}}
         for t in ["REN", "VOI : la ", "mai", "son ?"]] + [
        {"type": "content_block_stop", "index": 1},
        {"type": "message_delta", "delta": {"stop_reason": "end_turn", "stop_sequence": None},
         "usage": {"output_tokens": 340}},
        {"type": "message_stop"},
    ]
    return httpx.Response(200, headers={"content-type": "text/event-stream"}, content=_sse(evts))


def client(depot):
    conf = lieu.config(depot)
    conf["technique"]["reprises_s"] = [0, 0]
    return ClientAnthropic(conf, http_client=httpx.Client(transport=httpx.MockTransport(reponse)), api_key="sk-test")


def test_requete_et_reponse(depot):
    c = client(depot)
    sysb = [{"type": "text", "text": "doctrine", "cache_control": {"type": "ephemeral"}}]
    r = c.appeler(role="analyste", modele="claude-sonnet-5-5", effort="low", max_tokens=6000,
                  system=sysb, messages=[{"role": "user", "content": "x"}], cache_auto=False)
    envoye = ENVOYES[-1]
    assert envoye["output_config"] == {"effort": "low"}
    assert envoye["thinking"] == {"type": "adaptive", "display": "summarized"}
    assert "cache_control" not in envoye and envoye["system"][0]["cache_control"]["type"] == "ephemeral"
    assert "temperature" not in envoye
    assert r.texte == "RENVOI : la maison ?" and r.rumination == "résumé de la rumination"
    assert r.modele == "claude-sonnet-5-5-20261001" and r.usage["cache_read_input_tokens"] == 9000
    assert r.usage["output_tokens"] == 340 and r.stop == "end_turn"
    assert [f[1] for f in r.flux["fragments"]] == ["REN", "VOI : la ", "mai", "son ?"]
    assert r.flux["debut_texte_s"] is not None
    c.appeler(role="analysant", modele="claude-opus-5-5", effort="low", max_tokens=16000,
              system=sysb, messages=[{"role": "user", "content": "…"}], cache_auto=True)
    assert ENVOYES[-1]["cache_control"] == {"type": "ephemeral"}


def test_retrait_et_panne(depot):
    c = client(depot)
    with pytest.raises(ModeleIntrouvable):
        c.appeler(role="analyste", modele="claude-retire", effort="low", max_tokens=10,
                  system=[], messages=[{"role": "user", "content": "x"}], cache_auto=False)
    n = len(ENVOYES)
    with pytest.raises(ErreurAppel):
        c.appeler(role="analyste", modele="claude-panne", effort="low", max_tokens=10,
                  system=[], messages=[{"role": "user", "content": "x"}], cache_auto=False)
    assert len(ENVOYES) - n == 3          # un essai, puis deux reprises
