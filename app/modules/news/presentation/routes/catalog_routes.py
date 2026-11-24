from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.modules.news.application.dto.news_dto import CategoryCreateDTO, TemplateCreateDTO, TemplateUpdateDTO
from app.modules.news.application.use_cases.manage_catalogs import (MANAGE_TEMPLATES, CreateCategoryUseCase,
                                                                    ListCatalogsUseCase, ManageTemplatesUseCase)
from app.modules.news.infrastructure.repositories.sqlalchemy_catalog_repository import SqlAlchemyCatalogRepository
from app.modules.news.presentation.schemas.news_schemas import CatalogsResponse, CategoryResponse, TemplateResponse
from app.modules.iam.domain.services.authorization_service import Principal
from app.modules.iam.presentation.routes.dependencies import require_permission
from app.shared.database import get_db

router = APIRouter(prefix="/api/news", tags=["Catálogos"])


@router.get("/catalogs", response_model=CatalogsResponse)
def list_catalogs(db: Session = Depends(get_db)):
    """Todos los catálogos, para poblar selects en el frontend."""
    return CatalogsResponse.from_catalogs(ListCatalogsUseCase(SqlAlchemyCatalogRepository(db)).execute())


@router.post("/categories", response_model=CategoryResponse, status_code=201)
def create_category(body: CategoryCreateDTO, db: Session = Depends(get_db),
                    user: Principal = Depends(require_permission("news.manage_categories"))):
    c = CreateCategoryUseCase(SqlAlchemyCatalogRepository(db)).execute(body, user)
    return CategoryResponse(id=c.id, name=c.name)


# ---------- plantillas de presentación (el listado viaja en /catalogs) ----------
def _templates(db: Session, user: Principal) -> ManageTemplatesUseCase:
    return ManageTemplatesUseCase(SqlAlchemyCatalogRepository(db), user)


@router.post("/templates", response_model=TemplateResponse, status_code=201)
def create_template(body: TemplateCreateDTO, db: Session = Depends(get_db),
                    user: Principal = Depends(require_permission(MANAGE_TEMPLATES))):
    return TemplateResponse.from_entity(_templates(db, user).create(body))


@router.patch("/templates/{template_id}", response_model=TemplateResponse)
def update_template(template_id: int, body: TemplateUpdateDTO, db: Session = Depends(get_db),
                    user: Principal = Depends(require_permission(MANAGE_TEMPLATES))):
    return TemplateResponse.from_entity(_templates(db, user).update(template_id, body))


@router.delete("/templates/{template_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_template(template_id: int, db: Session = Depends(get_db),
                    user: Principal = Depends(require_permission(MANAGE_TEMPLATES))):
    """Las noticias que la usaban pasan a la plantilla predeterminada (que no se puede eliminar)."""
    _templates(db, user).delete(template_id)
