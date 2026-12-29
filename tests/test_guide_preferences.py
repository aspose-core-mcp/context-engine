"""Profile guide hints keep the lexical lane scoped and preserve fallback."""
from unittest.mock import patch

from adcs.retrieval.models import QueryPlannerInput
from adcs.retrieval.profiles import RetrievalProfile
from adcs.retrieval.query_planner import QueryPlanner
from adcs.retrieval.remote_lane_adapters import OpenSearchLexicalLaneAdapter

URL = "https://docs.aspose.com/cells/cpp/getting-started/"


def profile():
    return RetrievalProfile.model_validate({
        "schema_version": 1, "profile_id": "test", "version": "1",
        "product_id": "aspose.cells", "language": "cpp",
        "rules": [{
            "rule_id": "new", "all_terms": ["workbook"], "any_terms": ["create", "new"],
            "exclude_terms": ["shared"], "preferred_doc_urls": [URL],
            "preferred_symbols": ["Aspose.Cells.Workbook"],
        }],
    })


def test_guide_matching():
    policy = profile()
    assert policy.guide_urls("Create a new workbook") == (URL,)
    assert policy.guide_urls("Create workbook using Aspose.Cells for C++") == (URL,)
    for q in ("open workbook", "create shared workbook", "new Aspose::Cells::Workbook",
              "create Workbook.Save", "create Aspose.Cells.Workbook"):
        assert policy.guide_urls(q) == ()


def test_guide_scoping_and_fallback():
    adapter = OpenSearchLexicalLaneAdapter(opensearch_url="http://localhost", index_aliases=("docs",))
    for query in ("create workbook", "open workbook"):
        plan = QueryPlanner().plan(request=QueryPlannerInput(
            query=query, product_id="aspose.cells", programming_language="cpp", doc_locale="en",
        ))
        with patch("adcs.retrieval.remote_lane_adapters.profile_for", return_value=profile()), patch(
            "adcs.retrieval.remote_lane_adapters._request_json", return_value=(200, {"hits": {"hits": []}})
        ) as request:
            adapter.search(plan=plan, limit=5)
        clause = request.call_args.kwargs["payload"]["query"]["bool"]
        assert "aspose.cells" in str(clause["filter"])
        assert "cpp" in str(clause["filter"])
        if query == "create workbook":
            assert clause["minimum_should_match"] == 1
            assert URL in str(clause["should"])
            assert "match" in clause["should"][0]
        else:
            assert "must" in clause and "should" not in clause
