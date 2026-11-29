# -*- coding: utf-8 -*-
"""La page : la mise en page de Fadette, à l'identique ; seules les couleurs changent.

    docs/index.html   la page française
    docs/en.html      la page anglaise (l'interface est traduite ; la cure reste
                      telle qu'elle a été dite, en français)

Pur web 1.0 : doctype HTML 3.2, tables, Times, aucune feuille de style, aucune image.
Sans script, les panneaux s'empilent et le menu saute par ancres ; avec un petit script,
un seul panneau s'affiche à la fois. Seule la cure y est lisible : ce qui a été entendu,
séance par séance. Ni la rumination, ni ce qui n'a pas été entendu, ni les souvenirs,
ni le carnet n'y figurent."""
from __future__ import annotations
import datetime as dt
import glob
import base64
import html
import json
import os
import re

from . import lieu, agenda
from . import contrat as C
from . import texte as T

COUL = {
    "fond": "#FFFFFF", "texte": "#000000", "lien": "#000066", "vu": "#660066",
    "bandeau": "#000033", "nom": "#FFFFFF", "sous_titre": "#9999CC", "periode": "#9999CC",
    "nav": "#CCCCFF", "sep": "#666699", "note": "#666699", "prevnext": "#EEEEFF",
    "pied": "#E6E6F2", "pied_texte": "#666699",
}

_FR_JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
_FR_MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
            "septembre", "octobre", "novembre", "décembre"]
_EN_JOURS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
_EN_MOIS = ["January", "February", "March", "April", "May", "June", "July", "August",
            "September", "October", "November", "December"]

STR = {
    "fr": {"lang": "fr", "title": "Inconsciel", "brand": "Inconsciel",
           "other_label": "English", "other_href": "en.html", "self": "index.html",
           "nav_last": "La derni&egrave;re s&eacute;ance", "nav_hist": "Les s&eacute;ances pass&eacute;es",
           "last_h": "La derni&egrave;re s&eacute;ance", "hist_h": "Les s&eacute;ances pass&eacute;es",
           "none": "Aucune s&eacute;ance pour l&rsquo;instant.",
           "hist_none": "Rien avant cette s&eacute;ance, pour l&rsquo;instant.",
           "missed": "s&eacute;ance manqu&eacute;e", "last_label": "Derni&egrave;re s&eacute;ance",
           "min": "min", "prev": "&lsaquo;&nbsp;pr&eacute;c&eacute;dent", "next": "suivant&nbsp;&rsaquo;",
           "next_label": "Prochaine s&eacute;ance&nbsp;:"},
    "en": {"lang": "en", "title": "Inconsciel", "brand": "Inconsciel",
           "other_label": "Fran&ccedil;ais", "other_href": "index.html", "self": "en.html",
           "nav_last": "The last session", "nav_hist": "Past sessions",
           "last_h": "The last session", "hist_h": "Past sessions",
           "none": "No session yet.", "hist_none": "Nothing before this session yet.",
           "missed": "missed session", "last_label": "Last session",
           "min": "min", "prev": "&lsaquo;&nbsp;previous", "next": "next&nbsp;&rsaquo;",
           "next_label": "Next session:"},
}


def _esc(s):
    return html.escape(s or "", quote=False)


def _fmt_date(iso, lang):
    d = dt.date.fromisoformat(iso[:10])
    if lang == "fr":
        return "%s %s %s %d" % (_FR_JOURS[d.weekday()], "1er" if d.day == 1 else d.day,
                                _FR_MOIS[d.month - 1], d.year)
    return "%s %d %s %d" % (_EN_JOURS[d.weekday()], d.day, _EN_MOIS[d.month - 1], d.year)


def _hh(hm, lang):
    h, m = hm.split(":")
    return ("%sh%s" % (h, m)) if lang == "fr" else ("%s:%s" % (h, m))


def _shell(lang, panels, window, page_conf, autre=None, retour=None):
    t = STR[lang]
    sous_titre = (page_conf.get("sous_titre_" + lang) or "").strip()
    pied = page_conf.get("pied_" + lang) or "Inconsciel &middot; Marcel Simplexe"
    ids = [pid for pid, _l, _h in panels]
    bar = ""
    for i, (pid, label, _h) in enumerate(panels):
        if i:
            bar += '<font color="%s">&nbsp;&nbsp;|&nbsp;&nbsp;</font>' % COUL["sep"]
        bar += ('<a id="nav-' + pid + '" href="#' + pid + '" onclick="return go(\'' + pid
                + '\')">' + label + '</a>')
    if retour:
        bar = '<a href="' + retour + '">&lsaquo;&nbsp;Inconsciel</a><font color="%s">&nbsp;&nbsp;|&nbsp;&nbsp;</font>' % COUL["sep"] + bar
    toggle = '<a href="' + (autre or t["other_href"]) + '">' + t["other_label"] + '</a>'
    panes = ""
    for pid, _lab, htmlsec in panels:
        panes += '<div id="pnl-' + pid + '"><a name="' + pid + '"></a>\n' + htmlsec + '</div>\n'
    init = '<script type="text/javascript">go(PNL[0]);lecteurs();</script>\n'
    prevnext = (
        '<table width="100%" border="0" cellpadding="0" cellspacing="0"><tr>'
        '<td align="left"><font face="Times New Roman, Times, serif" size="2">'
        '<a href="#" onclick="return step(-1)">' + t["prev"] + '</a></font></td>'
        '<td align="right"><font face="Times New Roman, Times, serif" size="2">'
        '<a href="#" onclick="return step(1)">' + t["next"] + '</a></font></td>'
        '</tr></table>')
    js = (
        '<script type="text/javascript">\n'
        'var PNL=[' + ",".join('"' + i + '"' for i in ids) + '];\n'
        'function go(id){for(var i=0;i<PNL.length;i++){'
        'var d=document.getElementById("pnl-"+PNL[i]);if(d){d.style.display=(PNL[i]==id)?"block":"none";}'
        'var n=document.getElementById("nav-"+PNL[i]);if(n){n.style.fontWeight=(PNL[i]==id)?"bold":"normal";}}'
        'if(window.scrollTo){window.scrollTo(0,0);}return false;}\n'
        'function step(k){var c=0;for(var i=0;i<PNL.length;i++){'
        'var d=document.getElementById("pnl-"+PNL[i]);if(d&&d.style.display!="none"){c=i;break;}}'
        'var j=c+k;if(j<0){j=PNL.length-1;}if(j>=PNL.length){j=0;}return go(PNL[j]);}\n'
        + _DIRECT_JS + '</script>\n')
    sous = ('<br><font face="Times New Roman, Times, serif" size="2" color="%s">%s</font>'
            % (COUL["sous_titre"], sous_titre)) if sous_titre else ""
    return (
        '<!DOCTYPE HTML PUBLIC "-//W3C//DTD HTML 3.2 Final//EN">\n'
        '<html><head><meta http-equiv="Content-Type" content="text/html; charset=utf-8">\n'
        '<title>' + t["title"] + '</title>\n' + js +
        '</head>\n'
        '<body bgcolor="%s" text="%s" link="%s" vlink="%s">\n' % (COUL["fond"], COUL["texte"], COUL["lien"], COUL["vu"]) +
        '<basefont face="Times New Roman, Times, serif">\n'
        '<table width="764" border="0" cellpadding="0" cellspacing="0" align="center">\n'
        '<tr><td bgcolor="%s"><table width="100%%" border="0" cellpadding="10" cellspacing="0"><tr>\n' % COUL["bandeau"] +
        '<td><font face="Times New Roman, Times, serif" size="6" color="%s"><b>%s</b></font>%s</td>\n'
        % (COUL["nom"], t["brand"], sous) +
        '<td align="right"><font face="Times New Roman, Times, serif" size="2" color="%s">%s</font></td>\n'
        % (COUL["periode"], window) +
        '</tr></table></td></tr>\n'
        '<tr><td bgcolor="%s"><table width="100%%" border="0" cellpadding="6" cellspacing="0"><tr>' % COUL["nav"] +
        '<td><font face="Times New Roman, Times, serif" size="2">&nbsp;&nbsp;' + bar + '</font></td>'
        '<td align="right"><font face="Times New Roman, Times, serif" size="2">' + toggle + '&nbsp;&nbsp;</font></td>'
        '</tr></table></td></tr>\n'
        '<tr><td><table width="100%" border="0" cellpadding="18" cellspacing="0"><tr><td valign="top">'
        '<font face="Times New Roman, Times, serif">' + panes + init + '</font>'
        '</td></tr></table></td></tr>\n'
        '<tr><td bgcolor="%s"><table width="100%%" border="0" cellpadding="8" cellspacing="0"><tr><td>' % COUL["prevnext"] +
        '&nbsp;' + prevnext + '</td></tr></table></td></tr>\n'
        '<tr><td bgcolor="%s"><font face="Times New Roman, Times, serif" size="1" color="%s">'
        % (COUL["pied"], COUL["pied_texte"]) +
        '&nbsp;' + pied + '</font></td></tr>\n'
        '</table></body></html>\n'
    )


# L'affichage. La séance est produite la veille ; la page la porte d'avance sous forme
# d'événements datés (nouveau paragraphe, fragment de texte…), codés pour ne pas se lire
# dans la source, et calés sur son heure d'affichage. Le navigateur ne montre rien avant
# cette heure ; puis la séance s'écrit au rythme de sa production ; une fois son temps
# écoulé, son texte s'affiche d'un coup, comme celui des autres. Les données sont dans
# la page : le script ne va rien chercher ailleurs.
_DIRECT_JS = (
    'function _dec(s){return JSON.parse(decodeURIComponent(escape(window.atob(s))));}\n'
    'function lecteur(e){var E;try{E=_dec(e.getAttribute("data-ev"));}catch(x){return;}'
    'var base=parseFloat(e.getAttribute("data-base")),fin=parseFloat(e.getAttribute("data-fin"));'
    'var box=document.getElementById(e.getAttribute("data-cible"));'
    'if(!box){return;}'
    'function sanslib(){var l=document.getElementById(e.getAttribute("data-libelle")||"-");if(l){l.style.display="none";}}'
    'var cur=document.createElement("font");cur.color="#000000";cur.appendChild(document.createTextNode("_"));'
    'var g=null,i=0,cl=null;'
    'function ap(v){if(v[1]=="p"||v[1]=="i"){box.appendChild(cur);var p=document.createElement("p");g=p;'
    'if(v[1]=="i"){var it=document.createElement("i");it.appendChild(document.createTextNode("— "));p.appendChild(it);g=it;}'
    'else{p.align="justify";}box.insertBefore(p,cur);g.appendChild(cur);}'
    'else if(v[1]=="r"){g.insertBefore(document.createElement("br"),cur);}'
    'else{g.insertBefore(document.createTextNode(v[2]),cur);}}'
    'function avance(){var n=new Date().getTime();while(i<E.length&&base+E[i][0]<=n){ap(E[i]);i++;}'
    'if(i<E.length){setTimeout(avance,Math.max(20,base+E[i][0]-n));}'
    'else{if(cur.parentNode){cur.parentNode.removeChild(cur);}if(cl){clearInterval(cl);}}}'
    'function ouvre(){sanslib();box.appendChild(cur);'
    'cl=setInterval(function(){cur.style.visibility=(cur.style.visibility=="hidden")?"visible":"hidden";},500);avance();}'
    'var n0=new Date().getTime();'
    'if(n0>=base+fin){sanslib();for(i=0;i<E.length;i++){ap(E[i]);}if(cur.parentNode){cur.parentNode.removeChild(cur);}return;}'
    'if(n0<base){if(base-n0<2000000000){setTimeout(ouvre,base-n0);}}else{ouvre();}}\n'
    'function lecteurs(){var s=document.getElementsByTagName("span");var L=[];'
    'for(var k=0;k<s.length;k++){if(s[k].getAttribute("data-ev")){L.push(s[k]);}}for(var k=0;k<L.length;k++){lecteur(L[k]);}}\n'
)

_ECOUTE_DEFAUT = {"delai_max_s": 6, "pause_max_s": 45, "virgule_s": 0.3, "point_s": 0.8,
                  "suspension_s": 1.5, "paragraphe_s": 1.5}


def tours_visibles(S):
    """Ce qui peut être montré : un bloc n'apparaît qu'une fois que l'analyste y a
    répondu (il pourrait encore couper sur un mot), ou que la séance est finie."""
    tours = list(S.get("tours") or [])
    if S.get("statut") == "parole" and tours and not tours[-1].get("analyste"):
        tours = tours[:-1]
    return tours


def _fragments(a, e, mpm):
    """Les fragments captés, coupés à ce qui a été entendu, et rejoués au rythme réel de
    leur arrivée, ramené au débit de la parole : la forme du rythme est celle de la
    production, sa durée totale celle du barème."""
    frags = ((a.get("flux") or {}).get("fragments")) or []
    if not frags:
        return None
    n, acc, out = len(a["entendu"]), 0, []
    for d, txt in frags:
        if acc >= n:
            break
        txt = txt[: n - acc]
        acc += len(txt)
        out.append([int(d), txt])
    for i in range(len(out) - 1):          # ne pas couper une suite de retours à la ligne
        if out[i][1].endswith("\n") and out[i + 1][1].startswith("\n"):
            lead = len(out[i + 1][1]) - len(out[i + 1][1].lstrip("\n"))
            out[i][1] += out[i + 1][1][:lead]
            out[i + 1][1] = out[i + 1][1][lead:]
    out = [x for x in out if x[1]]
    if not out:
        return None
    total = sum(d for d, _ in out[1:]) / 1000.0
    cible = T.nb_mots(a["entendu"]) * 60.0 / mpm
    k = (cible / total) if total > 0 else 0.0
    return [[0.0, out[0][1]]] + [[min(float(e["delai_max_s"]), d / 1000.0 * k), t] for d, t in out[1:]]


def _emettre(ev, t, texte, kind, e, mpm, frags=None):
    """Ajoute à `ev` les événements d'une parole commençant à t (ms) ; rend la fin (ms)."""
    ev.append([t, kind, ""])
    if frags:
        for d, chunk in frags:
            t += d * 1000.0
            for x in re.split(r"(\n+)", chunk):
                if not x:
                    continue
                if x.startswith("\n"):
                    ev.append([t, "p" if (len(x) > 1 and kind == "p") else "r", ""])
                else:
                    ev.append([t, "t", x])
        return t + 60000.0 / mpm
    pas = 60000.0 / mpm
    for m in re.finditer(r"\S+|\s+", texte or ""):
        x = m.group(0)
        if x.isspace():
            if "\n\n" in x and kind == "p":
                t += float(e["paragraphe_s"]) * 1000
                ev.append([t, "p", ""])
            elif "\n" in x:
                ev.append([t, "r", ""])
            else:
                ev.append([t, "t", " "])
            continue
        ev.append([t, "t", x])
        c = x[-1]
        t += pas + 1000 * (float(e["virgule_s"]) if c in ",;:" else float(e["point_s"]) if c in ".!?" else 0.0)
        if "…" in x:
            t += 1000 * float(e["suspension_s"])
    return t


def evenements(S, conf):
    """La séance en événements datés, relatifs à son heure d'affichage (ms).

    Le rythme est celui de la production : entre deux paroles, l'écart réel qui les a
    séparées (réflexion, attente de l'autre), plafonné ; dans une parole, la forme réelle
    de l'arrivée des fragments, ramenée au débit du barème. Si l'ensemble dépasse la fin
    de la fenêtre d'affichage, les écarts entre les paroles sont resserrés d'autant."""
    e = dict(_ECOUTE_DEFAUT, **((conf.get("page") or {}).get("ecoute") or {}))
    tp = conf["cadre"]["temps"]
    mpm = float(tp["mots_par_minute"])
    cap = 1000 * float(e["pause_max_s"])
    paroles = []                      # (écart avant, type, texte, fragments, durée fixe)
    t_prec = S.get("ouvert_ms")
    ouv = (S.get("ouverture") or {}).get("texte")
    if ouv:
        paroles.append([0.0, "i", ouv, None, None])
    for tour in tours_visibles(S):
        a = tour["analysant"]
        t_a = a.get("t_texte_ms") or a.get("fin_appel_ms")
        ecart = min(cap, max(0.0, (t_a - t_prec))) if (t_a and t_prec) else 0.0
        if a["silence"]:
            paroles.append([ecart, "s", "…", None, 1000 * float(tp["silence_analysant_s"])])
        else:
            paroles.append([ecart, "p", a["entendu"], _fragments(a, e, mpm), None])
        t_prec = a.get("fin_appel_ms") or t_a
        b = tour.get("analyste")
        if b:
            t_b = b.get("fin_appel_ms")
            if b["action"] not in (C.SILENCE, C.REFUS) and b["mots"]:
                ecart = min(cap, max(0.0, t_b - t_prec)) if (t_b and t_prec) else 0.0
                paroles.append([ecart, "i", b["mots"], None, None])
            t_prec = t_b or t_prec

    def jouer(facteur):
        ev, cur = [], 0.0
        for ecart, kind, texte, frags, fixe in paroles:
            debut = cur + ecart * facteur
            if kind == "s":
                ev += [[debut, "p", ""], [debut, "t", texte]]
                cur = debut + fixe
            else:
                cur = _emettre(ev, debut, texte, kind, e, mpm, frags)
        return ev, cur

    ev, fin = jouer(1.0)
    limite = None
    if not S.get("forcee") and S.get("heure_prevue") and S.get("affichage_ms"):
        t0 = dt.datetime.fromtimestamp(S["affichage_ms"] / 1000, agenda.PARIS)
        limite = (agenda.fin_de_fenetre(conf, S["heure_prevue"]) * 60.0
                  - (t0.hour * 3600 + t0.minute * 60 + t0.second)) * 1000.0
    if limite is not None and fin > limite:
        ecarts = sum(p[0] for p in paroles)
        if ecarts > 0:
            ev, fin = jouer(max(0.0, 1.0 - (fin - limite) / ecarts))
    return [[int(round(x[0])), x[1], x[2]] for x in ev], int(round(fin))


def T_minutes(hhmm):
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def _paragraphes(texte):
    blocs = [b.strip() for b in (texte or "").replace("\r", "").split("\n\n") if b.strip()]
    return "".join('<p align="justify">' + _esc(b).replace("\n", "<br>\n") + '</p>\n' for b in blocs)


def _analyste(mots):
    return '<p><i>&mdash;&nbsp;' + _esc(mots) + '</i></p>\n'


def _corps_seance(S):
    out = ""
    ouv = (S.get("ouverture") or {}).get("texte")
    if ouv:
        out += _analyste(ouv)
    for tour in tours_visibles(S):
        a = tour["analysant"]
        out += '<p>&hellip;</p>\n' if a["silence"] else _paragraphes(a["entendu"])
        b = tour.get("analyste")
        if b and b["action"] not in (C.SILENCE, C.REFUS) and b["mots"]:
            out += _analyste(b["mots"])
    return out


def _tete(date, heure, lang, couleur=None, libelle_id=None):
    """La tête d'une séance ; pour la prochaine, précédée de « Prochaine séance : »,
    qui s'efface au démarrage."""
    lib = ""
    if libelle_id:
        lib = '<span id="%s">%s </span>' % (libelle_id, STR[lang]["next_label"])
    return '<p><font size="2" color="%s"><b>%s%s &middot; %s</b></font></p>\n' % (
        couleur or COUL["note"], lib, _fmt_date(date, lang), _hh(heure, lang))


def _seance_html(S, lang, conf, maintenant_ms, couleur=None, sep="<hr>\n", prochaine=False):
    """Une séance, sous sa date et son heure annoncée : d'un bloc si son temps
    d'affichage est écoulé ; sinon, son texte (codé dans la page) s'écrit à son heure,
    sous la même tête."""
    lib = ("lib-" + S["id"]) if prochaine else None
    tete = _tete(S["date"], S["heure_prevue"], lang, couleur, lib)
    ev, fin = evenements(S, conf)
    base = S["affichage_ms"]
    if maintenant_ms >= base + fin:
        return tete + '<div>\n' + _corps_seance(S) + '</div>\n' + sep
    code = base64.b64encode(json.dumps(ev, ensure_ascii=False, separators=(",", ":")).encode("utf-8")).decode()
    sid = S["id"]
    return ('%s<div id="txt-%s"></div>\n'
            '<span data-cible="txt-%s" data-libelle="%s" data-base="%d" data-fin="%d" data-ev="%s"></span>\n%s') % (
        tete, sid, sid, lib or "", base, fin, code, sep)


def _absence_html(e, lang, couleur=None):
    t = STR[lang]
    return ('<p><font size="2" color="%s"><b>%s &middot; %s</b> &mdash; %s</font></p>\n'
            % (couleur or COUL["note"], _fmt_date(e["date"], lang), _hh(e["heure"], lang), t["missed"]))


def prochaine(root, maintenant=None):
    """La prochaine séance tirée dont l'affichage est à venir, ou None."""
    from .horloge import depuis_env
    now = maintenant or depuis_env().maintenant()
    etat = lieu.lire(lieu.arch(root, "etat.json"), {}) or {}
    if not etat.get("arme") or (etat.get("cure") or {}).get("terminee"):
        return None
    cands = []
    for _ch, ag in agenda.toutes(root):
        for e in ag.get("seances", []):
            aff = agenda.debut_affichage(e)
            if e.get("statut") in ("prevue", "ouverte", "tenue") and aff is not None and aff > now:
                cands.append((aff, e))
    return min(cands, key=lambda x: x[0]) if cands else None


def _elements(root):
    """Séances produites (parole finie) et absences, dans l'ordre de leur affichage."""
    items = []
    for ch in glob.glob(lieu.arch(root, "seances", "*", "*.json")):
        S = lieu.lire(ch)
        if S and S.get("statut") in ("apres", "close") and S.get("affichage_ms") is not None:
            items.append((S["affichage_ms"], "seance", S))
    for _ch, ag in agenda.toutes(root):
        for e in ag.get("seances", []):
            if e.get("statut") == "absente":
                aff = agenda.debut_affichage(e)
                items.append((int(aff.timestamp() * 1000), "absence", e))
    return sorted(items, key=lambda x: x[0])


def _shell_ligne(lang, corps, page_conf):
    """La mise en page « ligne » : tout en haut, une ligne fine (à gauche le nom et
    FR/EN, à droite les liens vers les PDF associés), un trait noir ; en dessous,
    seulement ce que produisent le harnais et les modèles."""
    t = STR[lang]
    fr = "FR" if lang == "fr" else '<a href="index.html">FR</a>'
    en = "EN" if lang == "en" else '<a href="en.html">EN</a>'
    gauche = ('<font face="Times New Roman, Times, serif" size="3"><b>Inconsciel</b></font>'
              '&nbsp;<font face="Times New Roman, Times, serif" size="2">(%s/%s)</font>' % (fr, en))
    doc = page_conf.get("documentation") or {}
    lien = ""
    if doc:
        txt = doc.get(lang) or doc.get("fr") or "documentation"
        rel = "documentation/" + doc.get("archive", "inconsciel-documentation.zip")
        lien = '<a href="%s">%s</a>' % (rel, txt) if page_conf.get("_documentation_prete") else txt
    droite = '<font face="Times New Roman, Times, serif" size="2">%s</font>' % lien
    return (
        '<!DOCTYPE HTML PUBLIC "-//W3C//DTD HTML 3.2 Final//EN">\n'
        '<html lang="' + t["lang"] + '" style="background:#FFFFFF"><head><meta http-equiv="Content-Type" content="text/html; charset=utf-8">\n'
        '<meta name="color-scheme" content="light">\n'
        '<title>Inconsciel</title>\n<script type="text/javascript">\n' + _DIRECT_JS + '</script>\n'
        '</head>\n'
        '<body bgcolor="#FFFFFF" text="#000000" link="#000000" vlink="#000000" alink="#000000"'
        ' style="background:#FFFFFF;color:#000000">\n'
        '<basefont face="Times New Roman, Times, serif">\n'
        '<table width="764" border="0" cellpadding="0" cellspacing="0" align="center">\n'
        '<tr><td align="left" valign="bottom">' + gauche + '</td>'
        '<td align="right" valign="bottom">' + droite + '</td></tr>\n'
        '<tr><td colspan="2"><hr noshade size="1" color="#000000"></td></tr>\n'
        '<tr><td colspan="2"><font face="Times New Roman, Times, serif">\n' + corps + '</font></td></tr>\n'
        '</table>\n<script type="text/javascript">lecteurs();</script>\n</body></html>\n'
    )


def _corps(root, lang, conf, sep="<hr>\n", couleur=None):
    """Anti-chronologique : la prochaine séance, sous la même forme que les autres (sa
    date et son heure ronde ; son texte s'écrira dessous à son heure), puis les séances
    commencées ou passées, et les absences."""
    from .horloge import depuis_env
    now = depuis_env().maintenant()
    now_ms = int(now.timestamp() * 1000)
    seances = {x[2]["id"]: x[2] for x in _elements(root) if x[1] == "seance"}
    out = []
    p = prochaine(root, now)
    if p:
        _aff, e = p
        S = seances.get(e["id"])
        out.append(_seance_html(S, lang, conf, now_ms, couleur, sep, prochaine=True) if S
                   else _tete(e["date"], e["heure"], lang, couleur, "lib-" + e["id"]) + sep)
    for ms, kind, x in reversed(_elements(root)):
        if ms > now_ms:
            continue                       # à venir : seule la prochaine paraît, en tête
        out.append(_seance_html(x, lang, conf, now_ms, couleur, sep) if kind == "seance"
                   else _absence_html(x, lang, couleur) + sep)
    h = "".join(out)
    return h[:-len(sep)] if h.endswith(sep) else h


def page(root, lang, page_conf, conf=None):
    conf = conf or lieu.config(root)
    if page_conf.get("mise_en_page", "ligne") == "ligne":
        return _shell_ligne(lang, _corps(root, lang, conf, couleur="#000000"), page_conf)
    t = STR[lang]
    items = _elements(root)
    window = "&nbsp;"
    seances = [x for x in items if x[2] == "seance"]
    if seances:
        window = (t["last_label"] + ("&nbsp;: " if lang == "fr" else ": ") + _fmt_date(seances[-1][0], lang))
    corps = _corps(root, lang, conf) or ('<p>' + t["none"] + '</p>\n')
    return _shell(lang, [("seance", t["nav_last"], '<h2>' + t["last_h"] + '</h2>\n' + corps)], window, page_conf)


def _ecrire_si_change(chemin, h):
    try:
        with open(chemin, encoding="utf-8") as f:
            if f.read() == h:
                return
    except FileNotFoundError:
        pass
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin, "w", encoding="utf-8") as f:
        f.write(h)


def archive_documentation(root, page_conf) -> bool:
    """Reconstruit l'archive de la documentation à partir des PDF du dossier, de façon
    déterministe (mêmes PDF, mêmes octets) ; rend True si l'archive existe."""
    import zipfile
    import io
    doc = page_conf.get("documentation") or {}
    if not doc:
        return False
    dossier = os.path.join(root, doc.get("dossier", "docs/documentation"))
    cible = os.path.join(dossier, doc.get("archive", "inconsciel-documentation.zip"))
    pdfs = sorted(f for f in (os.listdir(dossier) if os.path.isdir(dossier) else []) if f.lower().endswith(".pdf"))
    if not pdfs:
        if os.path.exists(cible):
            os.remove(cible)
        return False
    tampon = io.BytesIO()
    with zipfile.ZipFile(tampon, "w", zipfile.ZIP_DEFLATED) as z:
        for f in pdfs:
            info = zipfile.ZipInfo("inconsciel-documentation/" + f, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            with open(os.path.join(dossier, f), "rb") as h:
                z.writestr(info, h.read())
    octets = tampon.getvalue()
    try:
        with open(cible, "rb") as h:
            if h.read() == octets:
                return True
    except FileNotFoundError:
        pass
    with open(cible, "wb") as h:
        h.write(octets)
    return True


def rendre(root=None):
    root = root or lieu.racine()
    conf = lieu.config(root)
    page_conf = dict(conf.get("page") or {})
    page_conf["_documentation_prete"] = archive_documentation(root, page_conf)
    os.makedirs(os.path.join(root, "docs"), exist_ok=True)
    for lang, nom in (("fr", "index.html"), ("en", "en.html")):
        _ecrire_si_change(os.path.join(root, "docs", nom), page(root, lang, page_conf, conf))


if __name__ == "__main__":
    rendre()
