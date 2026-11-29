"""Le client d'Infomaniak, sans réseau : ce qui part, ce qui revient."""
import io
import json
import urllib.error
import pytest
from src import lieu
from src.modeles import ClientInfomaniak, ModeleIntrouvable, ErreurAppel, vers_openai
from src.seance import messages_analysant

MODELE = "mistralai/Mistral-Small-4-119B-2603"


class Flux(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def sse(chunks):
    return Flux("".join("data: %s\n\n" % json.dumps(c) for c in chunks).encode() + b"data: [DONE]\n\n")


def faux(catalogue=(MODELE,), forme="reasoning_content", code=None):
    envoyes = []

    def ouvrir(req, timeout=None):
        if req.full_url.endswith("/models"):
            return Flux(json.dumps({"data": [{"id": m, "created": 1} for m in catalogue]}).encode())
        corps = json.loads(req.data)
        envoyes.append((req, corps))
        if code:
            raise urllib.error.HTTPError(req.full_url, code, "x", {}, io.BytesIO(b'{"error":"model"}'))
        if forme == "reasoning_content":
            ch = [{"model": MODELE, "choices": [{"delta": {"reasoning_content": "je pense "}}]},
                  {"model": MODELE, "choices": [{"delta": {"reasoning_content": "à la maison"}}]}]
        else:   # la forme native de Mistral
            ch = [{"model": MODELE, "choices": [{"delta": {"content": [
                {"type": "thinking", "thinking": [{"type": "text", "text": "je pense à la maison"}]}]}}]}]
        ch += [{"model": MODELE, "choices": [{"delta": {"content": t}}]} for t in ["Il y avait ", "une porte", "."]]
        ch += [{"model": MODELE, "choices": [{"delta": {}, "finish_reason": "stop"}]},
               {"model": MODELE, "choices": [], "usage": {"prompt_tokens": 900, "completion_tokens": 40}}]
        return sse(ch)
    return ouvrir, envoyes


def conf():
    return lieu.config(lieu.racine())


def appel(c):
    return c.appeler(role="analysant", modele=MODELE, effort="high", max_tokens=100,
                     system=[{"type": "text", "text": "Cadre.", "cache_control": {"type": "ephemeral"}}],
                     messages=[{"role": "user", "content": "…"}], cache_auto=True)


@pytest.mark.parametrize("forme", ["reasoning_content", "mistral"])
def test_flux_pensee_et_texte(forme):
    o, env = faux(forme=forme)
    r = appel(ClientInfomaniak(conf(), jeton="t", produit="42", ouvrir=o))
    assert r.texte == "Il y avait une porte."
    assert r.rumination == "je pense à la maison"
    assert r.stop == "end_turn" and r.modele == MODELE
    assert r.usage["input_tokens"] == 900 and r.usage["output_tokens"] == 40
    assert len(r.flux["fragments"]) == 3
    req, corps = env[0]
    assert req.full_url == "https://api.infomaniak.com/1/ai/42/openai/chat/completions"
    assert req.get_header("Authorization") == "Bearer t"
    assert corps["reasoning_effort"] == "high" and corps["stream"] is True
    assert corps["messages"][0] == {"role": "system", "content": "Cadre."}
    assert "cache_control" not in json.dumps(corps)


def test_retire_seulement_si_le_catalogue_le_dit(monkeypatch):
    monkeypatch.setattr("time.sleep", lambda s: None)
    o, _ = faux(catalogue=("autre",), code=404)
    with pytest.raises(ModeleIntrouvable):
        appel(ClientInfomaniak(conf(), jeton="t", produit="42", ouvrir=o))
    o, _ = faux(catalogue=(MODELE,), code=400)       # le modèle est là : ce n'est pas un retrait
    with pytest.raises(ErreurAppel):
        appel(ClientInfomaniak(conf(), jeton="t", produit="42", ouvrir=o))
    o, _ = faux(catalogue=(), code=404)               # catalogue vide : jamais un retrait
    with pytest.raises(ErreurAppel):
        appel(ClientInfomaniak(conf(), jeton="t", produit="42", ouvrir=o))


def test_alternance_apres_refus():
    et = lieu.etiquettes(lieu.racine())
    S = {"ouverture": {"texte": "Bonjour."}, "tours": [
        {"analysant": {"silence": False, "entendu": "Une porte."}, "analyste": {"action": "REFUS", "mots": ""}},
        {"analysant": {"silence": False, "entendu": "Puis rien."}, "analyste": {"action": "REFUS", "mots": ""}}]}
    m = messages_analysant(S, et, alterner=True)
    roles = [x["role"] for x in m]
    assert roles == ["user", "assistant", "user"]
    assert m[1]["content"] == "Une porte.\n\nPuis rien."
    assert m[-1]["content"] == et["analysant"]["silence"]
    assert vers_openai([], m)[0]["role"] == "user"
