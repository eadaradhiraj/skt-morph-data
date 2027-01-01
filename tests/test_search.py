import skt_morph_data as skt

def test_search_forms_exact():
    hits = skt.search_forms("AdAra", exact=True, limit=5)
    assert len(hits) >= 1
    h = hits[0]
    assert "dhatu_id" in h and "dhatu" in h and "prefix" in h and "pratyaya" in h
    assert h["matched_value"] == "AdAra"
    # check that prefix/pratyaya present for this hit
    assert h["prefix"] in ("AN", "")
    assert h["category"] in ("krut", "nich_krut")

def test_search_forms_substring():
    hits = skt.search_forms("BU", exact=False, limit=3)
    assert len(hits) >= 1
    assert any("BU" in h["matched_value"] for h in hits)

def test_find_alias():
    hits = skt.find("Bavati", exact=True, limit=2)
    assert len(hits) >= 1
    assert hits[0]["match_type"] == "conjugation"
    assert hits[0]["form_value"] == "Bavati"

def test_search_cli_import():
    from skt_morph_data.cli import build_parser
    p = build_parser()
    args = p.parse_args(["search", "AdAra", "--exact", "--json"])
    assert args.text == "AdAra" and args.exact is True

def test_search_nanj_negation_participles():
    hits = skt.search_forms("apratijiGfkzuH", exact=True, limit=5)
    assert any(h["dhatu_id"] == "09.0071" and h["prefix"] == "prati" and h.get("nanj_prefix") == "a" for h in hits)

    vowel_hits = skt.search_forms("anicCan", exact=True, limit=5)
    assert any(h["dhatu_id"] == "06.0078" and h["pratyaya"] == "Satf" and h.get("nanj_prefix") == "an" for h in vowel_hits)

    an = skt.analyze("apratijiGfkzuH", limit=5)
    assert any(h.get("dhatu_id") == "09.0071" and h.get("nanj_prefix") == "a" for h in an)


def test_search_mang_yoge_namul_anusvara_and_upasarga():
    # माङ्योगे (augmentless secondary lakara)
    stha = skt.search_forms("sTAH", exact=True, limit=5)
    assert any(h["dhatu_id"] == "01.1077" and h.get("form_type") == "plung" for h in stha)

    # Reduplicated णमुल् (vAhaMvAham -> vAham)
    namul = skt.search_forms("vAhaMvAham", exact=True, limit=5)
    assert any(h["dhatu_id"] == "01.0952" and h.get("pratyaya") == "Ramul" for h in namul)

    # Anusvara normalization (vyaramsIt -> vyaraMsIt)
    vyar = skt.search_forms("vyaramsIt", exact=True, limit=5)
    assert any(h["dhatu_id"] == "01.0953" for h in vyar)

    # Unindexed compositional prefix peeling (e.g. api + aBavat or sam + pra + Bavati)
    comp = skt.search_forms("apiBavati", exact=True, limit=5)
    assert any(h["dhatu_id"] == "01.0001" for h in comp)
    comp2 = skt.search_forms("sampraBavati", exact=True, limit=5)
    assert any(h["dhatu_id"] == "01.0001" for h in comp2)

    # Retroflex ṣatva prefix peeling (अभिष्टुवन्तः / अभिष्टुवत् -> अभि + स्तुवन्तः / स्तुवत्)
    abhi_part = skt.search_forms("aBizwuvat", exact=True, limit=5)
    assert any(h["dhatu_id"] == "02.0038" and h["prefix"] == "aBi" and h["pratyaya"] == "Satf" for h in abhi_part)
    abhi_decl = skt.analyze("aBizwuvantaH", limit=5)
    assert any(
        h.get("dhatu_id") == "02.0038"
        and h.get("prefix") == "aBi"
        and h.get("pratyaya") == "Satf"
        and h.get("vibhakti") == "prathamA"
        for h in abhi_decl
    )

    # Transparent-augment ṣatva and ud+S sandhi peeling
    aug_satva = skt.search_forms("aByazeDat", exact=True, limit=5)
    assert any(h["dhatu_id"] == "01.0049" and h["prefix"] == "aBi" for h in aug_satva)
    ucchvas = skt.search_forms("samucCvasiti", exact=True, limit=5)
    assert any(h["dhatu_id"] == "02.0064" and h["prefix"] == "sam;ud" for h in ucchvas)
    unmiz = skt.search_forms("samunmizanti", exact=True, limit=5)
    assert any(h["dhatu_id"] == "06.0079" and h["prefix"] == "sam;ud" for h in unmiz)

    # Pāṇinian 8.3.68 vs 8.3.65 gating on ava + stubh/stambh
    assert skt.search_forms("avazwubDaH", exact=True, limit=5) == []
    assert not any(
        h.get("dhatu_id") in ("01.0460", "09.0008")
        for h in skt.analyze("avazwubDaH", limit=5)
    )
    avastambh = skt.search_forms("avazwabDaH", exact=True, limit=5)
    assert any(h["dhatu_id"] == "09.0007" and h["prefix"] == "ava" for h in avastambh)
    viztubh = skt.search_forms("vizwubDaH", exact=True, limit=5)
    assert any(h["dhatu_id"] == "01.0460" and h["prefix"] == "vi" for h in viztubh)
    assert not any(h["dhatu_id"] == "09.0008" for h in viztubh)


def test_satva_abhyasa_and_elided_abhyasa_regressions():
    expected_present = [
        ("pratyatizWipat", "01.1077"),
        ("samasUzudat", "01.0025"),
        ("paryasIziDat", "01.0049"),
        ("AsIziDat", "01.0049"),
        ("prAsUzavat", "02.0036"),
        ("prAtuzwavat", "02.0038"),
        ("prAsUzupat", "02.0063"),
        ("prAsUzupata", "02.0063"),
        ("pratisizatsati", "01.0990"),
        ("pratyasIzadat", "01.0990"),
        ("pratisasAda", "01.0990"),
        ("AsIzadat", "10.0368"),
        ("vizehivas", "01.0988"),
        ("nissehe", "01.0988"),
        ("parizizvaNkzAmbaBUva", "01.1131"),
        ("parizizvaNkzAmbaBUvas", "01.1131"),
        ("upAsizvidAmahi", "04.0127"),
        ("pratisece", "01.0187"),
        ("parisene", "08.0002"),
        ("aBisece", "01.1152"),
    ]
    for form, dhatu_id in expected_present:
        hits = skt.search_forms(form, exact=True, limit=10)
        assert any(h["dhatu_id"] == dhatu_id for h in hits), f"missing {form} on {dhatu_id}: {hits}"

    for stale in [
        "pratyatisTipat",
        "samasUsudat",
        "paryasIsiDat",
        "prAsUsupat",
        "pratizasada",
        "pratizasAda",
        "pratizece",
        "parizeRe",
        "nizzehe",
        "aBizece",
        "parizisvaNkzAmbaBUva",
        "parizisvaNkzAmbaBUvas",
        "upAsisvidAmahi",
    ]:
        assert skt.search_forms(stale, exact=True, limit=5) == [], f"stale form still indexed: {stale}"

    conj = skt.get_conjugations("01.1077", category="nich", prefix="prati")
    assert "pratyatizWipat" in conj["nich"]["plung"]
    assert "pratyatisTipat" not in conj["nich"]["plung"]


def test_panini_6_1_81_and_82_yat_nipatana():
    for query, expected_ids, npfx in [
        ("jayyaH", {"01.0642", "01.1096"}, None),
        ("ajayyaH", {"01.0642", "01.1096"}, "a"),
        ("kzayyaH", {"01.0269", "05.0033", "06.0143"}, None),
        ("akzayyaH", {"01.0269", "05.0033", "06.0143"}, "a"),
        ("krayyaH", {"09.0001"}, None),
        ("akrayyaH", {"09.0001"}, "a"),
    ]:
        hits = skt.search_forms(query, exact=True, limit=10)
        ids = {h["dhatu_id"] for h in hits if h["pratyaya"] == "yat"}
        assert expected_ids <= ids, f"{query} missing {expected_ids - ids}: {hits}"
        if npfx:
            assert all(h.get("nanj_prefix") == npfx for h in hits if h["pratyaya"] == "yat")


def test_padanta_anusvara_normalization():
    from skt_morph_data.query import normalize_anusvara_slp1

    assert normalize_anusvara_slp1("paWituM") == "paWitum"
    assert normalize_anusvara_slp1("samupeyivAMsaM") == "samupeyivAMsam"
    assert normalize_anusvara_slp1("vyaramsIt") == "vyaraMsIt"
    hits = skt.search_forms("paWituM", exact=True, limit=5)
    assert any(h.get("pratyaya") == "tumun" for h in hits), f"expected tumun hit for paWituM: {hits}"
