class LanguageMiddleware:
    """Dictionary-based language switching.
    Use ?lang=uz|ru|en (stored in session).
    """
    SUPPORTED = ('uz', 'ru', 'en')

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        lang = request.GET.get('lang')
        if lang in self.SUPPORTED:
            request.session['ui_lang'] = lang
        request.ui_lang = request.session.get('ui_lang', 'uz')
        return self.get_response(request)
