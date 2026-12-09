from chatbot.ingest import Chunk
from chatbot.search import Index

CHUNKS = [
    Chunk("a", "Billing › Refunds", "u#refunds", "We refund within 14 days of purchase. Contact billing."),
    Chunk("b", "Team › Invite", "u#invite", "Open Team and send invites to your colleagues by email."),
    Chunk("c", "Security › SSO", "u#sso", "Single sign-on with Google or Okta is on the Business plan."),
]


def test_best_match_first():
    hits = Index(CHUNKS).search("how do I get a refund?", k=2)
    assert hits[0][0].id == "a"


def test_title_words_count():
    assert Index(CHUNKS).search("sso okta", k=1)[0][0].id == "c"


def test_unrelated_question_scores_zero():
    assert Index(CHUNKS).search("what is the capital of peru", k=3) == []


def test_roundtrip_save_load(tmp_path):
    p = tmp_path / "index.json"
    Index(CHUNKS).save(p)
    assert Index.load(p).search("invite colleagues", k=1)[0][0].id == "b"
