import pytest
from django.db import connection
from django.test import RequestFactory

from camomilla.views.mixins import TrigramSearchMixin
from example.website.models import TestModel


class TrigramSearchView(TrigramSearchMixin):
    search_fields = ["title"]

    def __init__(self, request):
        self.request = request

    def get_queryset(self):
        return TestModel.objects.all()


@pytest.mark.django_db
def test_trigram_search_matches_similar_titles():
    if connection.vendor != "postgresql":
        pytest.skip("Trigram similarity requires PostgreSQL")

    with connection.cursor() as cursor:
        cursor.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm")

    TestModel.objects.create(title="Autonomamente")
    TestModel.objects.create(title="Banana")

    request = RequestFactory().get("/", {"search": "Autonomament"})
    results = TrigramSearchView(request).handle_search()

    assert list(results.values_list("title", flat=True)) == ["Autonomamente"]
