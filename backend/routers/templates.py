import importlib
from fastapi import APIRouter, HTTPException
from ..services.generation_service import TEMPLATE_MODULE_MAP, TYPE_LABELS

router = APIRouter(prefix="/api/v1/templates", tags=["templates"])


@router.get("")
async def list_templates():
    tmpls = []
    for content_type, module_name in TEMPLATE_MODULE_MAP.items():
        try:
            mod = importlib.import_module(module_name)
            tmpls.append({
                "content_type": content_type,
                "label": TYPE_LABELS.get(content_type, content_type),
                "system_prompt": getattr(mod, "SYSTEM_PROMPT", ""),
                "user_prompt_template": getattr(mod, "USER_PROMPT_TEMPLATE", ""),
            })
        except ModuleNotFoundError:
            continue
    return tmpls


@router.get("/{content_type}")
async def get_template(content_type: str):
    module_name = TEMPLATE_MODULE_MAP.get(content_type)
    if not module_name:
        raise HTTPException(status_code=404, detail="Template not found")
    mod = importlib.import_module(module_name)
    return {
        "content_type": content_type,
        "label": TYPE_LABELS.get(content_type, content_type),
        "system_prompt": getattr(mod, "SYSTEM_PROMPT", ""),
        "user_prompt_template": getattr(mod, "USER_PROMPT_TEMPLATE", ""),
    }
