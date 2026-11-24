"""Casos de uso de catálogos: consultarlos (para los selects del frontend) y crear categorías."""
from app.modules.iam.domain.services.authorization_service import Principal
from app.modules.news.application.dto.news_dto import CategoryCreateDTO, TemplateCreateDTO, TemplateUpdateDTO
from app.modules.news.domain.entities.catalogs import (Category, NewsStatus, NewsTemplate, PersonType,
                                                       RelationshipType, RelevanceLevel, ScopeType)
from app.modules.news.domain.repositories.catalog_repository import CatalogRepository
from app.shared.clock import now
from app.shared.exceptions import ConflictError, NotFoundError

CATALOGS = {
    "statuses": NewsStatus,
    "relevance_levels": RelevanceLevel,
    "scope_types": ScopeType,
    "person_types": PersonType,
    "relationship_types": RelationshipType,
    "categories": Category,
    "templates": NewsTemplate,
}
MANAGE_TEMPLATES = "news.manage_templates"


class ListCatalogsUseCase:
    def __init__(self, catalogs: CatalogRepository):
        self.catalogs = catalogs

    def execute(self) -> dict[str, list]:
        return {name: self.catalogs.all(model) for name, model in CATALOGS.items()}


class CreateCategoryUseCase:
    def __init__(self, catalogs: CatalogRepository):
        self.catalogs = catalogs

    def execute(self, dto: CategoryCreateDTO, user: Principal) -> Category:
        user.ensure_global("news.manage_categories")  # las categorías son de toda la institución
        if any(c.name.lower() == dto.name.lower() for c in self.catalogs.all(Category)):
            raise ConflictError(f"La categoría '{dto.name}' ya existe")
        category = Category(name=dto.name)
        self.catalogs.add_category(category)
        self.catalogs.commit()
        return category


class ManageTemplatesUseCase:
    """Plantillas de presentación. Son de toda la institución: exigen news.manage_templates global.
    Siempre hay exactamente una por defecto (la que usan las noticias sin plantilla elegida)."""

    def __init__(self, catalogs: CatalogRepository, user: Principal):
        self.catalogs = catalogs
        user.ensure_global(MANAGE_TEMPLATES)

    def _name_free(self, name: str, exclude: int | None = None) -> None:
        if any(t.name.lower() == name.lower() and t.id != exclude for t in self.catalogs.all(NewsTemplate)):
            raise ConflictError(f"Ya existe una plantilla llamada '{name}'")

    def _make_default(self, template: NewsTemplate) -> None:
        for t in self.catalogs.all(NewsTemplate):
            t.is_default = t is template

    def _get(self, template_id: int) -> NewsTemplate:
        if (t := self.catalogs.template(template_id)) is None:
            raise NotFoundError("Plantilla no encontrada")
        return t

    def create(self, dto: TemplateCreateDTO) -> NewsTemplate:
        self._name_free(dto.name)
        template = NewsTemplate(**dto.model_dump(exclude={"is_default"}))
        self.catalogs.add(template)
        if dto.is_default or self.catalogs.default_template() is None:
            self._make_default(template)
        self.catalogs.commit()
        return template

    def update(self, template_id: int, dto: TemplateUpdateDTO) -> NewsTemplate:
        t = self._get(template_id)
        changes = dto.model_dump(exclude_unset=True, exclude_none=True)
        if "name" in changes:
            self._name_free(changes["name"], exclude=t.id)
        if changes.pop("is_default", None) is False and t.is_default:
            raise ConflictError("Marca otra plantilla como predeterminada en lugar de quitarle la marca a esta")
        for k, v in changes.items():
            setattr(t, k, v)
        if dto.is_default:
            self._make_default(t)
        t.updated_at = now()
        self.catalogs.commit()
        return t

    def delete(self, template_id: int) -> None:
        t = self._get(template_id)
        if t.is_default:
            raise ConflictError("No se puede eliminar la plantilla predeterminada")
        self.catalogs.delete_template(t, self.catalogs.default_template())
        self.catalogs.commit()
