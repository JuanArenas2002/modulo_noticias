import re

from sqlalchemy import exists, select, text, update
from sqlalchemy.orm import Session

from app.modules.news.domain.entities.catalogs import Category, NewsStatus, NewsTemplate, StatusTransition
from app.modules.news.domain.entities.news import News


class SqlAlchemyCatalogRepository:
    def __init__(self, session: Session):
        self.s = session

    def by_code(self, model, code: str):
        return self.s.scalar(select(model).where(model.code == code))

    def all(self, model) -> list:
        return list(self.s.scalars(select(model).order_by(model.id)).unique())

    def initial_status(self) -> NewsStatus:
        return self.s.scalars(select(NewsStatus).where(NewsStatus.is_initial.is_(True))).one()

    def transitions(self, action: str) -> list[StatusTransition]:
        return list(self.s.scalars(select(StatusTransition).where(StatusTransition.action == action)).unique())

    def category_exists(self, category_id: int) -> bool:
        return bool(self.s.scalar(select(exists().where(Category.id == category_id))))

    def add_category(self, category: Category) -> None:
        self.s.add(category)

    def categories(self, ids: list[int]) -> list[Category]:
        return list(self.s.scalars(select(Category).where(Category.id.in_(ids)))) if ids else []

    def template(self, template_id: int) -> NewsTemplate | None:
        return self.s.get(NewsTemplate, template_id)

    def default_template(self) -> NewsTemplate | None:
        return self.s.scalar(select(NewsTemplate).where(NewsTemplate.is_default.is_(True)).limit(1))

    def add(self, entity) -> None:
        self.s.add(entity)
        self.s.flush()

    def delete_template(self, template: NewsTemplate, replacement: NewsTemplate) -> None:
        """Las noticias que la usaban pasan a `replacement` (normalmente la plantilla por defecto)."""
        self.s.execute(update(News).where(News.template_id == template.id).values(template_id=replacement.id))
        self.s.delete(template)

    def reference_exists(self, table: str, ref_id: int) -> bool:
        # source_table viene del catálogo (BD), no del request; igual se valida el identificador.
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_.]*", table):
            raise ValueError(f"source_table inválido: {table}")
        return bool(self.s.scalar(text(f"SELECT 1 FROM {table} WHERE id = :id"), {"id": ref_id}))

    def commit(self) -> None:
        self.s.commit()
