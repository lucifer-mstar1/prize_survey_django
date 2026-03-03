from .i18n import T

def ui(request):
    lang = getattr(request, 'ui_lang', request.session.get('ui_lang', 'uz'))
    return {"UI_LANG": lang, "T": T.get(lang, T["uz"])}
