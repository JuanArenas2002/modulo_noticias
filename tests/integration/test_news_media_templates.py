"""Varias categorías por noticia, galería de medios (imágenes, videos y enlaces) y plantillas de presentación."""
import pytest
from fastapi.testclient import TestClient

from app.main import app
from tests.support import make_user, session

YT = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
IMG = "/media/news/1-0123456789abcdef.webp"


@pytest.fixture(scope="module")
def clients():
    make_user("editor.medios@unisimon.edu.co", ("editor", None, None))
    make_user("admin.medios@unisimon.edu.co", ("super_admin", None, None))
    ed, ad = session("editor.medios@unisimon.edu.co"), session("admin.medios@unisimon.edu.co")
    cats = [ad.post("/api/news/categories", json={"name": f"Medios {i}"}).json()["id"] for i in range(7)]
    yield TestClient(app), ed, ad, cats


def body(cat, **kw):
    return {"title": "Noticia con medios", "summary": "r", "content": "<p>ok</p>", "category_id": cat} | kw


def test_several_categories(clients):
    c, ed, ad, cats = clients
    r = ed.post("/api/news", json=body(cats[0], category_ids=[cats[1], cats[0], cats[2]]))
    assert r.status_code == 201, r.text
    n = r.json()
    assert n["category_id"] == cats[0] and n["category_ids"] == [cats[0], cats[1], cats[2]]  # principal primero
    listed = ad.get("/api/news", params={"category_id": cats[2]}).json()
    assert n["id"] in [x["id"] for x in listed]                                       # filtra por cualquiera
    assert ed.post("/api/news", json=body(cats[0], category_ids=cats[1:6])).status_code == 422   # máx. 5
    assert ed.post("/api/news", json=body(cats[0], category_ids=[999999])).status_code == 422
    r = ed.patch(f"/api/news/{n['id']}", json={"category_ids": [cats[3]]})
    assert r.status_code == 200 and r.json()["category_ids"] == [cats[0], cats[3]]


def test_media_gallery(clients):
    c, ed, ad, cats = clients
    media = [{"kind": "image", "url": IMG, "caption": "Laboratorio"},
             {"kind": "video", "url": YT, "title": "Entrevista"},
             {"kind": "video", "url": "https://www.tiktok.com/@unisimon/video/1"},
             {"kind": "link", "url": "https://revista.example.org/articulo", "title": "Artículo científico"}]
    r = ed.post("/api/news", json=body(cats[0], media=media))
    assert r.status_code == 201, r.text
    got = r.json()["media"]
    assert [(m["kind"], m["provider"]) for m in got] == [("image", None), ("video", "youtube"), ("video", "tiktok"),
                                                         ("link", None)]
    assert got[0]["caption"] == "Laboratorio" and got[1]["title"] == "Entrevista"
    nid = r.json()["id"]
    # reordenar y quitar conserva lo demás
    r = ed.patch(f"/api/news/{nid}", json={"media": [media[3], media[1] | {"title": "Nuevo título"}]})
    assert [(m["kind"], m["title"]) for m in r.json()["media"]] == [("link", "Artículo científico"),
                                                                  ("video", "Nuevo título")]
    # seguridad: solo imágenes subidas al portal y solo enlaces http(s)
    for bad in ({"kind": "image", "url": "https://otro.sitio/foto.jpg"},
                {"kind": "image", "url": "/media/news/../../.env"},
                {"kind": "video", "url": "javascript:alert(1)"},
                {"kind": "link", "url": "ftp://x.org/a"},
                {"kind": "audio", "url": YT}):
        assert ed.patch(f"/api/news/{nid}", json={"media": [bad]}).status_code == 422, bad
    assert c.get(f"/api/news/{nid}").status_code == 404  # borrador: no público


def test_templates(clients):
    c, ed, ad, cats = clients
    templates = c.get("/api/news/catalogs").json()["templates"]                  # públicas (las usa la portada)
    default = next(t for t in templates if t["is_default"])
    assert {t["layout"] for t in templates} >= {"split", "hero", "overlay", "compact", "text"}
    n = ed.post("/api/news", json=body(cats[0])).json()
    assert n["template_id"] == default["id"] and n["template"]["layout"] == default["layout"]

    new = {"name": "Portada grande", "layout": "hero", "image_size": "full", "image_ratio": "21:9", "title_size": "xl"}
    assert ed.post("/api/news/templates", json=new).status_code == 403            # sin news.manage_templates
    assert ad.post("/api/news/templates", json=new | {"layout": "carrusel"}).status_code == 422
    t = ad.post("/api/news/templates", json=new).json()
    assert ad.post("/api/news/templates", json=new | {"name": "portada GRANDE"}).status_code == 409
    r = ed.patch(f"/api/news/{n['id']}", json={"template_id": t["id"]})
    assert r.status_code == 200 and r.json()["template"]["name"] == "Portada grande"
    assert ed.patch(f"/api/news/{n['id']}", json={"template_id": 999999}).status_code == 422

    # una sola predeterminada; la predeterminada no se borra; borrar reasigna a la predeterminada
    assert ad.patch(f"/api/news/templates/{t['id']}", json={"title_size": "md"}).json()["title_size"] == "md"
    assert ad.patch(f"/api/news/templates/{default['id']}", json={"is_default": False}).status_code == 409
    assert ad.delete(f"/api/news/templates/{default['id']}").status_code == 409
    assert ad.delete(f"/api/news/templates/{t['id']}").status_code == 204
    assert ed.get(f"/api/news/{n['id']}").json()["template_id"] == default["id"]
    t2 = ad.post("/api/news/templates", json=new | {"name": "Nueva predeterminada", "is_default": True}).json()
    after = c.get("/api/news/catalogs").json()["templates"]
    assert [x["id"] for x in after if x["is_default"]] == [t2["id"]]
    assert ad.patch(f"/api/news/templates/{default['id']}", json={"is_default": True}).status_code == 200  # restaura
