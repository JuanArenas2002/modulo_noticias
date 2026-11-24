"""Noticias: varias categorías, galería de medios (imágenes, videos y enlaces) y plantillas de presentación.

- news_category_links: categorías de la noticia (news.category_id sigue siendo la PRINCIPAL y siempre está aquí).
- news_media: imágenes subidas, videos por enlace (YouTube, Vimeo, redes) y enlaces relacionados, con orden.
- news_templates: cómo se presenta el encabezado (disposición, tamaño/proporción de la imagen, tamaño del título).
  news.template_id apunta a una; las noticias existentes quedan con la plantilla por defecto.
- Permiso news.manage_templates para super_admin y admin.

Revision ID: 0011
Revises: 0010
"""
from datetime import UTC, datetime

import sqlalchemy as sa
from alembic import op

revision = "0011"
down_revision = "0010"
branch_labels = None
depends_on = None

Ts = sa.DateTime(timezone=True)
CODE = "news.manage_templates"
ROLES = ("super_admin", "admin")
LAYOUTS = ("split", "hero", "overlay", "compact", "text")
IMAGE_SIZES = ("small", "medium", "large", "full")
IMAGE_RATIOS = ("16:9", "4:3", "3:2", "1:1", "21:9")
TITLE_SIZES = ("md", "lg", "xl")
MEDIA_KINDS = ("image", "video", "link")
TEMPLATES = [  # name, layout, image_size, image_ratio, title_size, is_default
    ("Clásica", "split", "medium", "4:3", "lg", True),
    ("Imagen destacada", "hero", "full", "21:9", "xl", False),
    ("Título sobre la imagen", "overlay", "full", "16:9", "xl", False),
    ("Imagen pequeña", "compact", "small", "1:1", "lg", False),
    ("Solo texto", "text", "medium", "16:9", "xl", False),
]


def _in(col: str, values) -> str:
    return f"{col} IN ({', '.join(repr(v) for v in values)})"


def upgrade() -> None:
    op.create_table(
        "news_templates",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(100), nullable=False, unique=True),
        sa.Column("layout", sa.String(20), nullable=False),
        sa.Column("image_size", sa.String(20), nullable=False),
        sa.Column("image_ratio", sa.String(10), nullable=False),
        sa.Column("title_size", sa.String(10), nullable=False),
        sa.Column("is_default", sa.Boolean(), nullable=False),
        sa.Column("created_at", Ts, nullable=False),
        sa.Column("updated_at", Ts, nullable=False),
        sa.CheckConstraint(_in("layout", LAYOUTS), name="ck_news_templates_layout"),
        sa.CheckConstraint(_in("image_size", IMAGE_SIZES), name="ck_news_templates_image_size"),
        sa.CheckConstraint(_in("image_ratio", IMAGE_RATIOS), name="ck_news_templates_image_ratio"),
        sa.CheckConstraint(_in("title_size", TITLE_SIZES), name="ck_news_templates_title_size"),
    )
    at = datetime.now(UTC)
    op.bulk_insert(
        sa.table("news_templates", *(sa.column(c) for c in ("name", "layout", "image_size", "image_ratio",
                                                           "title_size", "is_default", "created_at", "updated_at"))),
        [{"name": n, "layout": lay, "image_size": size, "image_ratio": ratio, "title_size": title,
          "is_default": default, "created_at": at, "updated_at": at}
         for n, lay, size, ratio, title, default in TEMPLATES])

    with op.batch_alter_table("news") as b:
        b.add_column(sa.Column("template_id", sa.Integer(), nullable=True))
        b.create_foreign_key("fk_news_template", "news_templates", ["template_id"], ["id"])
    op.execute("UPDATE news SET template_id = (SELECT id FROM news_templates WHERE is_default = TRUE)")

    op.create_table(
        "news_category_links",
        sa.Column("news_id", sa.Integer(), sa.ForeignKey("news.id"), primary_key=True),
        sa.Column("category_id", sa.Integer(), sa.ForeignKey("news_categories.id"), primary_key=True),
        sa.Column("position", sa.Integer(), nullable=False),
    )
    op.create_index("ix_news_category_links_category_id", "news_category_links", ["category_id"])
    op.execute("INSERT INTO news_category_links (news_id, category_id, position) SELECT id, category_id, 0 FROM news")

    op.create_table(
        "news_media",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("news_id", sa.Integer(), sa.ForeignKey("news.id"), nullable=False),
        sa.Column("kind", sa.String(10), nullable=False),
        sa.Column("url", sa.String(1000), nullable=False),
        sa.Column("title", sa.String(250), nullable=True),
        sa.Column("caption", sa.Text(), nullable=True),
        sa.Column("provider", sa.String(20), nullable=True),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.Column("created_at", Ts, nullable=False),
        sa.CheckConstraint(_in("kind", MEDIA_KINDS), name="ck_news_media_kind"),
        sa.UniqueConstraint("news_id", "kind", "url"),
    )
    op.create_index("ix_news_media_news_id", "news_media", ["news_id"])

    bind = op.get_bind()
    bind.execute(sa.text("INSERT INTO permissions (code, name, module, resource, action, is_active) "
                         "VALUES (:c, 'Administrar plantillas de noticias', 'news', 'templates', 'manage', :a)"),
                 {"c": CODE, "a": True})
    bind.execute(sa.text("INSERT INTO role_permissions (role_id, permission_id) "
                         "SELECT r.id, p.id FROM roles r, permissions p WHERE p.code = :c AND r.code IN :rs")
                 .bindparams(sa.bindparam("rs", expanding=True)), {"c": CODE, "rs": list(ROLES)})


def downgrade() -> None:
    bind = op.get_bind()
    bind.execute(sa.text("DELETE FROM role_permissions WHERE permission_id = "
                         "(SELECT id FROM permissions WHERE code = :c)"), {"c": CODE})
    bind.execute(sa.text("DELETE FROM permissions WHERE code = :c"), {"c": CODE})
    op.drop_index("ix_news_media_news_id", table_name="news_media")
    op.drop_table("news_media")
    op.drop_index("ix_news_category_links_category_id", table_name="news_category_links")
    op.drop_table("news_category_links")
    with op.batch_alter_table("news") as b:
        b.drop_constraint("fk_news_template", type_="foreignkey")
        b.drop_column("template_id")
    op.drop_table("news_templates")
