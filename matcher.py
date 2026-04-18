import json
import os
import html
import re
from datetime import date, datetime
from urllib.parse import parse_qs, quote_plus, unquote, urlparse
from urllib.request import Request, urlopen

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

from config import (
    APPLICANT_TYPE_PRESETS,
    COUNTRY_PRESETS,
    FALLBACK_SCHOLARSHIPS,
    FIELD_PRESETS,
    MONTH_PATTERN,
    OFFICIAL_SOURCES,
    REQUIREMENT_PATTERNS,
    STUDY_LEVEL_PRESETS,
)

if load_dotenv is not None:
    load_dotenv()

try:
    from langchain.agents import create_agent
    from langchain.tools import tool
    from langchain_groq import ChatGroq
except ImportError:
    create_agent = None
    tool = None
    ChatGroq = None


DEFAULT_GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")


def normalize_from_presets(value: str, presets: dict) -> str:
    lowered = value.lower().strip()
    for preset_name, preset_value in presets.items():
        if preset_name.lower() == lowered and preset_value:
            return preset_value
    return lowered


def build_effective_text(preset_name: str, custom_value: str, presets: dict) -> str:
    if preset_name == "Custom":
        return custom_value.strip()
    preset_value = presets.get(preset_name, "")
    if custom_value.strip():
        return f"{preset_name} {preset_value} {custom_value.strip()}".strip()
    return f"{preset_name} {preset_value}".strip()


def normalize_field_text(value: str) -> str:
    return normalize_from_presets(value, FIELD_PRESETS)


def normalize_country_text(value: str) -> str:
    return normalize_from_presets(value, COUNTRY_PRESETS)


def normalize_study_level_text(value: str) -> str:
    return normalize_from_presets(value, STUDY_LEVEL_PRESETS)


def normalize_applicant_type_text(value: str) -> str:
    return normalize_from_presets(value, APPLICANT_TYPE_PRESETS)


def build_effective_field_text(preset_name: str, custom_value: str) -> str:
    return build_effective_text(preset_name, custom_value, FIELD_PRESETS)


def build_effective_country_text(preset_name: str, custom_value: str) -> str:
    return build_effective_text(preset_name, custom_value, COUNTRY_PRESETS)


def build_effective_study_level_text(preset_name: str, custom_value: str) -> str:
    return build_effective_text(preset_name, custom_value, STUDY_LEVEL_PRESETS)


def build_effective_applicant_type_text(preset_name: str, custom_value: str) -> str:
    return build_effective_text(preset_name, custom_value, APPLICANT_TYPE_PRESETS)


def profile_to_matcher_profile(saved_profile: dict) -> dict:
    effective_field = build_effective_field_text(saved_profile["field_preset"], saved_profile["custom_field"])
    effective_country = build_effective_country_text(saved_profile["country_preset"], saved_profile["custom_country"])
    effective_study_level = build_effective_study_level_text(saved_profile["study_level_preset"], saved_profile["custom_study_level"])
    effective_applicant_type = build_effective_applicant_type_text(saved_profile["applicant_type_preset"], saved_profile["custom_applicant_type"])
    return {
        "student_name": saved_profile["student_name"],
        "grades": float(saved_profile["grades"]),
        "field": normalize_field_text(effective_field),
        "country": normalize_country_text(effective_country),
        "study_level": normalize_study_level_text(effective_study_level),
        "applicant_type": normalize_applicant_type_text(effective_applicant_type),
        "income_bracket": saved_profile["income_bracket"].lower(),
        "source_name": saved_profile["source_name"],
        "result_count": int(saved_profile["result_count"]),
    }


def build_search_query(profile: dict) -> str:
    return (
        f"{profile['applicant_type']} {profile['study_level']} {profile['field']} "
        f"scholarship for {profile['country']} students {profile['income_bracket']} income deadline scholarship"
    )


def build_source_queries(profile: dict, source_name: str) -> list[dict]:
    base_query = build_search_query(profile)
    if source_name == "All":
        return [{"query": base_query, "source": "All", "priority": OFFICIAL_SOURCES["All"]["priority"]}]
    source_config = OFFICIAL_SOURCES[source_name]
    return [
        {"query": f"site:{domain} {base_query}", "source": source_name, "priority": source_config["priority"]}
        for domain in source_config["domains"]
    ]


def normalize_deadline(raw_deadline: str) -> tuple[str, str]:
    if raw_deadline in {"Deadline not found", "Check official site"}:
        return raw_deadline, "Unknown"
    cleaned = raw_deadline.strip().replace("  ", " ")
    for fmt in ("%B %d, %Y", "%B %d %Y", "%m/%d/%Y", "%d/%m/%Y", "%m/%d/%y", "%d/%m/%y"):
        try:
            parsed = datetime.strptime(cleaned, fmt).date()
            return cleaned, parsed.isoformat()
        except ValueError:
            continue
    month_day_match = re.fullmatch(
        r"(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{1,2})",
        cleaned,
        flags=re.IGNORECASE,
    )
    if month_day_match:
        month_name = month_day_match.group(1)
        day = int(month_day_match.group(2))
        current_year = date.today().year
        parsed = datetime.strptime(f"{month_name} {day} {current_year}", "%B %d %Y").date()
        if parsed < date.today():
            parsed = parsed.replace(year=current_year + 1)
        return cleaned, parsed.isoformat()
    return cleaned, "Unknown"


def extract_deadline(text: str) -> tuple[str, str]:
    month_match = re.search(MONTH_PATTERN, text, flags=re.IGNORECASE)
    if month_match:
        return normalize_deadline(month_match.group(0))
    short_match = re.search(r"\b\d{1,2}/\d{1,2}/\d{2,4}\b", text)
    if short_match:
        return normalize_deadline(short_match.group(0))
    return "Deadline not found", "Unknown"


def unwrap_duckduckgo_link(raw_url: str) -> str:
    if "duckduckgo.com/l/?" not in raw_url:
        return raw_url
    parsed = urlparse(raw_url)
    params = parse_qs(parsed.query)
    return unquote(params.get("uddg", [raw_url])[0])


def fetch_page_text(url: str, max_chars: int = 25000) -> str:
    request = Request(
        url,
        headers={"User-Agent": "Mozilla/5.0"},
    )
    with urlopen(request, timeout=15) as response:
        charset = response.headers.get_content_charset() or "utf-8"
        markup = response.read().decode(charset, errors="ignore")
    cleaned = re.sub(r"(?is)<script.*?>.*?</script>", " ", markup)
    cleaned = re.sub(r"(?is)<style.*?>.*?</style>", " ", cleaned)
    cleaned = re.sub(r"(?s)<[^>]+>", " ", cleaned)
    cleaned = html.unescape(cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned[:max_chars]


def extract_requirements(page_text: str) -> list[str]:
    requirements = []
    lowered = page_text.lower()
    for label, patterns in REQUIREMENT_PATTERNS.items():
        if any(re.search(pattern, lowered) for pattern in patterns):
            requirements.append(label)
    return requirements or ["Review the official page manually for exact requirements."]


def fetch_scholarship_details(url: str) -> dict:
    page_text = fetch_page_text(url)
    raw_deadline, normalized_deadline = extract_deadline(page_text)
    requirements = extract_requirements(page_text)
    summary_sentences = re.split(r"(?<=[.!?])\s+", page_text)
    summary = " ".join(summary_sentences[:3]).strip() or "No detailed summary could be extracted from the scholarship page."
    return {
        "page_summary": summary,
        "page_deadline": raw_deadline,
        "page_deadline_iso": normalized_deadline,
        "requirements": requirements,
    }


def search_single_query(query: str, source_name: str, source_priority: int, max_results: int) -> list[dict]:
    search_url = f"https://html.duckduckgo.com/html/?q={quote_plus(query)}"
    request = Request(search_url, headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(request, timeout=12) as response:
        markup = response.read().decode("utf-8", errors="ignore")
    result_pattern = re.compile(
        r'<a[^>]*class="result__a"[^>]*href="(?P<link>[^"]+)"[^>]*>(?P<title>.*?)</a>.*?'
        r'<a[^>]*class="result__snippet"[^>]*>(?P<snippet>.*?)</a>|'
        r'<a[^>]*class="result__a"[^>]*href="(?P<link2>[^"]+)"[^>]*>(?P<title2>.*?)</a>.*?'
        r'<div[^>]*class="result__snippet"[^>]*>(?P<snippet2>.*?)</div>',
        flags=re.DOTALL,
    )
    results = []
    for match in result_pattern.finditer(markup):
        link = match.group("link") or match.group("link2")
        title = match.group("title") or match.group("title2")
        snippet = match.group("snippet") or match.group("snippet2") or ""
        cleaned_title = re.sub(r"<.*?>", "", html.unescape(title)).strip()
        cleaned_snippet = re.sub(r"<.*?>", "", html.unescape(snippet)).strip()
        cleaned_link = unwrap_duckduckgo_link(html.unescape(link))
        if not cleaned_title or not cleaned_link:
            continue
        raw_deadline, normalized_deadline = extract_deadline(f"{cleaned_title} {cleaned_snippet}")
        results.append(
            {
                "title": cleaned_title,
                "url": cleaned_link,
                "snippet": cleaned_snippet,
                "deadline": raw_deadline,
                "deadline_iso": normalized_deadline,
                "source_name": source_name,
                "source_priority": source_priority,
            }
        )
        if len(results) >= max_results:
            break
    return results


def search_scholarships_web(profile: dict, source_name: str, max_results: int = 8) -> list[dict]:
    seen_urls = set()
    results = []
    for item in build_source_queries(profile, source_name):
        query_results = search_single_query(item["query"], item["source"], item["priority"], max_results=max_results)
        for result in query_results:
            if result["url"] in seen_urls:
                continue
            seen_urls.add(result["url"])
            results.append(result)
            if len(results) >= max_results:
                return results
    return results


def fallback_scholarships(profile: dict, source_name: str, max_results: int = 8) -> list[dict]:
    field_text = profile["field"].lower()
    field_terms = [term for term in re.split(r"\W+", field_text) if term]
    country_text = profile["country"].lower()
    source_filter = None if source_name == "All" else source_name
    scored_results = []
    for item in FALLBACK_SCHOLARSHIPS:
        if source_filter and item["source_name"] not in [source_filter, "All"]:
            continue
        keyword_score = 0
        for keyword in item["keywords"]:
            if keyword in field_text:
                keyword_score += 3
            elif any(term in keyword for term in field_terms):
                keyword_score += 1
        country_match = country_text in item["countries"] or "international" in item["countries"] or "global" in item["countries"]
        country_score = 3 if country_text in item["countries"] else 1 if country_match else 0
        total_score = keyword_score + country_score + item["source_priority"]
        if keyword_score == 0 and country_score == 0:
            continue
        scored_results.append(
            (
                total_score,
                {
                    "title": item["title"],
                    "url": item["url"],
                    "snippet": item["snippet"],
                    "deadline": "Check official site",
                    "deadline_iso": "Unknown",
                    "source_name": item["source_name"],
                    "source_priority": item["source_priority"],
                },
            )
        )
    if scored_results:
        scored_results.sort(key=lambda entry: (-entry[0], entry[1]["title"]))
        return [item for _, item in scored_results[:max_results]]
    return [
        {
            "title": item["title"],
            "url": item["url"],
            "snippet": item["snippet"],
            "deadline": "Check official site",
            "deadline_iso": "Unknown",
            "source_name": item["source_name"],
            "source_priority": item["source_priority"],
        }
        for item in FALLBACK_SCHOLARSHIPS
        if source_filter is None or item["source_name"] in [source_filter, "All"]
    ][:max_results]


def deadline_status(deadline_iso: str) -> str:
    if deadline_iso == "Unknown":
        return "Unknown"
    try:
        deadline_date = datetime.strptime(deadline_iso, "%Y-%m-%d").date()
    except ValueError:
        return "Unknown"
    delta_days = (deadline_date - date.today()).days
    if delta_days < 0:
        return "Passed"
    if delta_days <= 14:
        return "Urgent"
    return "Upcoming"


def source_confidence(scholarship: dict) -> str:
    if scholarship.get("source_priority", 0) >= 10:
        return "High"
    if scholarship.get("source_priority", 0) >= 6:
        return "Medium"
    return "Low"


def score_scholarship(profile: dict, scholarship: dict) -> int:
    text = f"{scholarship['title']} {scholarship['snippet']}".lower()
    field_terms = [term for term in re.split(r"\W+", profile["field"].lower()) if term]
    country_text = profile["country"].lower()
    study_level_terms = [term for term in re.split(r"\W+", profile["study_level"].lower()) if term]
    applicant_type_terms = [term for term in re.split(r"\W+", profile["applicant_type"].lower()) if term]
    income_bracket = profile["income_bracket"].lower()
    grades = float(profile["grades"])
    score = 20
    if any(term in text for term in ["scholarship", "grant", "fellowship"]):
        score += 20
    if any(term in text for term in field_terms):
        score += 20
    if country_text in text:
        score += 15
    if any(term in text for term in study_level_terms):
        score += 15
    if any(term in text for term in applicant_type_terms):
        score += 10
    if grades >= 85 and any(term in text for term in ["merit", "academic", "excellence"]):
        score += 15
    if grades >= 70 and any(term in text for term in ["eligible", "students", "award"]):
        score += 10
    if income_bracket in ["low", "lower-middle"] and any(term in text for term in ["income", "need-based", "financial", "tuition"]):
        score += 15
    if "international" in text and country_text not in ["usa", "united states", "india"]:
        score += 5
    if scholarship["deadline"] != "Deadline not found":
        score += 5
    score += scholarship.get("source_priority", 0)
    return min(score, 100)


def generate_checklist(profile: dict, scholarship: dict) -> list[str]:
    text = f"{scholarship['title']} {scholarship['snippet']}".lower()
    checklist = [
        "Review the official scholarship page and confirm eligibility details.",
        "Prepare academic transcripts and latest grade sheet.",
        "Update resume or CV with academic and extracurricular achievements.",
        "Draft a statement of purpose tailored to this scholarship.",
    ]
    checklist.append("Request recommendation letters from teachers or mentors." if any(term in text for term in ["recommendation", "reference"]) else "Check whether recommendation letters are required.")
    if any(term in text for term in ["income", "need-based", "financial"]):
        checklist.append("Collect family income certificate or financial proof.")
    if profile["country"].strip():
        checklist.append(f"Prepare identity and residence documents for {profile['country']}.")
    checklist.append(f"Submit the application before {scholarship['deadline']}.")
    return checklist


def generate_page_based_checklist(profile: dict, scholarship: dict, details: dict) -> list[str]:
    checklist = ["Review the official scholarship page and confirm eligibility details."]
    mapping = {
        "Transcript": "Prepare academic transcripts and latest grade sheet.",
        "Resume/CV": "Update resume or CV with academic and extracurricular achievements.",
        "Statement Of Purpose": "Draft a statement of purpose tailored to this scholarship.",
        "Recommendation Letter": "Request recommendation letters from teachers or mentors.",
        "Financial Proof": "Collect family income certificate or financial proof.",
        "Passport/ID": "Prepare passport or government ID documents.",
        "Language Test": "Arrange language test score reports if required.",
    }
    for requirement in details["requirements"]:
        checklist.append(mapping.get(requirement, requirement))
    checklist.append(f"Prepare identity and residence documents for {profile['country']}.")
    deadline_label = details["page_deadline"] if details["page_deadline"] != "Deadline not found" else scholarship["deadline"]
    checklist.append(f"Submit the application before {deadline_label}.")
    return checklist


def ranked_matches(profile: dict) -> list[dict]:
    search_error = None
    try:
        scholarships = search_scholarships_web(profile, profile.get("source_name", "All"), max_results=profile.get("result_count", 8))
    except Exception as exc:
        scholarships = []
        search_error = str(exc)
    result_origin = "live"
    if not scholarships:
        scholarships = fallback_scholarships(profile, profile.get("source_name", "All"), max_results=profile.get("result_count", 8))
        result_origin = "fallback"
    ranked = []
    for scholarship in scholarships:
        ranked.append(
            {
                **scholarship,
                "fit_score": score_scholarship(profile, scholarship),
                "checklist": generate_checklist(profile, scholarship),
                "deadline_status": deadline_status(scholarship["deadline_iso"]),
                "source_confidence": source_confidence(scholarship),
                "result_origin": result_origin,
                "search_error": search_error,
            }
        )
    return sorted(
        ranked,
        key=lambda item: (item["deadline_iso"] == "Unknown", -item["fit_score"], item["source_confidence"] != "High"),
    )


def _build_ranked_output(profile: dict) -> list[dict]:
    return ranked_matches(profile)[: profile.get("result_count", 8)]


def _parse_json_block(text: str) -> dict | None:
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    fenced_match = re.search(r"```json\s*(\{.*?\})\s*```", text, flags=re.DOTALL)
    if fenced_match:
        try:
            return json.loads(fenced_match.group(1))
        except json.JSONDecodeError:
            return None
    brace_match = re.search(r"(\{.*\})", text, flags=re.DOTALL)
    if brace_match:
        try:
            return json.loads(brace_match.group(1))
        except json.JSONDecodeError:
            return None
    return None


def _serialize_matches_for_agent(matches: list[dict]) -> str:
    return json.dumps(
        [
            {
                "title": match["title"],
                "url": match["url"],
                "snippet": match["snippet"],
                "deadline": match["deadline"],
                "deadline_iso": match["deadline_iso"],
                "source_name": match["source_name"],
                "source_priority": match.get("source_priority", 0),
                "fit_score": match.get("fit_score", 0),
                "deadline_status": match.get("deadline_status", "Unknown"),
                "source_confidence": match.get("source_confidence", "Low"),
                "result_origin": match.get("result_origin", "live"),
            }
            for match in matches
        ],
        ensure_ascii=True,
    )


def _load_json_value(value):
    current = value
    for _ in range(3):
        if isinstance(current, str):
            stripped = current.strip()
            if not stripped:
                return ""
            if stripped[0] not in "[{\"":
                return current
            try:
                current = json.loads(stripped)
                continue
            except json.JSONDecodeError:
                return current
        break
    return current


def _ensure_dict_list(value) -> list[dict]:
    loaded = _load_json_value(value)
    if isinstance(loaded, dict):
        loaded = loaded.get("matches", [])
    if not isinstance(loaded, list):
        return []
    return [item for item in loaded if isinstance(item, dict)]


def _ensure_dict(value) -> dict:
    loaded = _load_json_value(value)
    if isinstance(loaded, dict):
        return loaded
    return {}


def _profile_blob(profile: dict) -> str:
    return json.dumps(
        {
            "student_name": profile["student_name"],
            "grades": profile["grades"],
            "field": profile["field"],
            "country": profile["country"],
            "study_level": profile["study_level"],
            "applicant_type": profile["applicant_type"],
            "income_bracket": profile["income_bracket"],
            "source_name": profile.get("source_name", "All"),
            "result_count": profile.get("result_count", 8),
        },
        ensure_ascii=True,
    )


def _agent_tools():
    if tool is None:
        return []

    @tool
    def scholarship_search(profile_json: str) -> str:
        """Search scholarship sources for a student profile and return ranked candidate results as JSON."""
        profile = _ensure_dict(profile_json)
        if not profile:
            return json.dumps([])
        return _serialize_matches_for_agent(_build_ranked_output(profile))

    @tool
    def scholarship_rank(profile_json: str, scholarships_json: str) -> str:
        """Rescore scholarship results for a student profile and return ranked results as JSON."""
        profile = _ensure_dict(profile_json)
        scholarships = _ensure_dict_list(scholarships_json)
        if not profile or not scholarships:
            return json.dumps([])
        rescored = []
        for scholarship in scholarships:
            rescored.append(
                {
                    **scholarship,
                    "fit_score": score_scholarship(profile, scholarship),
                    "deadline_status": deadline_status(scholarship.get("deadline_iso", "Unknown")),
                    "source_confidence": source_confidence(scholarship),
                }
            )
        rescored.sort(key=lambda item: (item.get("deadline_iso", "Unknown") == "Unknown", -item["fit_score"]))
        return _serialize_matches_for_agent(rescored[: profile.get("result_count", 8)])

    @tool
    def scholarship_checklist(profile_json: str, scholarship_json: str) -> str:
        """Generate an application checklist for one scholarship result and return it as JSON."""
        profile = _ensure_dict(profile_json)
        scholarship = _ensure_dict(scholarship_json)
        if not profile or not scholarship:
            return json.dumps(["Review the official scholarship page manually for requirements."], ensure_ascii=True)
        return json.dumps(generate_checklist(profile, scholarship), ensure_ascii=True)

    return [scholarship_search, scholarship_rank, scholarship_checklist]


def _extract_agent_text(result: dict) -> str:
    messages = result.get("messages", [])
    for message in reversed(messages):
        content = getattr(message, "content", "")
        if isinstance(content, str) and content.strip():
            return content
        if isinstance(content, list):
            chunks = [item.get("text", "") for item in content if isinstance(item, dict) and item.get("text")]
            if chunks:
                return "\n".join(chunks)
    return ""


def _validate_agent_match(match: dict, fallback_match: dict) -> dict:
    validated = dict(fallback_match)
    validated.update(
        {
            "title": str(match.get("title") or fallback_match["title"]),
            "url": str(match.get("url") or fallback_match["url"]),
            "snippet": str(match.get("snippet") or fallback_match["snippet"]),
            "deadline": str(match.get("deadline") or fallback_match["deadline"]),
            "deadline_iso": str(match.get("deadline_iso") or fallback_match["deadline_iso"]),
            "source_name": str(match.get("source_name") or fallback_match["source_name"]),
            "fit_score": int(match.get("fit_score") or fallback_match["fit_score"]),
            "deadline_status": str(match.get("deadline_status") or fallback_match["deadline_status"]),
            "source_confidence": str(match.get("source_confidence") or fallback_match["source_confidence"]),
            "result_origin": "ai_agent",
        }
    )
    checklist = match.get("checklist")
    if isinstance(checklist, list) and checklist:
        validated["checklist"] = [str(item) for item in checklist]
    return validated


def _fallback_agent_payload(profile: dict, reason: str) -> dict:
    return {
        "matches": _build_ranked_output(profile),
        "agent_used": False,
        "agent_status": reason,
        "agent_model": DEFAULT_GROQ_MODEL,
    }


def ai_ranked_matches(profile: dict) -> dict:
    if not os.getenv("GROQ_API_KEY"):
        return _fallback_agent_payload(profile, "Missing GROQ_API_KEY. Showing deterministic fallback ranking.")
    if create_agent is None or ChatGroq is None or tool is None:
        return _fallback_agent_payload(profile, "LangChain or langchain-groq is not installed. Showing deterministic fallback ranking.")

    base_matches = _build_ranked_output(profile)
    model = ChatGroq(model=DEFAULT_GROQ_MODEL, temperature=0)
    agent = create_agent(
        model=model,
        tools=_agent_tools(),
        system_prompt=(
            "You are a scholarship matching agent. "
            "Use the tools to search, rank, and prepare application advice. "
            "Return strict JSON only with this schema: "
            '{"matches":[{"title":"","url":"","snippet":"","deadline":"","deadline_iso":"","source_name":"","fit_score":0,'
            '"deadline_status":"","source_confidence":"","checklist":[""]}],"summary":""}. '
            "Do not invent scholarships not present in tool results. "
            "Prefer official sources and preserve URLs exactly."
        ),
    )
    user_prompt = (
        "Find and rank scholarships for this student profile.\n"
        f"Profile JSON: {_profile_blob(profile)}\n"
        "Use the available tools before answering. "
        f"Limit the final matches to {profile.get('result_count', 8)}."
    )
    try:
        result = agent.invoke({"messages": [{"role": "user", "content": user_prompt}]})
        response_text = _extract_agent_text(result)
        payload = _parse_json_block(response_text)
        if not isinstance(payload, dict) or not isinstance(payload.get("matches"), list):
            return _fallback_agent_payload(profile, "Agent response was not valid JSON. Showing deterministic fallback ranking.")
        fallback_by_url = {match["url"]: match for match in base_matches}
        validated_matches = []
        for match in payload["matches"]:
            if not isinstance(match, dict):
                continue
            reference = fallback_by_url.get(match.get("url"))
            if reference is None:
                continue
            validated_matches.append(_validate_agent_match(match, reference))
        if not validated_matches:
            return _fallback_agent_payload(profile, "Agent did not return usable scholarship matches. Showing deterministic fallback ranking.")
        return {
            "matches": validated_matches[: profile.get("result_count", 8)],
            "agent_used": True,
            "agent_status": str(payload.get("summary") or "Groq agent completed the ranking."),
            "agent_model": DEFAULT_GROQ_MODEL,
        }
    except Exception as exc:
        return _fallback_agent_payload(profile, f"Groq agent failed: {exc}")


def _student_context_summary(profile: dict, tracker_items: list[dict]) -> str:
    student_name = profile.get("student_name", "").strip() or "Student"
    tracker_lines = []
    for item in tracker_items[:8]:
        tracker_lines.append(
            f"- {item.get('scholarship', 'Unknown scholarship')} | deadline: {item.get('deadline', 'Unknown')} | "
            f"status: {item.get('status', 'Upcoming')} | payment: {item.get('payment_status', 'Unknown')} | "
            f"payment reference: {item.get('payment_reference', 'Not available')} | "
            f"aadhaar uploaded: {item.get('aadhaar_uploaded', 'Unknown')} | "
            f"income certificate uploaded: {item.get('income_certificate_uploaded', 'Unknown')} | "
            f"supporting documents: {item.get('documents_uploaded', 'Unknown')} | "
            f"review note: {item.get('review_note', 'None')} | source: {item.get('source_name', 'Unknown')}"
        )
    tracker_block = "\n".join(tracker_lines) if tracker_lines else "- No tracked scholarships yet."
    return (
        f"Student name: {student_name}\n"
        f"Grades: {profile.get('grades', 'Unknown')}\n"
        f"Field: {profile.get('field', 'Unknown')}\n"
        f"Country: {profile.get('country', 'Unknown')}\n"
        f"Study level: {profile.get('study_level', 'Unknown')}\n"
        f"Applicant type: {profile.get('applicant_type', 'Unknown')}\n"
        f"Income bracket: {profile.get('income_bracket', 'Unknown')}\n"
        "Tracked scholarships:\n"
        f"{tracker_block}"
    )


def _fallback_student_chat(profile: dict, tracker_items: list[dict], question: str) -> dict:
    student_name = profile.get("student_name", "").strip() or "Student"
    lines = [f"{student_name}, this app is running in local fallback mode, so this answer is based on your saved profile and tracker data."]
    if tracker_items:
        urgent = [item for item in tracker_items if deadline_status(item.get("deadline_iso", "Unknown")) == "Urgent"]
        upcoming = [item for item in tracker_items if deadline_status(item.get("deadline_iso", "Unknown")) == "Upcoming"]
        if urgent:
            lines.append(f"You have {len(urgent)} urgent tracked deadline(s). Prioritize: {', '.join(item['scholarship'] for item in urgent[:3])}.")
        elif upcoming:
            lines.append(f"You have {len(upcoming)} upcoming tracked scholarship deadline(s).")
        else:
            lines.append("Your tracker does not currently show any dated upcoming scholarships.")
    else:
        lines.append("You do not have any tracked scholarships yet. Run the matcher and add relevant scholarships to the tracker first.")
    if "checklist" in question.lower() or "document" in question.lower():
        lines.append("Core application documents usually include transcript, CV, statement of purpose, recommendation letters, ID or passport, and financial proof for need-based scholarships.")
    elif "eligible" in question.lower() or "fit" in question.lower():
        lines.append("Your strongest fit depends on grades, field, country, study level, and applicant type. Use the matcher tab to refresh AI-ranked scholarships from your current profile.")
    else:
        lines.append("Ask about deadlines, documents, eligibility, or next application steps for a more specific answer.")
    return {
        "answer": " ".join(lines),
        "agent_used": False,
        "agent_status": "Missing or unavailable Groq agent. Showing local advisory response.",
        "agent_model": DEFAULT_GROQ_MODEL,
    }


def student_chat_response(profile: dict, tracker_items: list[dict], question: str, history: list[dict] | None = None) -> dict:
    cleaned_question = question.strip()
    if not cleaned_question:
        return {
            "answer": "Ask a question about scholarships, deadlines, eligibility, or required documents.",
            "agent_used": False,
            "agent_status": "No question provided.",
            "agent_model": DEFAULT_GROQ_MODEL,
        }
    if not os.getenv("GROQ_API_KEY") or ChatGroq is None:
        return _fallback_student_chat(profile, tracker_items, cleaned_question)

    history = history or []
    history_lines = []
    for item in history[-6:]:
        role = item.get("role", "user")
        content = item.get("content", "").strip()
        if content:
            history_lines.append(f"{role}: {content}")
    history_block = "\n".join(history_lines) if history_lines else "No previous chat history."
    context_block = _student_context_summary(profile, tracker_items)
    prompt = (
        "You are a personal scholarship assistant for one student. "
        "Give concise, practical guidance grounded in the provided student profile and tracked scholarships. "
        "Do not invent deadlines. If data is missing, say so directly.\n\n"
        f"Student context:\n{context_block}\n\n"
        f"Recent conversation:\n{history_block}\n\n"
        f"Student question: {cleaned_question}"
    )
    try:
        model = ChatGroq(model=DEFAULT_GROQ_MODEL, temperature=0.2)
        response = model.invoke(prompt)
        answer = getattr(response, "content", "") if response else ""
        if not isinstance(answer, str) or not answer.strip():
            return _fallback_student_chat(profile, tracker_items, cleaned_question)
        return {
            "answer": answer.strip(),
            "agent_used": True,
            "agent_status": "Groq student chatbot responded successfully.",
            "agent_model": DEFAULT_GROQ_MODEL,
        }
    except Exception as exc:
        fallback = _fallback_student_chat(profile, tracker_items, cleaned_question)
        fallback["agent_status"] = f"Groq student chatbot failed: {exc}"
        return fallback
